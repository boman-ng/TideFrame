#!/usr/bin/env python3
"""Zero-dependency repository validator for TideFrame (Python 3 stdlib)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
SOURCE_RE = re.compile(r"^\./plugins/[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s*(.*))?$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HOST_PATH_RE = re.compile(
    r"(?:\x2f(?:home|Users)\x2f[^\x2f\s\"'`]+\x2f|[A-Za-z]:\x5cUsers\x5c)",
    re.IGNORECASE,
)
PLUGIN_GEMINI_PATH_RE = re.compile(r"~\x2f\.gemini\x2f")

MAX_SKILL_NAME_LEN = 64
MAX_SKILL_DESC_LEN = 1024
AGY_TIMEOUT_SECONDS = 30
REQUIRED_AGY_KEYS = frozenset({"dir", "manifest", "name", "components", "findings"})
SKIP_SCAN_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".venv"})


def parse_frontmatter(text: str, rel_path: str) -> tuple[dict[str, str], list[str]]:
    """Parse constrained YAML frontmatter with plain, quoted, and block scalars."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [f"{rel_path}: missing opening YAML frontmatter delimiter '---'"]

    close_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            close_idx = idx
            break
    if close_idx is None:
        return {}, [f"{rel_path}: missing closing YAML frontmatter delimiter '---'"]

    fm_lines = lines[1:close_idx]
    data: dict[str, str] = {}
    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if raw[0].isspace():
            errors.append(f"{rel_path}:{i + 2}: unexpected indentation outside block scalar")
            i += 1
            continue
        match = FRONTMATTER_KEY_RE.match(raw)
        if not match:
            errors.append(f"{rel_path}:{i + 2}: malformed frontmatter entry '{raw}'")
            i += 1
            continue
        key = match.group(1)
        rest = (match.group(2) or "").strip()
        if key in data:
            errors.append(f"{rel_path}:{i + 2}: duplicate frontmatter key '{key}'")
            i += 1
            continue

        if rest in (">", ">-", "|", "|-"):
            block_style = rest[0]
            chomp_strip = rest.endswith("-")
            i += 1
            block_raw: list[str] = []
            base_indent: int | None = None
            while i < len(fm_lines):
                sub = fm_lines[i]
                if sub.strip() == "":
                    block_raw.append("")
                    i += 1
                    continue
                indent = len(sub) - len(sub.lstrip(" "))
                if indent == 0:
                    break
                if base_indent is None:
                    base_indent = indent
                elif indent < base_indent:
                    errors.append(
                        f"{rel_path}:{i + 2}: inconsistent block scalar indentation for '{key}'"
                    )
                    break
                block_raw.append(sub[base_indent:])
                i += 1

            while block_raw and block_raw[-1] == "":
                block_raw.pop()

            if not block_raw:
                value = ""
            elif block_style == "|":
                value = "\n".join(block_raw)
            else:
                paragraphs: list[str] = []
                current: list[str] = []
                for bline in block_raw:
                    if bline == "":
                        if current:
                            paragraphs.append(" ".join(current))
                            current = []
                        paragraphs.append("")
                    else:
                        current.append(bline.strip())
                if current:
                    paragraphs.append(" ".join(current))
                value = "\n".join(paragraphs)
            if not chomp_strip and value:
                value += "\n"
            data[key] = value
            continue

        if len(rest) >= 2 and rest[0] == rest[-1] and rest[0] in ("'", '"'):
            data[key] = rest[1:-1]
        else:
            data[key] = rest
        i += 1

    return data, errors


def validate_https_url(value: object, label: str, errors: list[str]) -> None:
    if isinstance(value, str):
        if not value.startswith("https://"):
            errors.append(f"{label} must start with 'https://'")
        return
    if isinstance(value, dict):
        url = value.get("url")
        if not isinstance(url, str) or not url.startswith("https://"):
            errors.append(f"{label}.url must be a string starting with 'https://'")
        return
    errors.append(f"{label} must be an https:// string or object with https:// url")


def validate_markdown_links(md_path: Path, repo_root: Path, errors: list[str]) -> None:
    repo_resolved = repo_root.resolve()
    rel_md = md_path.relative_to(repo_root)
    text = md_path.read_text(encoding="utf-8")
    in_fence = False
    fence_char = ""
    fence_len = 0

    for lineno, line in enumerate(text.splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
                continue
        if in_fence:
            continue

        cleaned = INLINE_CODE_RE.sub("", line)
        for match in MD_LINK_RE.finditer(cleaned):
            raw_target = match.group(1).strip()
            if not raw_target:
                continue
            if raw_target.startswith("<") and raw_target.endswith(">"):
                raw_target = raw_target[1:-1].strip()
            else:
                raw_target = raw_target.split()[0]

            lower = raw_target.lower()
            if lower.startswith(("http://", "https://", "mailto:")) or raw_target.startswith("#"):
                continue

            path_part = raw_target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md_path.parent / path_part).resolve()
            if not resolved.is_relative_to(repo_resolved):
                errors.append(f"{rel_md}:{lineno}: link '{raw_target}' escapes repository root")
                continue
            if not resolved.exists():
                errors.append(f"{rel_md}:{lineno}: broken relative link '{raw_target}'")


def validate_host_path_leaks(repo_root: Path, errors: list[str]) -> None:
    plugins_root = (repo_root / "plugins").resolve()
    for path in sorted(repo_root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(repo_root).parts
        if any(part in SKIP_SCAN_DIRS for part in rel_parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        rel_path = path.relative_to(repo_root)
        is_in_plugins = path.resolve().is_relative_to(plugins_root)
        for lineno, line in enumerate(text.splitlines(), start=1):
            if HOST_PATH_RE.search(line):
                errors.append(f"{rel_path}:{lineno}: absolute host path leak detected")
            if is_in_plugins and PLUGIN_GEMINI_PATH_RE.search(line):
                errors.append(f"{rel_path}:{lineno}: host runtime config path leak inside plugin")


def validate_skills_in_plugin(
    plugin_dir: Path, repo_root: Path, errors: list[str]
) -> set[Path]:
    skills_root = plugin_dir / "skills"
    discovered_skills: set[Path] = set()
    if not skills_root.exists():
        return discovered_skills
    if not skills_root.is_dir():
        errors.append(f"{skills_root.relative_to(repo_root)}: 'skills' must be a directory")
        return discovered_skills

    plugin_resolved = plugin_dir.resolve()
    for entry in sorted(skills_root.iterdir()):
        if entry.name.startswith("."):
            continue
        rel_entry = entry.relative_to(repo_root)
        if not entry.is_dir():
            errors.append(f"{rel_entry}: unexpected non-directory entry inside skills/")
            continue
        if not entry.resolve().is_relative_to(plugin_resolved):
            errors.append(f"{rel_entry}: skill directory escapes plugin root")
            continue

        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{rel_entry}: missing required SKILL.md")
            continue

        rel_md = str(skill_md.relative_to(repo_root))
        fm, fm_errors = parse_frontmatter(skill_md.read_text(encoding="utf-8"), rel_md)
        errors.extend(fm_errors)
        if fm_errors:
            continue

        name = fm.get("name", "")
        desc = fm.get("description", "")
        if not name:
            errors.append(f"{rel_md}: frontmatter missing required 'name'")
        else:
            if len(name) > MAX_SKILL_NAME_LEN:
                errors.append(f"{rel_md}: skill name exceeds {MAX_SKILL_NAME_LEN} chars")
            if not KEBAB_RE.match(name):
                errors.append(f"{rel_md}: skill name '{name}' must be lowercase kebab-case")
            if name != entry.name:
                errors.append(
                    f"{rel_md}: frontmatter name '{name}' does not match directory '{entry.name}'"
                )

        if not desc or not desc.strip():
            errors.append(f"{rel_md}: frontmatter missing required non-empty 'description'")
        elif len(desc) > MAX_SKILL_DESC_LEN:
            errors.append(
                f"{rel_md}: description length {len(desc)} exceeds {MAX_SKILL_DESC_LEN} chars"
            )
        discovered_skills.add(entry.resolve())
    return discovered_skills


def validate_agy_plugins(
    plugin_dirs: list[Path],
    repo_root: Path,
    require_agy: bool,
    errors: list[str],
    infos: list[str],
) -> None:
    agy_bin = shutil.which("agy")
    if agy_bin is None:
        if require_agy:
            errors.append("--require-agy specified, but 'agy' CLI was not found on PATH")
        else:
            infos.append("[INFO] agy CLI not found; running static & schema gates only")
        return

    try:
        ver = subprocess.run(
            [agy_bin, "--version"],
            capture_output=True,
            text=True,
            timeout=AGY_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        errors.append(f"failed to execute 'agy --version': {exc}")
        return
    if ver.returncode != 0:
        errors.append(
            f"'agy --version' failed with exit {ver.returncode}: {ver.stderr.strip()}"
        )
        return

    for plugin_dir in plugin_dirs:
        rel_dir = plugin_dir.relative_to(repo_root)
        try:
            proc = subprocess.run(
                [agy_bin, "plugin", "validate", str(plugin_dir), "--strict", "--json"],
                capture_output=True,
                text=True,
                timeout=AGY_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"{rel_dir}: failed to execute agy plugin validate: {exc}")
            continue

        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            errors.append(
                f"{rel_dir}: agy plugin validate returned invalid JSON (exit {proc.returncode}): {exc}"
            )
            continue

        if not isinstance(payload, dict):
            errors.append(f"{rel_dir}: agy JSON response must be an object")
            continue
        missing_keys = REQUIRED_AGY_KEYS - set(payload.keys())
        if missing_keys:
            errors.append(
                f"{rel_dir}: agy JSON response missing required keys: {sorted(missing_keys)}"
            )
            continue
        if not isinstance(payload["components"], dict) or not isinstance(payload["findings"], list):
            errors.append(f"{rel_dir}: agy JSON response has invalid components/findings types")
            continue
        if payload["name"] != plugin_dir.name:
            errors.append(
                f"{rel_dir}: agy reported name '{payload['name']}' != '{plugin_dir.name}'"
            )

        bad_findings = []
        for item in payload["findings"]:
            if not isinstance(item, dict) or not isinstance(item.get("severity"), str):
                errors.append(f"{rel_dir}: malformed finding entry in agy JSON output")
                continue
            if item["severity"] in ("error", "warning"):
                bad_findings.append(f"{item['severity']}: {item.get('message', '')}")

        if bad_findings:
            errors.append(f"{rel_dir}: agy strict findings: {'; '.join(bad_findings)}")
        if proc.returncode != 0:
            errors.append(
                f"{rel_dir}: agy plugin validate exited {proc.returncode}: {proc.stderr.strip()}"
            )


def validate_repo(repo_root: Path, require_agy: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    infos: list[str] = []
    repo_root = repo_root.resolve()

    plugins_dir = repo_root / "plugins"
    if not plugins_dir.is_dir():
        errors.append("missing required 'plugins/' directory")
        return errors, infos
    plugins_resolved = plugins_dir.resolve()

    mp_path = repo_root / ".claude-plugin" / "marketplace.json"
    if not mp_path.is_file():
        errors.append("missing required '.claude-plugin/marketplace.json'")
        return errors, infos

    try:
        mp = json.loads(mp_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f".claude-plugin/marketplace.json: invalid JSON: {exc}")
        return errors, infos

    if not isinstance(mp, dict):
        errors.append(".claude-plugin/marketplace.json: root must be a JSON object")
        return errors, infos

    schema = mp.get("$schema")
    if not isinstance(schema, str) or not schema.startswith("https://"):
        errors.append(".claude-plugin/marketplace.json: '$schema' must be an https:// URL")
    mp_name = mp.get("name")
    if not isinstance(mp_name, str) or not KEBAB_RE.match(mp_name):
        errors.append(".claude-plugin/marketplace.json: 'name' must be lowercase kebab-case")
    if not isinstance(mp.get("description"), str) or not mp["description"].strip():
        errors.append(".claude-plugin/marketplace.json: 'description' must be a non-empty string")
    owner = mp.get("owner")
    if not isinstance(owner, dict) or not isinstance(owner.get("name"), str) or not owner["name"].strip():
        errors.append(".claude-plugin/marketplace.json: 'owner.name' must be a non-empty string")

    mp_plugins = mp.get("plugins")
    if not isinstance(mp_plugins, list):
        errors.append(".claude-plugin/marketplace.json: 'plugins' must be a list")
        return errors, infos

    disk_plugin_names: set[str] = set()
    for entry in sorted(plugins_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            errors.append(f"plugins/{entry.name}: unexpected non-directory entry in plugins/")
            continue
        if not entry.resolve().is_relative_to(plugins_resolved):
            errors.append(f"plugins/{entry.name}: plugin directory symlink escapes plugins/")
            continue
        disk_plugin_names.add(entry.name)

    registered_names: set[str] = set()
    validated_plugin_dirs: list[Path] = []

    for idx, item in enumerate(mp_plugins):
        prefix = f".claude-plugin/marketplace.json: plugins[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: entry must be a JSON object")
            continue
        name = item.get("name")
        version = item.get("version")
        description = item.get("description")
        source = item.get("source")

        if not isinstance(name, str) or not KEBAB_RE.match(name):
            errors.append(f"{prefix}: 'name' must be lowercase kebab-case")
            continue
        if name in registered_names:
            errors.append(f"{prefix}: duplicate plugin name '{name}'")
            continue
        registered_names.add(name)

        if not isinstance(version, str) or not SEMVER_RE.match(version):
            errors.append(f"{prefix}: 'version' must be valid SemVer")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{prefix}: 'description' must be a non-empty string")

        expected_source = f"./plugins/{name}"
        if not isinstance(source, str) or not SOURCE_RE.match(source) or source != expected_source:
            errors.append(f"{prefix}: 'source' must equal '{expected_source}'")
            continue

        plugin_dir = repo_root / source
        if not plugin_dir.is_dir():
            errors.append(f"{prefix}: source directory '{source}' does not exist")
            continue
        plugin_resolved = plugin_dir.resolve()
        if not plugin_resolved.is_relative_to(plugins_resolved) or plugin_resolved == plugins_resolved:
            errors.append(f"{prefix}: source '{source}' escapes plugins/ containment")
            continue

        pjson_path = plugin_dir / "plugin.json"
        if not pjson_path.is_file():
            errors.append(f"plugins/{name}: missing required plugin.json")
            continue
        try:
            pjson = json.loads(pjson_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"plugins/{name}/plugin.json: invalid JSON: {exc}")
            continue

        if not isinstance(pjson, dict):
            errors.append(f"plugins/{name}/plugin.json: root must be a JSON object")
            continue
        if pjson.get("name") != name:
            errors.append(f"plugins/{name}/plugin.json: 'name' must match directory '{name}'")
        p_ver = pjson.get("version")
        if not isinstance(p_ver, str) or not SEMVER_RE.match(p_ver):
            errors.append(f"plugins/{name}/plugin.json: 'version' must be valid SemVer")
        elif p_ver != version:
            errors.append(
                f"plugins/{name}: marketplace version '{version}' != plugin.json version '{p_ver}'"
            )
        p_desc = pjson.get("description")
        if not isinstance(p_desc, str) or not p_desc.strip():
            errors.append(f"plugins/{name}/plugin.json: 'description' must be a non-empty string")
        elif p_desc != description:
            errors.append(
                f"plugins/{name}: marketplace description does not match plugin.json description"
            )
        if "homepage" in pjson:
            validate_https_url(pjson["homepage"], f"plugins/{name}/plugin.json: homepage", errors)
        if "repository" in pjson:
            validate_https_url(
                pjson["repository"], f"plugins/{name}/plugin.json: repository", errors
            )

        discovered_skills = validate_skills_in_plugin(plugin_dir, repo_root, errors)

        if item.get("strict") is False:
            skills_list = item.get("skills")
            if not isinstance(skills_list, list) or not skills_list:
                errors.append(f"{prefix}: 'strict: false' requires a non-empty 'skills' list")
            else:
                for s_rel in skills_list:
                    if not isinstance(s_rel, str) or not s_rel.startswith("./"):
                        errors.append(f"{prefix}: skill path '{s_rel}' must start with './'")
                        continue
                    s_resolved = (plugin_dir / s_rel).resolve()
                    if not s_resolved.is_relative_to(plugin_resolved):
                        errors.append(f"{prefix}: skill path '{s_rel}' escapes plugin directory")
                        continue
                    if not (s_resolved / "SKILL.md").is_file():
                        errors.append(f"{prefix}: skill path '{s_rel}' is missing SKILL.md")
                    elif discovered_skills and s_resolved not in discovered_skills:
                        errors.append(
                            f"{prefix}: skill path '{s_rel}' was not discovered under skills/"
                        )

        validated_plugin_dirs.append(plugin_dir)

    unregistered = sorted(disk_plugin_names - registered_names)
    dangling = sorted(registered_names - disk_plugin_names)
    if unregistered:
        errors.append(f"unregistered plugin directories under plugins/: {unregistered}")
    if dangling:
        errors.append(f"dangling marketplace entries missing on disk: {dangling}")

    root_readme = repo_root / "README.md"
    if root_readme.is_file():
        validate_markdown_links(root_readme, repo_root, errors)
    for md_file in sorted(plugins_dir.rglob("*.md")):
        if md_file.is_file():
            validate_markdown_links(md_file, repo_root, errors)

    validate_host_path_leaks(repo_root, errors)
    validate_agy_plugins(validated_plugin_dirs, repo_root, require_agy, errors, infos)
    return errors, infos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate TideFrame plugin repository.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to repository root (default: parent of scripts/).",
    )
    parser.add_argument(
        "--require-agy",
        action="store_true",
        help="Fail closed if the 'agy' CLI is unavailable or reports any errors/warnings.",
    )
    args = parser.parse_args(argv)

    errors, infos = validate_repo(args.repo_root, require_agy=args.require_agy)
    for info in infos:
        print(info)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1
    print("OK: TideFrame repository validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

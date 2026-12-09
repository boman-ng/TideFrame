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
from urllib.parse import unquote, urlsplit

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
SOURCE_RE = re.compile(r"^\./plugins/[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s*(.*))?$")
FRONTMATTER_SUBKEY_RE = re.compile(r"^([A-Za-z0-9_./-]+):(?:\s*(.*))?$")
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
MAX_SKILL_COMPAT_LEN = 500
MAX_SUGGESTED_PROMPTS = 3
AGY_TIMEOUT_SECONDS = 30
REQUIRED_AGY_KEYS = frozenset({"dir", "manifest", "name", "components", "findings"})
SKIP_SCAN_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".venv", ".local"})

ALLOWED_PLUGIN_JSON_KEYS = frozenset(
    {
        "$schema",
        "name",
        "displayName",
        "display_name",
        "description",
        "version",
        "disabled",
        "logo",
        "suggestedPrompts",
        "suggested_prompts",
        "skills",
        "author",
        "homepage",
        "repository",
        "license",
        "keywords",
        "extensions",
    }
)
DEPRECATED_PLUGIN_JSON_KEYS = frozenset({"source", "sourcePath", "source_path"})
ALLOWED_AUTHOR_KEYS = frozenset({"name", "email", "url"})
ALLOWED_LOGO_DOMAINS = ("google.com", "gstatic.com", "googleusercontent.com")
ALLOWED_LOGO_SUFFIXES = frozenset({".png", ".svg", ".jpg", ".jpeg", ".webp"})


def is_non_empty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _unquote_yaml_scalar(raw_val: str) -> str:
    if len(raw_val) >= 2 and raw_val[0] == raw_val[-1] and raw_val[0] in ("'", '"'):
        return raw_val[1:-1]
    return raw_val


def parse_frontmatter(
    text: str, rel_path: str
) -> tuple[dict[str, str | dict[str, str]], list[str]]:
    """Parse constrained YAML frontmatter with plain, quoted, block scalars, and 1-level maps."""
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
    data: dict[str, str | dict[str, str]] = {}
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
        is_dup = key in data
        if is_dup:
            errors.append(f"{rel_path}:{i + 2}: duplicate frontmatter key '{key}'")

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
                if "\t" in sub[: len(sub) - len(sub.lstrip())]:
                    errors.append(
                        f"{rel_path}:{i + 2}: tab indentation is not allowed in '{key}'"
                    )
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
            if not is_dup:
                data[key] = value
            continue

        if rest == "":
            peek = i + 1
            while peek < len(fm_lines):
                p_strip = fm_lines[peek].strip()
                if p_strip and not p_strip.startswith("#"):
                    break
                peek += 1
            if peek < len(fm_lines) and fm_lines[peek][0].isspace():
                i += 1
                sub_map: dict[str, str] = {}
                map_indent: int | None = None
                while i < len(fm_lines):
                    sub = fm_lines[i]
                    sub_stripped = sub.strip()
                    if not sub_stripped or sub_stripped.startswith("#"):
                        i += 1
                        continue
                    if not sub[0].isspace():
                        break
                    leading = sub[: len(sub) - len(sub.lstrip())]
                    if "\t" in leading:
                        errors.append(
                            f"{rel_path}:{i + 2}: tab indentation is not allowed under '{key}'"
                        )
                        i += 1
                        continue
                    indent = len(sub) - len(sub.lstrip(" "))
                    if map_indent is None:
                        map_indent = indent
                    elif indent != map_indent:
                        errors.append(
                            f"{rel_path}:{i + 2}: inconsistent or nested map indentation under '{key}'"
                        )
                        i += 1
                        continue

                    sub_content = sub[map_indent:]
                    sub_match = FRONTMATTER_SUBKEY_RE.match(sub_content)
                    if not sub_match:
                        errors.append(
                            f"{rel_path}:{i + 2}: malformed map entry under '{key}': '{sub_stripped}'"
                        )
                        i += 1
                        continue
                    sub_key = sub_match.group(1)
                    sub_rest = (sub_match.group(2) or "").strip()
                    if sub_key in sub_map:
                        errors.append(
                            f"{rel_path}:{i + 2}: duplicate map key '{sub_key}' under '{key}'"
                        )
                        i += 1
                        continue
                    if sub_rest in (">", ">-", "|", "|-"):
                        errors.append(
                            f"{rel_path}:{i + 2}: block scalar value under '{key}.{sub_key}' is not supported"
                        )
                        i += 1
                        while i < len(fm_lines):
                            nxt = fm_lines[i]
                            if not nxt.strip() or nxt.strip().startswith("#"):
                                i += 1
                                continue
                            if (len(nxt) - len(nxt.lstrip(" "))) > map_indent:
                                i += 1
                                continue
                            break
                        continue
                    if sub_rest == "":
                        nxt_idx = i + 1
                        while nxt_idx < len(fm_lines):
                            nxt_s = fm_lines[nxt_idx].strip()
                            if nxt_s and not nxt_s.startswith("#"):
                                break
                            nxt_idx += 1
                        if nxt_idx < len(fm_lines) and fm_lines[nxt_idx][0].isspace():
                            nxt_indent = len(fm_lines[nxt_idx]) - len(
                                fm_lines[nxt_idx].lstrip(" ")
                            )
                            if nxt_indent > map_indent:
                                errors.append(
                                    f"{rel_path}:{nxt_idx + 2}: nested deeper map under '{key}.{sub_key}' is not supported"
                                )
                                i = nxt_idx + 1
                                while i < len(fm_lines):
                                    deep = fm_lines[i]
                                    if not deep.strip() or deep.strip().startswith("#"):
                                        i += 1
                                        continue
                                    if (len(deep) - len(deep.lstrip(" "))) > map_indent:
                                        i += 1
                                        continue
                                    break
                                continue

                    sub_map[sub_key] = _unquote_yaml_scalar(sub_rest)
                    i += 1

                if not is_dup:
                    data[key] = sub_map
                continue

        if not is_dup:
            data[key] = _unquote_yaml_scalar(rest)
        i += 1

    return data, errors


def validate_https_url(value: object, label: str, errors: list[str]) -> None:
    if (
        not isinstance(value, str)
        or not value.startswith("https://")
        or not value[len("https://") :].strip()
        or any(ch.isspace() for ch in value)
    ):
        errors.append(f"{label} must be a non-empty string starting with 'https://'")


def validate_plugin_logo(
    value: object,
    plugin_dir: Path,
    plugin_resolved: Path,
    label: str,
    errors: list[str],
) -> None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{label} must be a non-empty string")
        return
    if value != value.strip() or any(ch.isspace() for ch in value if ch != " "):
        errors.append(f"{label} must not contain leading, trailing, or control whitespace")
        return

    if "://" in value or value.lower().startswith(("http:", "https:")):
        if any(ch.isspace() for ch in value):
            errors.append(f"{label} URL must not contain whitespace")
            return
        try:
            parsed = urlsplit(value)
        except ValueError as exc:
            errors.append(f"{label} has malformed URL: {exc}")
            return
        hostname = (parsed.hostname or "").lower()
        domain_ok = (
            bool(hostname)
            and not hostname.startswith(".")
            and ".." not in hostname
            and any(
                hostname == dom or hostname.endswith(f".{dom}")
                for dom in ALLOWED_LOGO_DOMAINS
            )
        )
        if (
            not value.startswith("https://")
            or parsed.scheme != "https"
            or parsed.username is not None
            or parsed.password is not None
            or "@" in parsed.netloc
            or parsed.path in ("", "/")
            or not domain_ok
        ):
            errors.append(
                f"{label} URL must be an https:// URL on google.com, gstatic.com, or googleusercontent.com with a non-empty path"
            )
        return

    if "\\" in value:
        errors.append(f"{label} relative path must not contain backslashes")
        return
    first_slash = value.find("/")
    colon_pos = value.find(":")
    if value.startswith("/") or (
        colon_pos != -1 and (first_slash == -1 or colon_pos < first_slash)
    ):
        errors.append(f"{label} must be a relative path inside the plugin directory")
        return

    suffix = Path(value).suffix.lower()
    if suffix not in ALLOWED_LOGO_SUFFIXES:
        errors.append(
            f"{label} relative path must end with one of {sorted(ALLOWED_LOGO_SUFFIXES)}"
        )
        return

    resolved = (plugin_dir / value).resolve()
    if not resolved.is_relative_to(plugin_resolved) or resolved == plugin_resolved:
        errors.append(f"{label} path '{value}' escapes plugin directory")
        return
    if not resolved.is_file():
        errors.append(f"{label} file '{value}' does not exist")


def validate_markdown_links(
    md_path: Path,
    repo_root: Path,
    errors: list[str],
    boundary_root: Path | None = None,
) -> None:
    """Validate inline relative Markdown links in md_path against boundary_root.

    Percent-encoded link targets (for example '%20') are unquoted before path resolution.
    Reference-style '[id]: path' links and '#fragment' anchors are intentionally out of scope.
    """
    repo_resolved = repo_root.resolve()
    boundary_resolved = (boundary_root if boundary_root is not None else repo_root).resolve()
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

            path_part = unquote(raw_target.split("#", 1)[0])
            if not path_part:
                continue
            resolved = (md_path.parent / path_part).resolve()
            if not resolved.is_relative_to(boundary_resolved):
                if boundary_resolved == repo_resolved:
                    errors.append(
                        f"{rel_md}:{lineno}: link '{raw_target}' escapes repository root"
                    )
                else:
                    boundary_label = (
                        boundary_resolved.relative_to(repo_resolved)
                        if boundary_resolved.is_relative_to(repo_resolved)
                        else boundary_resolved
                    )
                    errors.append(
                        f"{rel_md}:{lineno}: link '{raw_target}' escapes boundary '{boundary_label}'"
                    )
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


def validate_single_skill_dir(
    skill_dir: Path,
    expected_name: str,
    plugin_resolved: Path,
    repo_root: Path,
    discovered_skills: set[Path],
    validated_targets: set[tuple[Path, str]],
    errors: list[str],
) -> None:
    resolved = skill_dir.resolve()
    if not resolved.is_relative_to(plugin_resolved) or resolved == plugin_resolved:
        errors.append(f"{skill_dir}: skill directory escapes plugin root")
        return

    rel_dir = resolved.relative_to(repo_root)
    target_key = (resolved, expected_name)
    if target_key in validated_targets:
        return
    validated_targets.add(target_key)

    skill_md = resolved / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{rel_dir}: missing required SKILL.md")
        return

    discovered_skills.add(resolved)
    rel_md = str(skill_md.relative_to(repo_root))
    fm, fm_errors = parse_frontmatter(skill_md.read_text(encoding="utf-8"), rel_md)
    errors.extend(fm_errors)
    if fm_errors:
        return

    for fk, fv in sorted(fm.items()):
        if fk != "metadata" and isinstance(fv, dict):
            errors.append(f"{rel_md}: frontmatter '{fk}' must be a scalar string")

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"{rel_md}: frontmatter missing required 'name'")
    else:
        if len(name) > MAX_SKILL_NAME_LEN:
            errors.append(f"{rel_md}: skill name exceeds {MAX_SKILL_NAME_LEN} chars")
        if not KEBAB_RE.match(name):
            errors.append(f"{rel_md}: skill name '{name}' must be lowercase kebab-case")
        if name != expected_name:
            errors.append(
                f"{rel_md}: frontmatter name '{name}' does not match directory '{expected_name}'"
            )

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{rel_md}: frontmatter missing required non-empty 'description'")
    elif len(desc) > MAX_SKILL_DESC_LEN:
        errors.append(
            f"{rel_md}: description length {len(desc)} exceeds {MAX_SKILL_DESC_LEN} chars"
        )

    if "disable-model-invocation" in fm:
        dmi = fm["disable-model-invocation"]
        if not isinstance(dmi, str) or dmi not in ("true", "false"):
            errors.append(
                f"{rel_md}: frontmatter 'disable-model-invocation' must be 'true' or 'false'"
            )

    if "compatibility" in fm:
        compat = fm["compatibility"]
        if not isinstance(compat, str) or not compat.strip():
            errors.append(
                f"{rel_md}: frontmatter 'compatibility' must be a non-empty string"
            )
        elif len(compat) > MAX_SKILL_COMPAT_LEN:
            errors.append(
                f"{rel_md}: compatibility length {len(compat)} exceeds {MAX_SKILL_COMPAT_LEN} chars"
            )

    if "metadata" in fm:
        meta = fm["metadata"]
        if not isinstance(meta, dict):
            errors.append(
                f"{rel_md}: frontmatter 'metadata' must be a 1-level key-value map"
            )
        else:
            for mk, mv in sorted(meta.items()):
                if not isinstance(mk, str) or not mk.strip() or not isinstance(mv, str):
                    errors.append(
                        f"{rel_md}: frontmatter 'metadata' must map non-empty string keys to string values"
                    )


def validate_extra_plugin_skills(
    raw_skills: object,
    plugin_name: str,
    plugin_dir: Path,
    plugin_resolved: Path,
    repo_root: Path,
    discovered_skills: set[Path],
    validated_targets: set[tuple[Path, str]],
    errors: list[str],
) -> None:
    label = f"plugins/{plugin_name}/plugin.json: 'skills'"
    if isinstance(raw_skills, str):
        skill_entries: list[object] = [raw_skills]
    elif isinstance(raw_skills, list):
        skill_entries = raw_skills
    else:
        errors.append(f"{label} must be a string or list of strings")
        return

    for idx, s_entry in enumerate(skill_entries):
        item_label = label if isinstance(raw_skills, str) else f"{label}[{idx}]"
        if not isinstance(s_entry, str) or not s_entry.strip():
            errors.append(f"{item_label} must be a non-empty string")
            continue
        if s_entry != s_entry.strip():
            errors.append(f"{item_label} must not have leading or trailing whitespace")
            continue
        if "\\" in s_entry:
            errors.append(f"{item_label} must not contain backslashes")
            continue
        first_slash = s_entry.find("/")
        colon_pos = s_entry.find(":")
        if s_entry.startswith("/") or (
            colon_pos != -1 and (first_slash == -1 or colon_pos < first_slash)
        ):
            errors.append(f"{item_label} must be a relative path inside plugin directory")
            continue

        candidate = plugin_dir / s_entry
        resolved = candidate.resolve()
        if not resolved.is_relative_to(plugin_resolved) or resolved == plugin_resolved:
            errors.append(f"{item_label} path '{s_entry}' escapes plugin directory")
            continue
        if not candidate.exists() or not resolved.is_dir():
            errors.append(f"{item_label} directory '{s_entry}' does not exist")
            continue

        if (resolved / "SKILL.md").is_file():
            expected_name = (
                resolved.name if candidate.name in ("", ".", "..") else candidate.name
            )
            validate_single_skill_dir(
                candidate,
                expected_name,
                plugin_resolved,
                repo_root,
                discovered_skills,
                validated_targets,
                errors,
            )
        else:
            child_entries = [
                child for child in sorted(resolved.iterdir()) if not child.name.startswith(".")
            ]
            if not child_entries:
                rel_dir = resolved.relative_to(repo_root)
                errors.append(f"{rel_dir}: missing required SKILL.md")
                continue
            for child in child_entries:
                rel_child = child.relative_to(repo_root)
                if not child.is_dir():
                    errors.append(
                        f"{rel_child}: unexpected non-directory entry inside '{s_entry}'"
                    )
                    continue
                if not child.resolve().is_relative_to(plugin_resolved):
                    errors.append(f"{rel_child}: skill directory escapes plugin root")
                    continue
                validate_single_skill_dir(
                    child,
                    child.name,
                    plugin_resolved,
                    repo_root,
                    discovered_skills,
                    validated_targets,
                    errors,
                )


def validate_skills_in_plugin(
    plugin_dir: Path,
    repo_root: Path,
    errors: list[str],
    *,
    has_extra_skills: bool = False,
    extra_skills: object = None,
    plugin_name: str | None = None,
) -> set[Path]:
    skills_root = plugin_dir / "skills"
    discovered_skills: set[Path] = set()
    validated_targets: set[tuple[Path, str]] = set()
    plugin_resolved = plugin_dir.resolve()

    if skills_root.exists():
        if not skills_root.is_dir():
            errors.append(f"{skills_root.relative_to(repo_root)}: 'skills' must be a directory")
        else:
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
                validate_single_skill_dir(
                    entry,
                    entry.name,
                    plugin_resolved,
                    repo_root,
                    discovered_skills,
                    validated_targets,
                    errors,
                )

    if has_extra_skills:
        validate_extra_plugin_skills(
            extra_skills,
            plugin_name or plugin_dir.name,
            plugin_dir,
            plugin_resolved,
            repo_root,
            discovered_skills,
            validated_targets,
            errors,
        )

    return discovered_skills


def validate_plugin_manifest(
    pjson: dict[str, object],
    name: str,
    expected_version: object,
    expected_description: object,
    plugin_dir: Path,
    plugin_resolved: Path,
    errors: list[str],
) -> None:
    prefix = f"plugins/{name}/plugin.json"
    for key in sorted(pjson.keys()):
        if key in DEPRECATED_PLUGIN_JSON_KEYS:
            errors.append(
                f"{prefix}: deprecated import-only field '{key}' is forbidden in authored plugin.json"
            )
        elif key not in ALLOWED_PLUGIN_JSON_KEYS:
            errors.append(f"{prefix}: unknown top-level field '{key}'")

    if "$schema" in pjson:
        validate_https_url(pjson["$schema"], f"{prefix}: '$schema'", errors)

    p_name = pjson.get("name")
    if not isinstance(p_name, str) or p_name != name:
        errors.append(f"{prefix}: 'name' must match directory '{name}'")

    p_ver = pjson.get("version")
    if not isinstance(p_ver, str) or not SEMVER_RE.match(p_ver):
        errors.append(f"{prefix}: 'version' must be valid SemVer")
    elif isinstance(expected_version, str) and p_ver != expected_version:
        errors.append(
            f"plugins/{name}: marketplace version '{expected_version}' != plugin.json version '{p_ver}'"
        )

    p_desc = pjson.get("description")
    if not is_non_empty_str(p_desc):
        errors.append(f"{prefix}: 'description' must be a non-empty string")
    elif isinstance(expected_description, str) and p_desc != expected_description:
        errors.append(
            f"plugins/{name}: marketplace description does not match plugin.json description"
        )

    for str_field in ("displayName", "display_name", "license"):
        if str_field in pjson and not is_non_empty_str(pjson[str_field]):
            errors.append(f"{prefix}: '{str_field}' must be a non-empty string")

    if "disabled" in pjson and not isinstance(pjson["disabled"], bool):
        errors.append(f"{prefix}: 'disabled' must be a boolean")

    if "homepage" in pjson:
        validate_https_url(pjson["homepage"], f"{prefix}: 'homepage'", errors)
    if "repository" in pjson:
        validate_https_url(pjson["repository"], f"{prefix}: 'repository'", errors)

    if "author" in pjson:
        author_val = pjson["author"]
        if isinstance(author_val, str):
            if not author_val.strip():
                errors.append(f"{prefix}: 'author' must be a non-empty string")
        elif isinstance(author_val, dict):
            for a_key in sorted(author_val.keys()):
                if a_key not in ALLOWED_AUTHOR_KEYS:
                    errors.append(f"{prefix}: unknown 'author' field '{a_key}'")
            for sub_field in ("name", "email"):
                if sub_field in author_val and not is_non_empty_str(author_val[sub_field]):
                    errors.append(f"{prefix}: 'author.{sub_field}' must be a non-empty string")
            if "url" in author_val:
                validate_https_url(author_val["url"], f"{prefix}: 'author.url'", errors)
        else:
            errors.append(f"{prefix}: 'author' must be a non-empty string or object")

    for sp_field in ("suggestedPrompts", "suggested_prompts"):
        if sp_field in pjson:
            sp_val = pjson[sp_field]
            if not isinstance(sp_val, list):
                errors.append(f"{prefix}: '{sp_field}' must be a list of non-empty strings")
            else:
                if len(sp_val) > MAX_SUGGESTED_PROMPTS:
                    errors.append(
                        f"{prefix}: '{sp_field}' exceeds maxItems ({MAX_SUGGESTED_PROMPTS})"
                    )
                for sp_idx, sp_item in enumerate(sp_val):
                    if not is_non_empty_str(sp_item):
                        errors.append(
                            f"{prefix}: '{sp_field}[{sp_idx}]' must be a non-empty string"
                        )

    if "keywords" in pjson:
        kw_val = pjson["keywords"]
        if not isinstance(kw_val, list):
            errors.append(f"{prefix}: 'keywords' must be a list of non-empty strings")
        else:
            for kw_idx, kw_item in enumerate(kw_val):
                if not is_non_empty_str(kw_item):
                    errors.append(f"{prefix}: 'keywords[{kw_idx}]' must be a non-empty string")

    if "logo" in pjson:
        validate_plugin_logo(
            pjson["logo"], plugin_dir, plugin_resolved, f"{prefix}: 'logo'", errors
        )

    if "extensions" in pjson:
        ext_val = pjson["extensions"]
        if not isinstance(ext_val, dict):
            errors.append(f"{prefix}: 'extensions' must be a JSON object")
        else:
            for ext_key, ext_item in sorted(ext_val.items()):
                if not is_non_empty_str(ext_key):
                    errors.append(f"{prefix}: 'extensions' keys must be non-empty strings")
                if not isinstance(ext_item, dict):
                    errors.append(f"{prefix}: 'extensions.{ext_key}' must be a JSON object")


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

        validate_plugin_manifest(
            pjson, name, version, description, plugin_dir, plugin_resolved, errors
        )

        discovered_skills = validate_skills_in_plugin(
            plugin_dir,
            repo_root,
            errors,
            has_extra_skills="skills" in pjson,
            extra_skills=pjson.get("skills"),
            plugin_name=name,
        )

        if "strict" in item and not isinstance(item["strict"], bool):
            errors.append(f"{prefix}: 'strict' must be a boolean")
        elif item.get("strict") is False:
            skills_list = item.get("skills")
            if not isinstance(skills_list, list) or not skills_list:
                errors.append(f"{prefix}: 'strict: false' requires a non-empty 'skills' list")
            else:
                for s_rel in skills_list:
                    if not isinstance(s_rel, str) or not s_rel.startswith("./") or "\\" in s_rel:
                        errors.append(
                            f"{prefix}: skill path '{s_rel}' must start with './' without backslashes"
                        )
                        continue
                    s_resolved = (plugin_dir / s_rel).resolve()
                    if not s_resolved.is_relative_to(plugin_resolved) or s_resolved == plugin_resolved:
                        errors.append(f"{prefix}: skill path '{s_rel}' escapes plugin directory")
                        continue
                    if not (s_resolved / "SKILL.md").is_file():
                        errors.append(f"{prefix}: skill path '{s_rel}' is missing SKILL.md")
                    elif s_resolved not in discovered_skills:
                        errors.append(
                            f"{prefix}: skill path '{s_rel}' was not discovered under skills/ or plugin.json 'skills'"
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
        validate_markdown_links(root_readme, repo_root, errors, boundary_root=repo_root)
    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        for md_file in sorted(docs_dir.rglob("*.md")):
            if md_file.is_file():
                validate_markdown_links(md_file, repo_root, errors, boundary_root=repo_root)
    for entry in sorted(plugins_dir.iterdir()):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        plugin_resolved = entry.resolve()
        if not plugin_resolved.is_relative_to(plugins_resolved):
            continue
        for md_file in sorted(entry.rglob("*.md")):
            if md_file.is_file():
                validate_markdown_links(
                    md_file, repo_root, errors, boundary_root=plugin_resolved
                )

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

#!/usr/bin/env python3
"""Offline structural validator and optional fail-closed AGY CLI bridge for TideFrame."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HOST_PATH_RE = re.compile(
    r"(?:\x2f(?:home|Users)\x2f[^\x2f\s\"'`]+\x2f|[A-Za-z]:\x5cUsers\x5c)",
    re.IGNORECASE,
)
PLUGIN_GEMINI_PATH_RE = re.compile(r"~\x2f\.gemini\x2f")
SKIP_SCAN_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".venv", ".local"})
AGY_TIMEOUT_SECONDS = 30


def validate_markdown_links(
    md_path: Path,
    repo_root: Path,
    errors: list[str],
    boundary_root: Path | None = None,
) -> None:
    """Validate inline relative Markdown links in md_path against boundary_root."""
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


def validate_agy_plugins(
    plugin_dirs: list[Path],
    repo_root: Path,
    errors: list[str],
) -> None:
    """Delegate plugin manifest & skill schema validation strictly to the platform agy CLI."""
    agy_bin = shutil.which("agy")
    if agy_bin is None:
        errors.append("--require-agy specified, but 'agy' CLI was not found on PATH")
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

        if not isinstance(payload, dict) or not isinstance(payload.get("findings"), list):
            errors.append(f"{rel_dir}: agy JSON response missing 'findings' list")
            continue

        bad_findings: list[str] = []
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


def validate_repo(repo_root: Path, require_agy: bool = False) -> list[str]:
    errors: list[str] = []
    repo_root = repo_root.resolve()

    plugins_dir = repo_root / "plugins"
    if not plugins_dir.is_dir():
        errors.append("missing required 'plugins/' directory")
        return errors
    plugins_resolved = plugins_dir.resolve()

    plugin_dirs: list[Path] = []
    for entry in sorted(plugins_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            errors.append(f"plugins/{entry.name}: unexpected non-directory entry in plugins/")
            continue
        plugin_resolved = entry.resolve()
        if not plugin_resolved.is_relative_to(plugins_resolved):
            errors.append(f"plugins/{entry.name}: plugin directory symlink escapes plugins/")
            continue

        pjson_path = entry / "plugin.json"
        if not pjson_path.is_file():
            errors.append(f"plugins/{entry.name}: missing required plugin.json")
            continue
        try:
            pjson = json.loads(pjson_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"plugins/{entry.name}/plugin.json: invalid JSON: {exc}")
            continue
        if not isinstance(pjson, dict):
            errors.append(f"plugins/{entry.name}/plugin.json: root must be a JSON object")
            continue
        if pjson.get("name") != entry.name:
            errors.append(
                f"plugins/{entry.name}/plugin.json: 'name' ({pjson.get('name')!r}) must match directory '{entry.name}'"
            )

        for item in sorted(entry.rglob("*")):
            if item.is_symlink() and not item.resolve().is_relative_to(plugin_resolved):
                rel_item = item.relative_to(repo_root)
                errors.append(f"{rel_item}: symlink escapes plugin boundary '{entry.name}'")
                continue
            if item.is_file() and item.suffix == ".md":
                validate_markdown_links(item, repo_root, errors, boundary_root=plugin_resolved)
        plugin_dirs.append(entry)

    if not plugin_dirs:
        errors.append("plugins/: no plugin directories found")

    root_readme = repo_root / "README.md"
    if root_readme.is_file():
        validate_markdown_links(root_readme, repo_root, errors, boundary_root=repo_root)

    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        for md_file in sorted(docs_dir.rglob("*.md")):
            if md_file.is_file():
                validate_markdown_links(md_file, repo_root, errors, boundary_root=repo_root)

    validate_host_path_leaks(repo_root, errors)

    if require_agy:
        validate_agy_plugins(plugin_dirs, repo_root, errors)

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate TideFrame offline repository structure and optional AGY CLI checks."
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to repository root (default: parent of scripts/).",
    )
    parser.add_argument(
        "--require-agy",
        action="store_true",
        help="Run 'agy plugin validate --strict --json' and fail closed if unavailable or failing.",
    )
    args = parser.parse_args(argv)

    errors = validate_repo(args.repo_root, require_agy=args.require_agy)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1
    mode = "offline + agy" if args.require_agy else "offline structural"
    print(f"OK: TideFrame repository validation passed ({mode}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

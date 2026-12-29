#!/usr/bin/env -S python3 -B
"""Offline structural, boundary, and contract validator for TideFrame."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)
HOST_PATH_RE = re.compile(
    r"(?:\x2f(?:home|Users)\x2f[^\x2f\s\"'`]+\x2f|[A-Za-z]:\x5cUsers\x5c)",
    re.IGNORECASE,
)
SKILL_RUNTIME_CONFIG_RE = re.compile(
    r"~\x2f\.(?:gemini|codex|claude|soma)\b",
    re.IGNORECASE,
)
SKILL_DOMAIN_LEAK_RE = re.compile(
    r"(?:\b(?:somad|Nextflow|nf-test|Slurm|Apptainer|OpenDAL)\b"
    r"|soma\.toml\b"
    r"|subworkflow\s+emits\b"
    r"|axiomatic-engineering-coordination\b"
    r"|\x2ftmp\x2faec-)",
    re.IGNORECASE,
)
SKIP_SCAN_DIRS = frozenset({".git", "__pycache__", ".pytest_cache", ".venv", ".local", ".agent"})


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = FRONTMATTER_RE.match(text)
    if match is None:
        return None
    fields: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        cleaned = value.strip().strip("\"'")
        fields[key.strip()] = cleaned
    return fields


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


def validate_python_file(py_path: Path, repo_root: Path, errors: list[str]) -> None:
    rel_py = py_path.relative_to(repo_root)
    try:
        source = py_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"{rel_py}: unreadable Python file: {exc}")
        return
    try:
        compile(source, str(rel_py), "exec")
    except SyntaxError as exc:
        errors.append(f"{rel_py}:{exc.lineno or 1}: Python syntax error: {exc.msg}")


def validate_leaks_and_python(repo_root: Path, errors: list[str]) -> None:
    skills_root = (repo_root / "skills").resolve()
    for path in sorted(repo_root.rglob("*")):
        rel_parts = path.relative_to(repo_root).parts
        if path.is_dir():
            if path.name == "__pycache__" and path.resolve().is_relative_to(skills_root):
                errors.append(f"{path.relative_to(repo_root)}: __pycache__ residue inside skills/")
            continue
        if not path.is_file() or any(part in SKIP_SCAN_DIRS for part in rel_parts):
            continue

        is_in_skills = path.resolve().is_relative_to(skills_root)
        if path.suffix == ".py":
            validate_python_file(path, repo_root, errors)

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        rel_path = path.relative_to(repo_root)
        for lineno, line in enumerate(text.splitlines(), start=1):
            if HOST_PATH_RE.search(line):
                errors.append(f"{rel_path}:{lineno}: absolute host path leak detected")
            if is_in_skills:
                if SKILL_RUNTIME_CONFIG_RE.search(line):
                    errors.append(f"{rel_path}:{lineno}: host runtime config path leak inside skill")
                if leak := SKILL_DOMAIN_LEAK_RE.search(line):
                    errors.append(
                        f"{rel_path}:{lineno}: single-stack or legacy identifier leak inside skill: {leak[0]!r}"
                    )


def validate_skills(repo_root: Path, errors: list[str]) -> None:
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        errors.append("missing required 'skills/' directory")
        return
    skills_resolved = skills_dir.resolve()

    skill_dirs: list[Path] = []
    for entry in sorted(skills_dir.iterdir()):
        if entry.name.startswith("."):
            continue
        if not entry.is_dir():
            errors.append(f"skills/{entry.name}: unexpected non-directory entry in skills/")
            continue
        skill_resolved = entry.resolve()
        if not skill_resolved.is_relative_to(skills_resolved):
            errors.append(f"skills/{entry.name}: skill directory symlink escapes skills/")
            continue

        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skills/{entry.name}: missing required SKILL.md")
            continue

        fields = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fields is None:
            errors.append(f"skills/{entry.name}/SKILL.md: missing YAML frontmatter")
        else:
            if fields.get("name") != entry.name:
                errors.append(
                    f"skills/{entry.name}/SKILL.md: frontmatter 'name' ({fields.get('name')!r}) must match directory '{entry.name}'"
                )
            if not fields.get("description"):
                errors.append(f"skills/{entry.name}/SKILL.md: missing frontmatter 'description'")

        for item in sorted(entry.rglob("*")):
            if item.is_symlink() and not item.resolve().is_relative_to(skill_resolved):
                rel_item = item.relative_to(repo_root)
                errors.append(f"{rel_item}: symlink escapes skill boundary '{entry.name}'")
                continue
            if item.is_file() and item.suffix == ".md":
                validate_markdown_links(item, repo_root, errors, boundary_root=skill_resolved)

        scripts_dir = entry / "scripts"
        if scripts_dir.is_dir():
            for script in sorted(scripts_dir.glob("*.py")):
                first_line = script.read_text(encoding="utf-8").splitlines()[:1]
                if not first_line or not first_line[0].startswith("#!"):
                    errors.append(f"{script.relative_to(repo_root)}:1: missing Python shebang")
        skill_dirs.append(entry)

    if not skill_dirs:
        errors.append("skills/: no skill directories found")


def validate_repo(repo_root: Path) -> list[str]:
    errors: list[str] = []
    repo_root = repo_root.resolve()

    if (repo_root / "plugins").exists():
        errors.append("plugins/: legacy AGY plugin wrapper must not exist")

    validate_skills(repo_root, errors)

    root_readme = repo_root / "README.md"
    if not root_readme.is_file():
        errors.append("missing required 'README.md'")
    else:
        validate_markdown_links(root_readme, repo_root, errors, boundary_root=repo_root)

    philosophy = repo_root / "docs" / "PHILOSOPHY.md"
    if not philosophy.is_file():
        errors.append("missing required 'docs/PHILOSOPHY.md'")

    docs_dir = repo_root / "docs"
    if docs_dir.is_dir():
        for md_file in sorted(docs_dir.rglob("*.md")):
            if md_file.is_file():
                validate_markdown_links(md_file, repo_root, errors, boundary_root=repo_root)

    validate_leaks_and_python(repo_root, errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate TideFrame offline repository structure, boundaries, and skill contracts."
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Path to repository root (default: parent of scripts/).",
    )
    args = parser.parse_args(argv)

    errors = validate_repo(args.repo_root)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1
    print("OK: TideFrame repository validation passed (offline structural).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

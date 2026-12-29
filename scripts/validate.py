#!/usr/bin/env -S python3 -B
import argparse
import ast
import io
import re
import sys
import tokenize
from functools import cache
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True

SKIP_SCAN_DIRS = frozenset(
    {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", ".local", ".agent"}
)
HOST_PATH_RE = re.compile(r"""(?:/(?:home|Users)/[^/\s"'\x60]+/|[A-Za-z]:\\Users\\)""", re.I)
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")
LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")
CODE = re.compile(r"`([^`]*)`")


def markdown(text: str) -> tuple[set[str], list[tuple[int, str]]]:
    anchors: set[str] = set()
    links: list[tuple[int, str]] = []
    fence = ""
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(rf"\s*{fence}{fence[0]}*\s*", line):
                fence = ""
            continue
        if marker := re.match(r"^\s*(`{3,}|~{3,})", line):
            fence = marker[1]
            continue
        if heading := re.match(r"^#{1,6}\s+(.*?)(?:\s+#+\s*)?$", line):
            title = CODE.sub(r"\1", LINK.sub(r"\1", heading[1]))
            title = title.replace("*", "").replace("~", "").strip().lower()
            slug = anchor = re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
            index = 0
            while anchor in anchors:
                index += 1
                anchor = f"{slug}-{index}"
            anchors.add(anchor)
        for match in LINK.finditer(CODE.sub("", line)):
            raw = match[2].strip()
            target = raw[1:-1] if re.fullmatch(r"<.*>", raw) else raw.partition(" ")[0]
            if target and not target.lower().startswith(("http://", "https://", "mailto:")):
                links.append((number, target))
    return anchors, links


def check_python(rel: Path, text: str, errors: list[str]) -> None:
    if rel.match("skills/*/scripts/*.py") and not text.startswith("#!"):
        errors.append(f"{rel}:1: missing Python shebang")
    try:
        tree = ast.parse(text, filename=str(rel))
    except SyntaxError as exc:
        errors.append(f"{rel}:{exc.lineno or 1}: Python syntax error: {exc.msg}")
        return
    scopes = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    for node in ast.walk(tree):
        if isinstance(node, scopes) and ast.get_docstring(node, clean=False) is not None:
            line = 1 if isinstance(node, ast.Module) else node.lineno
            errors.append(f"{rel}:{line}: docstring forbidden by code-as-fact rule")
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            shebang = tok.start[0] == 1 and tok.string.startswith("#!")
            if tok.type == tokenize.COMMENT and not shebang:
                errors.append(f"{rel}:{tok.start[0]}: comment forbidden by code-as-fact rule")
    except tokenize.TokenError as exc:
        errors.append(f"{rel}: Python syntax error: {exc}")


def check_manifest(rel: Path, text: str, errors: list[str]) -> None:
    if not (header := re.match(r"\A---\n(.*?)\n---(?:\n|\Z)", text, re.S)):
        errors.append(f"{rel}: missing YAML frontmatter")
        return
    fields = {
        k: v.strip().strip("\"'").strip()
        for k, v in re.findall(r"^(\w+):([^\n]*)", header[1], re.M)
    }
    if fields.get("name") != rel.parent.name:
        errors.append(f"{rel}: frontmatter 'name' must match directory '{rel.parent.name}'")
    if not fields.get("description"):
        errors.append(f"{rel}: missing frontmatter 'description'")


def validate_repo(repo_root: Path) -> list[str]:
    root = repo_root.resolve()
    errors: list[str] = []
    skills = root / "skills"
    if not skills.is_dir():
        errors.append("missing required 'skills/' directory")
    elif not any(p.is_dir() and not p.name.startswith(".") for p in skills.iterdir()):
        errors.append("skills/: no skill directories found")
    for required in ("README.md", "docs/PHILOSOPHY.md"):
        if not (root / required).is_file():
            errors.append(f"missing required '{required}'")

    @cache
    def document(path: Path) -> tuple[set[str], list[tuple[int, str]]]:
        try:
            return markdown(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError) as exc:
            errors.append(f"{path.relative_to(root, walk_up=True)}: unreadable Markdown: {exc}")
            return set(), []

    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        inside = rel.parts[0] == "skills"
        boundary = root / Path(*rel.parts[:2]) if inside else root
        if inside and path.name == "__pycache__" and path.is_dir():
            errors.append(f"{rel}: __pycache__ residue inside skills/")
        if inside and path.is_symlink() and not path.resolve().is_relative_to(boundary):
            errors.append(f"{rel}: symlink escapes boundary '{boundary.relative_to(root)}'")
            continue
        if SKIP_SCAN_DIRS.intersection(rel.parts):
            continue
        if path.parent == skills:
            if not path.is_dir():
                errors.append(f"{rel}: unexpected non-directory entry in skills/")
            elif not path.name.startswith(".") and not (path / "SKILL.md").is_file():
                errors.append(f"{rel}: missing required SKILL.md")
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            if path.suffix in {".py", ".md"} or isinstance(exc, OSError):
                errors.append(f"{rel}: unreadable file: {exc}")
            continue
        if path.suffix == ".py":
            check_python(rel, text, errors)
        if path == boundary / "SKILL.md" and inside:
            check_manifest(rel, text, errors)
        for number, line in enumerate(text.splitlines(), 1):
            if HOST_PATH_RE.search(line):
                errors.append(f"{rel}:{number}: absolute host path leak detected")
            if inside and CJK_RE.search(line):
                errors.append(f"{rel}:{number}: CJK character inside skill")
        if path.suffix.lower() != ".md" or not (inside or rel.parts[0] in {"docs", "README.md"}):
            continue
        for number, target in document(path.resolve())[1]:
            name, sep, fragment = target.partition("#")
            dest = (path.parent / unquote(name)).resolve() if name else path.resolve()
            where = f"{rel}:{number}"
            if not dest.is_relative_to(boundary):
                label = f"boundary '{boundary.relative_to(root)}'" if inside else "repository root"
                errors.append(f"{where}: link '{target}' escapes {label}")
            elif not dest.exists():
                errors.append(f"{where}: broken relative link '{target}'")
            elif (
                sep
                and dest.is_file()
                and dest.suffix.lower() == ".md"
                and unquote(fragment) not in document(dest)[0]
            ):
                errors.append(f"{where}: broken heading anchor '{target}'")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    errors = validate_repo(parser.parse_args().repo_root)
    for error in errors:
        print(f"[ERROR] {error}", file=sys.stderr)
    if not errors:
        print("OK: TideFrame repository validation passed (offline structural).")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())

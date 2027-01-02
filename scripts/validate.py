#!/usr/bin/env -S python3 -B
import argparse
import ast
import io
import os
import re
import sys
import tokenize
from functools import cache
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SKIP_SCAN_DIRS = frozenset({".git", ".pytest_cache", ".ruff_cache", ".venv", ".local", ".agent"})
HOST_PATH_RE = re.compile(r"""(?:/(?:home|Users)/[^/\s"'\x60]+/|[A-Za-z]:\\Users\\)""", re.I)
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")
LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")
CODE = re.compile(r"`([^`]*)`")
MODEL_TARGET = re.compile(r"`[^`]+`\s*/\s*`([^`]+)`")
ROLE = re.compile(
    r"\b(?:Coordinator|Scout|Implementer|Refactorer|Specialist|Static Verifier|Runtime Verifier|"
    r"Structural Reviewer|Reviewer|Premise Advisor|Human Simulator)\b"
)


def markdown(rel: Path, text: str) -> tuple[set[str], list[tuple[int, str]], set[str]]:
    anchors: set[str] = set()
    links: list[tuple[int, str]] = []
    models: set[str] = set()
    matrix = False
    extension = rel.parent == Path("extensions")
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
            if line.startswith(("# ", "## ")):
                matrix = rel == Path("SKILL.md") and heading[1] == "Model Routing Matrix"
            title = CODE.sub(r"\1", LINK.sub(r"\1", heading[1]))
            title = title.replace("*", "").replace("~", "").strip().lower()
            slug = anchor = re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
            index = 0
            while anchor in anchors:
                index += 1
                anchor = f"{slug}-{index}"
            anchors.add(anchor)
        if (matrix and "|" in line) or (extension and re.search(r"\bTarget Model\b", line)):
            models.update(MODEL_TARGET.findall(line))
        for match in LINK.finditer(CODE.sub("", line)):
            raw = match[2].strip()
            target = raw[1:-1] if re.fullmatch(r"<.*>", raw) else raw.partition(" ")[0]
            if target and not target.lower().startswith(("http://", "https://", "mailto:")):
                links.append((number, target))
    return anchors, links, models


def check_models(root: Path, skill: Path, routes: dict[Path, set[str]], errors: list[str]) -> None:
    from skills.tideframe.scripts.profile import load_profiles

    directory = skill / "references/models"
    if not routes and not directory.is_dir():
        return
    profiles, failures = load_profiles(directory)
    errors.extend(error.replace(f"{root}{os.sep}", "") for error in failures)
    for source, models in routes.items():
        for model in sorted(models - profiles.keys()):
            errors.append(f"{source}: missing profile for routed model '{model}'")
    for path, body in profiles.values():
        if role := ROLE.search(body):
            errors.append(f"{path.relative_to(root)}: role '{role[0]}' forbidden in model profile")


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
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        shebang = tok.start[0] == 1 and tok.string.startswith("#!")
        if tok.type == tokenize.COMMENT and not shebang:
            errors.append(f"{rel}:{tok.start[0]}: comment forbidden by code-as-fact rule")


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

    read = cache(Path.read_text)
    anchors: dict[Path, set[str]] = {}
    links: list[tuple[Path, Path, int, str]] = []
    routes: dict[Path, dict[Path, set[str]]] = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if SKIP_SCAN_DIRS.intersection(rel.parts):
            continue
        inside = rel.parts[0] == "skills"
        boundary = root / Path(*rel.parts[:2]) if inside else root
        if inside and path.is_symlink() and not path.resolve().is_relative_to(boundary):
            if (
                path.is_relative_to(boundary / "references/models")
                or path == boundary / "references"
            ):
                routes.pop(boundary, None)
            errors.append(f"{rel}: symlink escapes boundary '{boundary.relative_to(root)}'")
            continue
        if "__pycache__" in rel.parts:
            if inside and path.name == "__pycache__" and path.is_dir():
                errors.append(f"{rel}: __pycache__ residue inside skills/")
            continue
        if path.parent == skills:
            if not path.is_dir():
                errors.append(f"{rel}: unexpected non-directory entry in skills/")
            elif not path.name.startswith("."):
                routes[path] = {}
                if not (path / "SKILL.md").is_file():
                    errors.append(f"{rel}: missing required SKILL.md")
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        try:
            resolved = path.resolve()
            text = read(resolved, encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            if suffix in {".py", ".md"} or isinstance(exc, OSError):
                errors.append(f"{rel}: unreadable file: {exc}")
            continue
        if suffix == ".py":
            check_python(rel, text, errors)
        if path == boundary / "SKILL.md" and inside:
            check_manifest(rel, text, errors)
        for number, line in enumerate(text.splitlines(), 1):
            if HOST_PATH_RE.search(line):
                errors.append(f"{rel}:{number}: absolute host path leak detected")
            if inside and CJK_RE.search(line):
                errors.append(f"{rel}:{number}: CJK character inside skill")
        if suffix == ".md":
            anchors[resolved], targets, models = markdown(path.relative_to(boundary), text)
            if models and boundary in routes:
                routes[boundary][rel] = models
            if inside or rel.parts[0] in {"docs", "README.md"}:
                links.extend((rel, boundary, n, target) for n, target in targets)

    for skill, sources in routes.items():
        check_models(root, skill, sources, errors)
    for rel, boundary, number, target in links:
        path = root / rel
        name, sep, fragment = target.partition("#")
        dest = (path.parent / unquote(name)).resolve() if name else path.resolve()
        where = f"{rel}:{number}"
        if not dest.is_relative_to(boundary):
            label = (
                f"boundary '{boundary.relative_to(root)}'"
                if boundary != root
                else "repository root"
            )
            errors.append(f"{where}: link '{target}' escapes {label}")
        elif not dest.exists():
            errors.append(f"{where}: broken relative link '{target}'")
        elif sep and dest in anchors and unquote(fragment) not in anchors[dest]:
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

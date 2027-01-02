#!/usr/bin/env -S python3 -B -P
import argparse
import re
import sys
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent.parent / "references" / "models"


def parse_profile(path: Path) -> tuple[str | None, str, str | None]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return None, "", f"{path}: {error}"
    header = re.match(r"\A---\n(.*?)^---(?:\n|\Z)", text, re.M | re.S)
    if not header:
        return None, "", f"{path}: missing YAML frontmatter"
    body = text[header.end() :].strip()
    fields = re.findall(r"^model:([^\n]*)", header[1], re.M)
    if len(fields) > 1:
        return None, body, f"{path}: duplicate model field"
    model = fields[0].strip().strip("\"'").strip() if fields else ""
    if not model:
        return None, body, f"{path}: missing or empty model"
    if model != path.stem:
        return model, body, f"{path}: model '{model}' must match filename stem '{path.stem}'"
    if not body:
        return model, body, f"{path}: empty profile body"
    return model, body, None


def load_profiles(models_dir: Path = MODELS_DIR) -> tuple[dict[str, tuple[Path, str]], list[str]]:
    profiles: dict[str, tuple[Path, str]] = {}
    errors: list[str] = []
    seen: dict[str, Path] = {}
    if models_dir.is_dir():
        for path in sorted(models_dir.glob("*.md")):
            model, body, error = parse_profile(path)
            if error:
                errors.append(error)
            if model:
                if model in seen:
                    errors.append(f"{path}: duplicate model '{model}' also in {seen[model]}")
                else:
                    seen[model] = path
                if not error:
                    profiles[model] = (path, body)
    return profiles, errors


def resolve_profile(model: str, models_dir: Path = MODELS_DIR) -> str:
    profiles, _ = load_profiles(models_dir)
    match = profiles.get(model.strip())
    return match[1] + "\n" if match else ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--models-dir", type=Path, default=MODELS_DIR)
    args = parser.parse_args()
    sys.stdout.write(resolve_profile(args.model, args.models_dir))


if __name__ == "__main__":
    main()

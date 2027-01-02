#!/usr/bin/env -S python3 -B -P
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

MODELS_DIR = Path(__file__).resolve().parent.parent / "references" / "models"


def parse_profile(stem: str, text: str) -> tuple[str | None, str | None]:
    header = re.match(r"\A---\n(.*?)^---(?:\n|\Z)", text, re.M | re.S)
    if not header:
        return None, "missing YAML frontmatter"
    body = text[header.end() :].strip()
    fields = re.findall(r"^model:([^\n]*)", header[1], re.M)
    if len(fields) > 1:
        return None, "duplicate model field"
    model = fields[0].strip().strip("\"'").strip() if fields else ""
    if not model:
        return None, "missing or empty model"
    if model != stem:
        return None, f"model '{model}' must match filename stem '{stem}'"
    if not body:
        return None, "empty profile body"
    return body, None


def resolve_profile(model: str, models_dir: Path = MODELS_DIR) -> str:
    model = model.strip()
    try:
        for path in models_dir.glob("*.md"):
            if path.stem == model and path.is_file():
                body, _ = parse_profile(path.stem, path.read_text(encoding="utf-8"))
                return f"{body}\n" if body else ""
    except (OSError, UnicodeError):
        return ""
    return ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--models-dir", type=Path, default=MODELS_DIR)
    args = parser.parse_args()
    sys.stdout.write(resolve_profile(args.model, args.models_dir))


if __name__ == "__main__":
    main()

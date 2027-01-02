import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

VALIDATOR = Path(__file__).resolve().parents[1] / "scripts" / "validate.py"
SKILL = Path("skills/example")
MANIFEST = SKILL / "SKILL.md"
SCRIPT = SKILL / "scripts/run.py"
MODELS = SKILL / "references/models"
MATRIX = "## Model Routing Matrix\n| Role | Target |\n| --- | --- |\n| Scout | `p` / `alpha` |\n"
HEADER = "---\nname: example\ndescription: A fixture\n---\n"
HOST_PATHS = ("/home/" + "alice/file", "/Users/" + "bob/file", "C:" + r"\Users\bob")


def validate(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", VALIDATOR, *args], capture_output=True, text=True, check=False
    )


class TestValidator(unittest.TestCase):
    def test_live_repository_with_default_root(self) -> None:
        self.assert_passes(validate())

    def assert_passes(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("OK: TideFrame repository validation passed", result.stdout)

    def setUp(self) -> None:
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "repo"
        self.write("README.md", "[Principles](docs/PHILOSOPHY.md)")
        self.write("docs/PHILOSOPHY.md", "# Principles")
        self.write(MANIFEST, HEADER)

    def write(self, relative: str | Path, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def assert_rejected(self, *diagnostics: str) -> None:
        result = validate("--repo-root", self.root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        for diagnostic in diagnostics:
            self.assertIn("[ERROR] " + diagnostic, result.stderr)

    def test_valid_fixture(self) -> None:
        self.write("docs/usage guide.md", "# **Usage**  [Guide](PHILOSOPHY.md) `x_y`! ###")
        self.write(
            "README.md",
            """# Dup
# Dup
[Here](#dup) [Again](#dup-1) [Guide](docs/usage%20guide.md#%75sage--guide-x_y)
`[inline](absent)` [Web](<https://example.org>) [Mail](mailto:a@example.org)
~~~text
[fenced](absent)
~~~
```md
[fenced](absent)
```
\u4e2d
""",
        )
        self.write(SCRIPT, "#!/usr/bin/env python3\nvalue = '# literal'\n")
        for directory in (".local", ".agent", ".ruff_cache", ".venv"):
            self.write(Path(directory) / "bad.py", "invalid = " + HOST_PATHS[0])
            self.write(SKILL / directory / "bad.md", "[bad](missing) \u4e2d")
        (self.root / SKILL / ".venv/python").symlink_to(sys.executable)
        self.assert_passes(validate("--repo-root", self.root))

    def test_layout(self) -> None:
        for path, error in (
            ("README.md", "missing required 'README.md'"),
            ("docs/PHILOSOPHY.md", "missing required 'docs/PHILOSOPHY.md'"),
            (MANIFEST, f"{SKILL}: missing required SKILL.md"),
            (SKILL, "skills/: no skill directories found"),
            ("skills", "missing required 'skills/' directory"),
        ):
            with self.subTest(path=path):
                saved = (self.root / path).rename(self.root.parent / "saved")
                self.assert_rejected(error)
                saved.rename(self.root / path)

    def test_symlinks(self) -> None:
        for link, target in ((SKILL / "guide.md", "README.md"), (Path("skills/alias"), "docs")):
            with self.subTest(link=link):
                (self.root / link).symlink_to(self.root / target)
                self.assert_rejected(f"{link}: symlink escapes")
                (self.root / link).unlink()

    def test_frontmatter(self) -> None:
        for body, error in (
            ("# Example", "missing YAML frontmatter"),
            ("---\ndescription: Example\n---", "frontmatter 'name'"),
            (HEADER.replace("example", "other"), "frontmatter 'name'"),
            ("---\nname: example\n---", "missing frontmatter 'description'"),
            (HEADER.replace("A fixture", "''"), "missing frontmatter 'description'"),
        ):
            with self.subTest(body=body):
                self.write(MANIFEST, body)
                self.assert_rejected(f"{MANIFEST}: {error}")

    def test_missing_routed_profile(self) -> None:
        extension = SKILL / "extensions/example.md"
        self.write(MANIFEST, HEADER + MATRIX)
        link = MODELS / "escape.md"
        (self.root / MODELS).mkdir(parents=True)
        (self.root / link).symlink_to(self.root / "README.md")
        self.assert_rejected(
            f"{link}: symlink escapes", f"{MANIFEST}: missing profile for routed model 'alpha'"
        )
        (self.root / link).unlink()
        self.write(MODELS / "alpha.md", "---\nmodel: alpha\n---\nCheck evidence.")
        self.write(extension, "- **Target Model**: `p` / `Alpha`")
        self.assert_rejected(f"{extension}: missing profile for routed model 'Alpha'")

    def test_invalid_profile(self) -> None:
        path = MODELS / "custom.md"
        header = "---\nmodel: custom\n---\n"
        for text, error in (
            ("Body", "missing YAML frontmatter"),
            ("---\nmodel: custom\nmodel: custom\n---\nBody", "duplicate model field"),
            ("---\n---\nBody", "missing or empty model"),
            ("---\nmodel: ''\n---\nBody", "missing or empty model"),
            ("---\nmodel: other\n---\nBody", "model 'other' must match filename stem"),
            (header, "empty profile body"),
            (header + "Ask the **Static Verifier**.", "role 'Static Verifier'"),
            (header + "Ask a Scout.", "role 'Scout'"),
        ):
            with self.subTest(text=text):
                self.write(path, text)
                self.assert_rejected(f"{path}: {error}")

    def test_custom_profile(self) -> None:
        self.write(MANIFEST, HEADER + MATRIX + "## Other\n| Example | `p` / `ignored` |")
        self.write(MODELS / "alpha.md", "---\nmodel: alpha\n---\nCheck evidence.")
        self.write(MODELS / "Scout.md", "---\nmodel: Scout\n---\n" + "Reviewers and scout.\n" * 500)
        self.assert_passes(validate("--repo-root", self.root))

    def test_links(self) -> None:
        for path, target, error in (
            ("README.md", "%2E%2E/outside.md", "link '%2E%2E/outside.md' escapes repository root"),
            (SKILL / "guide.md", "../../README.md", "link '../../README.md' escapes boundary"),
            ("docs/nested/guide.md", "missing.md", "broken relative link 'missing.md'"),
            (SKILL / "references/guide.md", "#hidden", "broken heading anchor '#hidden'"),
            (
                "README.md",
                "docs/PHILOSOPHY.md#bad",
                "broken heading anchor 'docs/PHILOSOPHY.md#bad'",
            ),
        ):
            with self.subTest(target=target):
                self.write(path, f"~~~\n# Hidden\n~~~\n[Link]({target})")
                self.assert_rejected(f"{path}:4: {error}")
                self.write(path, "")

    def test_content(self) -> None:
        for path, body, error in (
            ("skills/file", "", " unexpected non-directory entry"),
            (SKILL / "notes", "ok\n\u4e2d", "2: CJK character inside skill"),
            (SCRIPT, "#!python\nif :", "2: Python syntax error"),
            (SCRIPT, "pass", "1: missing Python shebang"),
            ("code.py", "'module'", "1: docstring forbidden"),
            ("code.py", "\nclass C:\n    'class'", "2: docstring forbidden"),
            ("code.py", "def f():\n    'function'", "1: docstring forbidden"),
            ("code.py", "async def f():\n    'async'", "1: docstring forbidden"),
            ("code.py", "# ordinary", "1: comment forbidden"),
            ("code.py", "#!python\npass  # inline", "2: comment forbidden"),
            *(("notes.txt", value, "1: absolute host path leak") for value in HOST_PATHS),
        ):
            with self.subTest(body=body):
                self.write(path, body)
                self.assert_rejected(f"{path}:{error}")
                (self.root / path).unlink()

    def test_skill_bytecode_residue(self) -> None:
        cache = SCRIPT.parent / "__pycache__"
        (self.root / cache).mkdir(parents=True)
        self.assert_rejected(f"{cache}: __pycache__ residue inside skills/")


if __name__ == "__main__":
    unittest.main()

"""Black-box tests for the offline validator's command-line contract."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

VALIDATOR = Path(__file__).resolve().parents[1] / "scripts" / "validate.py"
SKILL = Path("skills/example")
MANIFEST = SKILL / "SKILL.md"
SCRIPT = SKILL / "scripts/run.py"
RUNTIME_PATHS = ("~/.gemini", "~/.codex", "~/.claude", "~/.soma")
# The validator also scans this source file for literal host paths.
HOST_PATHS = ("/home/" + "alice/file", "/HOME/" + "bob/file", "C:" + r"\Users\bob")


def validate(*args):
    return subprocess.run(
        [sys.executable, "-B", str(VALIDATOR), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestValidator(unittest.TestCase):
    def test_live_repository_with_default_root(self):
        self.assert_passes(validate())

    def assert_passes(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("OK: TideFrame repository validation passed", result.stdout)

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "repo"
        self.write("README.md", "[Principles](docs/PHILOSOPHY.md)")
        self.write("docs/PHILOSOPHY.md", "# Principles")
        self.write(MANIFEST, "---\nname: example\ndescription: A fixture\n---\n")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def check_fixture(self):
        return validate("--repo-root", self.root)

    def assert_rejected(self, diagnostic):
        result = self.check_fixture()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn("[ERROR] " + diagnostic, result.stderr)

    def test_clean_fixture_with_encoded_link_and_literal_examples(self):
        self.write("docs/usage guide.md", "# Usage")
        self.write("README.md", """[Guide](docs/usage%20guide.md#usage)
`[inline](absent)`
~~~text
[fenced](absent)
~~~
""")
        self.write(SCRIPT, "#!/usr/bin/env python3\npass\n")
        self.assert_passes(self.check_fixture())

    def test_legacy_wrapper(self):
        (self.root / "plugins").mkdir()
        self.assert_rejected("plugins/: legacy")

    def test_missing_skills_directory(self):
        (self.root / "skills").rename(self.root / "elsewhere")
        self.assert_rejected("missing required 'skills/' directory")

    def test_missing_manifest(self):
        (self.root / MANIFEST).unlink()
        self.assert_rejected(f"{SKILL}: missing required SKILL.md")

    def test_invalid_frontmatter(self):
        for body, error in (
            ("# Example", "missing YAML frontmatter"),
            ("---\ndescription: Example\n---", "frontmatter 'name' (None) must match"),
            ("---\nname: other\ndescription: Example\n---", "frontmatter 'name' ('other') must match"),
            ("---\nname: example\n---", "missing frontmatter 'description'"),
            ("---\nname: example\ndescription: ''\n---", "missing frontmatter 'description'"),
        ):
            with self.subTest(body=body):
                self.write(MANIFEST, body)
                self.assert_rejected(f"{MANIFEST}: {error}")

    def test_skill_directory_symlink_escape(self):
        outside = self.root / "external"
        (self.root / SKILL).rename(outside)
        (self.root / SKILL).symlink_to(outside, target_is_directory=True)
        self.assert_rejected(f"{SKILL}: skill directory symlink escapes skills/")

    def test_inner_file_symlink_escape(self):
        link = SKILL / "guide.md"
        (self.root / link).symlink_to(self.root / "README.md")
        self.assert_rejected(f"{link}: symlink escapes skill boundary")

    def test_skill_link_to_existing_repository_file(self):
        guide = SKILL / "guide.md"
        self.write(guide, "[Outside](../../README.md)")
        self.assert_rejected(f"{guide}:1: link '../../README.md' escapes boundary '{SKILL}'")

    def test_repository_link_escape(self):
        (self.root.parent / "outside.md").touch()
        self.write("README.md", "[Outside](%2E%2E/outside.md)")
        self.assert_rejected("README.md:1: link '%2E%2E/outside.md' escapes repository root")

    def test_broken_links(self):
        for path in ("README.md", "docs/nested/guide.md", SKILL / "references/guide.md"):
            with self.subTest(path=path):
                self.write(path, "# Guide\n[Missing](missing.md)")
                self.assert_rejected(f"{path}:2: broken relative link 'missing.md'")
                self.write(path, "# Guide")

    def test_host_paths_anywhere(self):
        for value in HOST_PATHS:
            with self.subTest(value=value):
                self.write("notes.txt", value)
                self.assert_rejected("notes.txt:1: absolute host path leak detected")

    def test_runtime_paths_allowed_in_root_readme(self):
        self.write("README.md", "\n".join(RUNTIME_PATHS))
        self.assert_passes(self.check_fixture())

    def test_runtime_paths_rejected_in_skill(self):
        for value in RUNTIME_PATHS:
            with self.subTest(value=value):
                self.write(SKILL / "config.txt", value)
                self.assert_rejected(f"{SKILL}/config.txt:1: host runtime config path leak")

    def test_domain_and_legacy_identifiers(self):
        for value in (
            "somad", "Nextflow", "subworkflow emits",
            "axiomatic-engineering-coordination", "/tmp/aec-",
        ):
            with self.subTest(value=value):
                self.write(SKILL / "notes.txt", value)
                self.assert_rejected(
                    f"{SKILL}/notes.txt:1: single-stack or legacy identifier leak inside skill: {value!r}"
                )

    def test_private_directories_excluded_from_leak_and_syntax_scans(self):
        for directory in (".local", ".agent"):
            self.write(Path(directory) / "bad.py", "invalid = " + HOST_PATHS[0])
            self.write(SKILL / directory / "notes.txt", "Nextflow ~/.codex")
        self.assert_passes(self.check_fixture())

    def test_python_syntax_error(self):
        self.write(SCRIPT, "#!/usr/bin/env python3\nif :\n")
        self.assert_rejected(f"{SCRIPT}:2: Python syntax error")

    def test_missing_script_shebang(self):
        self.write(SCRIPT, "pass\n")
        self.assert_rejected(f"{SCRIPT}:1: missing Python shebang")

    def test_skill_bytecode_residue(self):
        cache = SCRIPT.parent / "__pycache__"
        (self.root / cache).mkdir(parents=True)
        self.assert_rejected(f"{cache}: __pycache__ residue inside skills/")


if __name__ == "__main__":
    unittest.main()

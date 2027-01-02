import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts/profile.py"


class ProfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.models = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def cli(self, *args: str | Path, code: int = 0) -> str:
        result = subprocess.run([SCRIPT, *args], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stderr if code else result.stdout

    def test_exact_match_and_missing_profiles(self) -> None:
        (self.models / "alpha.md").write_text("---\nmodel: alpha\n---\n\n First\nSecond \n")
        options = ("--models-dir", self.models, "--model")
        self.assertEqual(self.cli(*options, " alpha "), "First\nSecond\n")
        for model in ("Alpha", "alpha-2", "alph"):
            self.assertEqual(self.cli(*options, model), "")
        self.assertEqual(self.cli("--models-dir", self.models / "missing", "--model", "alpha"), "")
        self.assertIn("--model", self.cli(code=2))

    def test_validation_keeps_only_bound_profiles(self) -> None:
        options = ("--models-dir", self.models, "--model")
        (self.models / "valid.md").write_text("---\nmodel: 'valid'\n---\nRight")
        for name, text in {
            "bare": "model: bare\n",
            "alias": "---\nmodel: valid\n---\nWrong",
            "empty": "---\nmodel: empty\n---\n  ",
            "missing": "---\nmodel: \n---\nBody",
            "dup": "---\nmodel: dup\nmodel: dup\n---\nBody",
        }.items():
            (self.models / f"{name}.md").write_text(text)
            self.assertEqual(self.cli(*options, name), "", name)
        self.assertEqual(self.cli(*options, "valid"), "Right\n")

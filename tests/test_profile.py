import subprocess
import tempfile
import unittest
from pathlib import Path

from skills.tideframe.scripts.profile import load_profiles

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
        valid = self.models / "valid.md"
        for name, text in {
            "bare": "model: bare\n",
            "alias": "---\nmodel: valid\n---\nWrong",
            "empty": "---\nmodel: empty\n---\n  ",
            "missing": "---\nmodel: \n---\nBody",
            "valid": "---\nmodel: 'valid'\n---\nRight",
        }.items():
            (self.models / f"{name}.md").write_text(text)
        profiles, errors = load_profiles(self.models)
        self.assertEqual(profiles, {"valid": (valid, "Right")})
        for message in (
            "frontmatter",
            "match filename",
            "duplicate model",
            "empty profile body",
            "empty model",
        ):
            self.assertIn(message, "\n".join(errors))

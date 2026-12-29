"""Phase 0 bootstrap smoke test for scripts/validate.py."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = REPO_ROOT / "scripts" / "validate.py"


class TestValidateBootstrap(unittest.TestCase):
    def test_current_repo_validates(self) -> None:
        res = subprocess.run(
            [sys.executable, "-B", str(VALIDATOR), "--repo-root", str(REPO_ROOT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()

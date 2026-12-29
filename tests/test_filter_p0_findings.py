import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts"


class FilterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def report(self, text, *args, code=0):
        path = self.root / "review.md"
        path.write_text(text)
        result = subprocess.run(
            [SCRIPTS / "filter_p0_findings.py", path, *args],
            cwd=self.root, env=dict(os.environ, RUN_DIR=""),
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertEqual(result.stdout, "")
        return result.stderr if code else result.stdout

    def test_low_risk_approves_with_high_p1_triage(self):
        output = self.report(
            "TARGET_SHA: `abcdef1234`\n## P0\n### Rare\nLikelihood: low\n"
            "## P1\n### Review\nsrc/app.py:42\nLikelihood: high\n"
            "### Deferred\nLikelihood: medium\n## P2\n### Polish\n",
            "--expect-sha", "ABCDEF1",
        )
        self.assertEqual(output.splitlines(), [
            "VERDICT: APPROVE",
            "FILTERED: P2=1 P1=2 P1_high=1 P0_dropped_low=1 P0_kept=0",
            "HIGH_P1_TRIAGE:", "- Review [src/app.py:42]",
        ])

    def test_retains_medium_and_high_and_updates_voyage(self):
        run = self.root / "run"
        subprocess.run([
            SCRIPTS / "voyage_log.py", "init", "--run-dir", run,
            "--title", "Review", "--track", "Direct", "--base-sha", "abcdef1",
        ], cwd=self.root, check=True, capture_output=True, timeout=10)
        output = self.report(
            "TARGET_SHA: abcdef1\n## P0\n### Loss\nLikelihood: medium\n"
            "### Crash\nLikelihood: high\n### Rare\nLikelihood: low\n",
            "--expect-sha", "abcdef1234", "--run-dir", run, "--node-id", "verify",
        )
        self.assertTrue(output.startswith("VERDICT: REQUEST_CHANGES\n"))
        self.assertIn("P0_dropped_low=1 P0_kept=2", output)
        self.assertIn("### Loss\nLikelihood: medium", output)
        self.assertIn("### Crash\nLikelihood: high", output)
        self.assertNotIn("Rare", output)
        node, = json.loads((run / "voyage.json").read_text())["nodes"]
        self.assertEqual((node["id"], node["status"], node["rung"]), ("verify", "warning", "R3"))
        self.assertEqual((node["sha"], node["p0_kept"]), ("abcdef1", 2))
        self.report("## P0\n### None\n", "--run-dir", run, "--node-id", "verify")
        node, = json.loads((run / "voyage.json").read_text())["nodes"]
        self.assertEqual((node["status"], node["p0_kept"]), ("done", 0))

    def test_sha_mismatch(self):
        error = self.report("TARGET_SHA: abcdef1\n## P0\n", "--expect-sha", "7654321", code=2)
        self.assertIn("TARGET_SHA mismatch", error)

    def test_fenced_headings_do_not_count(self):
        for marker in ("```", "~~~"):
            with self.subTest(marker=marker):
                example = f"{marker}md\n## P0\n### Fake\nLikelihood: high\n{marker}\n"
                self.assertIn("missing '## P0'", self.report(example, code=2))
                self.assertIn("VERDICT: APPROVE", self.report(example + "## P0\nNone\n"))

    def test_missing_likelihood(self):
        for level in ("P0", "P1"):
            with self.subTest(level=level):
                prefix = "## P0\nNone\n" if level == "P1" else ""
                error = self.report(f"{prefix}## {level}\n### Unrated\n", code=2)
                self.assertIn(f"missing or unrecognized Likelihood in {level}", error)

    def test_malformed_reports_fail_before_verdict(self):
        for report in (
            "## P0\n", "## P0\n- Crash\n", "## P0\n#### F1: Crash\n",
            "## P0\nNone\n```md\n### Hidden\n", "unexpected\n## P0\nNone\n",
            "## P2\n## P0\nNone\n", "## P0\nNone\n## P1\n",
            "## P0\n- None\n### Crash\nLikelihood: high\n",
            "## P0\n### Crash\nLikelihood: high\n### None\n",
        ):
            with self.subTest(report=report):
                self.report(report, code=2)

    def test_explicit_empty_sections(self):
        output = self.report("## P2\n### Nil\n## P1\nN/A\n## P0\n- None\n")
        self.assertIn("VERDICT: APPROVE", output)

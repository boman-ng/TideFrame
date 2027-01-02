import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts"


class TriageTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(temp)

    def report(self, text: str | None, *args: str | Path, code: int = 0) -> str:
        path = self.root / "static-r1.md"
        if text is not None:
            path.write_text(text)
        result = subprocess.run(
            [SCRIPTS / "triage.py", path, *args],
            cwd=self.root,
            env=dict(os.environ, RUN_DIR=""),
            text=True,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertEqual(result.stdout, "")
        return result.stderr if code else result.stdout

    def test_low_risk_approves_with_high_p1_triage(self) -> None:
        output = self.report(
            "TARGET_SHA: `abcdef1234`\n## P0\n### Rare\nLikelihood: low\n"
            "## P1\n### Review\nsrc/app.py:42\nLikelihood: high\n"
            "### Deferred\nLikelihood: medium\n## P2\n### Polish\n",
            "--expect-sha",
            "ABCDEF1",
        )
        self.assertEqual(
            output.splitlines(),
            [
                "VERDICT: APPROVE",
                "TRIAGED: P2=1 P1=2 P1_high=1 P0_dropped_low=1 P0_kept=0",
                "",
                "HIGH_P1_TRIAGE:",
                "",
                "### Review",
                "src/app.py:42",
                "Likelihood: high",
            ],
        )

    def test_malformed_second_finding_cannot_hide_high_likelihood(self) -> None:
        prefix = "## P0\n### F1\nLikelihood: Low\n"
        for marker in ("#", "##", "####", "#####", "######", "-"):
            with self.subTest(marker=marker):
                error = self.report(f"{prefix}{marker} F2: Crash\nLikelihood: High\n", code=2)
                if marker == "-":
                    self.assertIn("multiple Likelihood entries in finding: F1", error)
                else:
                    self.assertIn(f"unexpected heading level: {marker} F2: Crash", error)

    def test_retains_medium_and_high_and_updates_trace(self) -> None:
        run = self.root / "run"

        def trace(command: str, *args: str) -> None:
            subprocess.run(
                [SCRIPTS / "trace.py", command, "--run-dir", run, *args],
                cwd=self.root,
                check=True,
                capture_output=True,
                timeout=10,
            )

        trace("init", "--title", "Review", "--track", "Direct", "--base-sha", "abcdef1")
        verifier = ("--role", "Static Verifier", "--status", "running")
        trace("node", "--id", "p3-static-r1", *verifier)
        path = run / "trace.json"
        before = path.read_bytes()
        options = ("--check", "--run-dir", run, "--expect-sha", "abcdef1")
        valid = "TARGET_SHA: abcdef1\n## P0\nNone\n"
        self.assertEqual(self.report(valid, *options), "OK: valid static report\n")
        self.assertEqual(path.read_bytes(), before)
        error = self.report("## P0\nNone\n", *options, code=2)
        for fix in (
            "TARGET_SHA: abcdef1",
            "## P2",
            "## P1",
            "## P0",
            "### F<k>: <title>",
            "Likelihood: High | Medium | Low",
        ):
            self.assertIn(fix, error)
        self.assertEqual(path.read_bytes(), before)
        output = self.report(
            "TARGET_SHA: abcdef1\n## P0\n### Loss\nLikelihood: medium\n"
            "### Crash\nLikelihood: high\n### Rare\nLikelihood: low\n"
            "## P1\n### Review\nsrc/app.py:42\nLikelihood: high\n",
            "--expect-sha",
            "abcdef1234",
            "--run-dir",
            run,
        )
        self.assertTrue(output.startswith("VERDICT: REQUEST_CHANGES\n"))
        self.assertIn("P0_dropped_low=1 P0_kept=2", output)
        self.assertIn("### Loss\nLikelihood: medium", output)
        self.assertIn("### Crash\nLikelihood: high", output)
        self.assertNotIn("Rare", output)
        (node,) = json.loads(path.read_text())["nodes"]
        self.assertEqual(
            (node["id"], node["status"], node["level"]), ("p3-static-r1", "warning", "L3")
        )
        self.assertEqual((node["sha"], node["p0_kept"]), ("abcdef1", 2))
        self.assertTrue(node["excerpt"].endswith("HIGH_P1_TRIAGE: 1\n- Review [src/app.py:42]"))
        trace("node", "--id", "p3-static-r2", *verifier)
        self.report(valid, "--run-dir", run)
        first, second = json.loads(path.read_text())["nodes"]
        self.assertEqual((first["status"], second["status"]), ("done", "running"))
        self.report("## P0\n### None\n", "--run-dir", run, "--node-id", "p3-static-r2")
        node = json.loads(path.read_text())["nodes"][1]
        self.assertEqual((node["status"], node["p0_kept"]), ("done", 0))

    def test_missing_report(self) -> None:
        error = self.report(None, "--check", code=2)
        self.assertIn("static-r1.md", error)
        self.assertNotIn("## P0", error)

    def test_sha_mismatch(self) -> None:
        error = self.report("TARGET_SHA: abcdef1\n## P0\n", "--expect-sha", "7654321", code=2)
        self.assertIn("TARGET_SHA mismatch", error)
        self.assertIn("Use TARGET_SHA: 7654321", error)

    def test_fenced_headings_do_not_count(self) -> None:
        for marker in ("```", "~~~"):
            with self.subTest(marker=marker):
                example = f"{marker}md\n## P0\n### Fake\nLikelihood: high\n{marker}\n"
                self.assertIn("missing '## P0'", self.report(example, code=2))
                self.assertIn("VERDICT: APPROVE", self.report(example + "## P0\nNone\n"))

    def test_missing_likelihood(self) -> None:
        for level in ("P0", "P1"):
            with self.subTest(level=level):
                prefix = "## P0\nNone\n" if level == "P1" else ""
                error = self.report(f"{prefix}## {level}\n### Unrated\n", code=2)
                self.assertIn(f"missing or unrecognized Likelihood in {level}", error)

    def test_malformed_reports_fail_before_verdict(self) -> None:
        for report in (
            "## P0\n",
            "## P0\n- Crash\n",
            "## P0\n#### F1: Crash\n",
            "## P0\nNone\n```md\n### Hidden\n",
            "unexpected\n## P0\nNone\n",
            "## P2\n## P0\nNone\n",
            "## P0\nNone\n## P1\n",
            "## P0\n- None\n### Crash\nLikelihood: high\n",
            "## P0\n### Crash\nLikelihood: high\n### None\n",
        ):
            with self.subTest(report=report):
                self.report(report, code=2)

    def test_explicit_empty_sections(self) -> None:
        output = self.report("## P2\n### Nil\n## P1\nN/A\n## P0\n- None\n")
        self.assertIn("VERDICT: APPROVE", output)

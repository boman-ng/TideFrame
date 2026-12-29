import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts/voyage_log.py"


class VoyageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-b", "main")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-m", "chore: start")
        self.run_dir = self.repo / "run"
        self.out = self.repo / "logs"

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args], cwd=self.repo, env=self.env, text=True, timeout=10
        ).strip()

    def voyage(self, command, *args, spec=None):
        result = subprocess.run(
            [SCRIPT, command, "--run-dir", self.run_dir, *args],
            cwd=self.repo, env=self.env, text=True, capture_output=True, timeout=10,
            input=json.dumps(spec) if spec is not None else None,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads((self.run_dir / "voyage.json").read_text())
        self.assertEqual(result.stdout, f"VOYAGE: {state['html_path']}\n")
        return state

    def init(self, title="Test"):
        return self.voyage("init", "--title", title, "--track", "Direct",
                           "--out-dir", self.out, "--keep", "2")

    def test_default_output_keeps_git_status_clean(self):
        with tempfile.TemporaryDirectory() as run:
            self.run_dir = Path(run)
            self.voyage("init", "--title", "Test", "--track", "Direct")
            self.assertTrue((self.repo / ".agent/voyages/latest.html").is_file())
            self.voyage("finalize")
            exclude = self.repo / self.git("rev-parse", "--git-path", "info/exclude")
            self.assertEqual(exclude.read_text().splitlines().count("/.agent/voyages/"), 1)
            self.assertEqual(self.git("status", "--porcelain"), "")
            (self.repo / ".agent/unrelated").touch()
            self.assertEqual(self.git("status", "--porcelain", "-uall"), "?? .agent/unrelated")

    def test_waves_and_resolution_require_completed_causal_fix(self):
        start = self.init()
        self.assertEqual(start["base_sha"], self.git("rev-parse", "HEAD")[:7])
        self.assertEqual(start["status"], "running")
        self.voyage("node", "--id", "gate", "--status", "failed")
        edges = [
            {"from": "gate", "to": "review", "kind": "double_loop"},
            {"from": "gate", "to": "fix", "kind": "causal_fix"},
        ]
        state = self.voyage("batch", "--spec", "-", spec={
            "nodes": [
                {"id": "join", "parents": ["review", "fix"], "status": "done"},
                {"id": "review", "status": "done"},
                {"id": "fix", "status": "running"},
            ],
            "edges": edges,
        })
        self.assertCountEqual(state["edges"], edges)
        self.assertEqual({n["id"]: n["wave"] for n in state["nodes"]},
                         {"gate": 0, "review": 1, "fix": 1, "join": 2})
        self.assertEqual(self.voyage("finalize")["status"], "failed")
        self.voyage("node", "--id", "fix", "--status", "done")
        final = self.voyage("finalize")
        self.assertEqual(final["status"], "completed")
        self.assertEqual(final["nodes"][0]["status"], "failed")

    def test_embedded_data_escapes_html_and_round_trips(self):
        state = self.init("</script><>&")
        html = Path(state["html_path"]).read_text()
        self.assertNotIn("{{DATA}}", html)
        data = re.search(r'<script id="voyage-data" type="application/json">(.*?)</script>', html)
        self.assertIsNotNone(data)
        self.assertNotRegex(data[1], r"[<>&]")
        self.assertIn(r"\u003c\u003e\u0026", data[1])
        self.assertEqual(json.loads(data[1]), state)

    def test_latest_symlink_replaced_and_oldest_pruned(self):
        latest = self.out / "latest.html"
        pages = []
        for i in range(3):
            self.run_dir = self.repo / f"run-{i}"
            page = Path(self.init()["html_path"])
            pages.append(page)
            self.assertTrue(latest.is_symlink())
            self.assertEqual(latest.readlink(), Path(page.name))
            self.assertTrue(latest.is_file())
            self.assertFalse(list(self.out.glob(".voyage-*")))
            # Make retention independent of filesystem timestamp resolution.
            os.utime(page, (100 + i, 100 + i))
        self.assertCountEqual(self.out.glob("*.html"), [latest, *pages[1:]])

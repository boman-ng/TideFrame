import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts/trace.py"


class TraceTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.repo = Path(temp)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        self.git("commit", "--allow-empty", "-m", "chore: start")
        self.exclude = self.repo / self.git("rev-parse", "--git-path", "info/exclude")
        self.run_dir = self.repo / "run"
        self.out = self.repo / "logs"

    def git(self, *args: str | Path) -> str:
        return subprocess.check_output(
            ["git", *args], cwd=self.repo, env=self.env, text=True, timeout=10
        ).strip()

    def trace(
        self, command: str, *args: str | Path, spec: dict[str, object] | None = None
    ) -> dict[str, Any]:
        result = subprocess.run(
            [SCRIPT, command, "--run-dir", self.run_dir, *args],
            cwd=self.repo,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=10,
            input=json.dumps(spec) if spec is not None else None,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        state = json.loads((self.run_dir / "trace.json").read_text())
        self.assertEqual(result.stdout, f"TRACE: {state['html_path']}\n")
        return state

    def init(self, title: str = "Test") -> dict[str, Any]:
        return self.trace(
            "init", "--title", title, "--track", "Direct", "--out-dir", self.out, "--keep", "2"
        )

    def test_invalid_arguments_show_subcommand_options(self) -> None:
        for command, required, expected in (
            (
                "node",
                ("--id", "check"),
                ("--role", "--level", "L5", "--edge-kind", "double_loop", "running", "rolled_back"),
            ),
            ("finalize", (), ("--head-sha", "--summary", "completed", "failed", "escalated")),
        ):
            for invalid in (("--unknown",), ("--status", "invalid")):
                with self.subTest(command=command, invalid=invalid):
                    result = subprocess.run(
                        [SCRIPT, command, *required, *invalid],
                        cwd=self.repo,
                        env=self.env,
                        text=True,
                        capture_output=True,
                        timeout=10,
                    )
                    self.assertEqual(result.returncode, 2)
                    for option in ("--run-dir", "--status", *expected):
                        self.assertIn(option, result.stderr)

    def test_default_output_keeps_git_status_clean(self) -> None:
        self.env["RUN_DIR"] = ""
        result = subprocess.run(
            [SCRIPT, "finalize"], cwd=self.repo, env=self.env, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Provide --run-dir or set RUN_DIR", result.stderr)
        self.assertIn("--run-dir RUN_DIR", result.stderr)
        with tempfile.TemporaryDirectory() as run:
            self.run_dir = Path(run)
            self.trace("init", "--title", "Test", "--track", "Direct")
            self.assertTrue((self.repo / ".agent/traces/latest.html").is_file())
            self.trace("finalize")
            self.assertEqual(self.exclude.read_text().splitlines().count("/.agent/traces/"), 1)
            self.assertEqual(self.git("status", "--porcelain"), "")
            (self.repo / ".agent/unrelated").touch()
            self.assertEqual(self.git("status", "--porcelain", "-uall"), "?? .agent/unrelated")

    def test_nested_repo_excludes_output_once_across_runs(self) -> None:
        nested = self.repo / "project"
        nested.mkdir()
        self.exclude.write_text("/prior")
        (self.repo / ".gitignore").write_text("/.agent/*\n!/.agent/keep\n")
        self.git("add", ".gitignore")
        self.git("commit", "-m", "chore: ignore root artifacts")
        for track in ("Phased", "Sweep"):
            with tempfile.TemporaryDirectory() as run:
                self.run_dir = Path(run)
                self.trace("init", "--repo", nested, "--title", "Test", "--track", track)
                self.assertTrue((nested / ".agent/traces/latest.html").is_symlink())
                self.assertEqual(self.exclude.read_text(), "/prior\n/project/.agent/traces/\n")
                self.assertEqual(self.git("status", "--porcelain"), "")

    def test_exclude_entry_survives_negation_without_duplicates(self) -> None:
        self.exclude.write_text("/logs/\n!/logs/\n")
        self.init()
        self.assertEqual(self.exclude.read_text(), "/logs/\n!/logs/\n")
        self.exclude.write_text("")
        state = self.trace("node", "--id", "review", "--level", "L5", "--edge-label", "root")
        self.assertNotIn("edge_label", state["nodes"][0])
        self.assertEqual(state["nodes"][0]["level"], "L5")
        self.trace("finalize")
        self.assertEqual(self.exclude.read_text(), "")

    def test_running_node_blocks_completion(self) -> None:
        self.init()
        self.trace("node", "--id", "slice", "--status", "running")
        self.assertEqual(self.trace("finalize")["status"], "failed")
        self.trace("node", "--id", "slice", "--status", "done")
        self.assertEqual(self.trace("finalize")["status"], "completed")

    def test_waves_and_resolution_require_completed_causal_fix(self) -> None:
        start = self.init()
        self.assertEqual(start["base_sha"], self.git("rev-parse", "HEAD")[:7])
        self.assertEqual(start["status"], "running")
        self.trace("node", "--id", "gate", "--status", "failed")
        edges = [
            {"from": "gate", "to": "review", "kind": "double_loop"},
            {"from": "gate", "to": "fix", "kind": "causal_fix"},
        ]
        state = self.trace(
            "batch",
            "--spec",
            "-",
            spec={
                "nodes": [
                    {"id": "join", "parents": ["review", "fix"], "status": "done"},
                    {"id": "review", "status": "done"},
                    {"id": "fix", "status": "running"},
                ],
                "edges": edges,
            },
        )
        self.assertCountEqual(state["edges"], edges)
        self.assertEqual(
            {n["id"]: n["wave"] for n in state["nodes"]},
            {"gate": 0, "review": 1, "fix": 1, "join": 2},
        )
        self.assertEqual(self.trace("finalize")["status"], "failed")
        self.trace("node", "--id", "fix", "--status", "done")
        final = self.trace("finalize")
        self.assertEqual(final["status"], "completed")
        self.assertEqual(final["nodes"][0]["status"], "failed")

    def test_embedded_data_escapes_html_and_round_trips(self) -> None:
        state = self.init("</script><>&")
        html = Path(state["html_path"]).read_text()
        self.assertNotIn("{{DATA}}", html)
        data = re.search(r'<script id="trace-data" type="application/json">(.*?)</script>', html)
        assert data is not None
        self.assertNotRegex(data[1], r"[<>&]")
        self.assertIn(r"\u003c\u003e\u0026", data[1])
        self.assertEqual(json.loads(data[1]), state)

    def test_latest_symlink_replaced_and_oldest_pruned(self) -> None:
        latest = self.out / "latest.html"
        pages: list[Path] = []
        for i in range(3):
            if i == 2:
                self.run_dir = self.repo / "run-0"
                self.trace("node", "--id", "late", "--status", "done")
            self.run_dir = self.repo / f"run-{i}"
            page = Path(self.init()["html_path"])
            pages.append(page)
            self.assertTrue(latest.is_symlink())
            self.assertEqual(latest.readlink(), Path(page.name))
            self.assertTrue(latest.is_file())
            self.assertFalse(list(self.out.glob(".trace-*")))
            os.utime(page, (100 + i, 100 + i))
        self.assertCountEqual(self.out.glob("*.html"), [latest, *pages[1:]])

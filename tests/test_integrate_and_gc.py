import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts"


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.repo = root / "repo"
        self.repo.mkdir()
        self.wt = root / "linked"
        self.run_dir = root / "run"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", RUN_DIR="")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        (self.repo / "base").write_text("original\n")
        self.git("add", "base")
        self.git("commit", "-m", "chore: start")
        self.original = self.git("rev-parse", "HEAD")
        self.execute(SCRIPTS / "voyage_log.py", "init", "--title", "Test", "--track", "Direct",
                     "--run-dir", self.run_dir, "--out-dir", root / "logs")

    def execute(self, *args, code=0):
        result = subprocess.run(args, cwd=self.repo, env=self.env, capture_output=True,
                                text=True, timeout=15)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stderr if code else result.stdout

    def git(self, *args):
        return self.execute("git", *args).strip()

    def cli(self, command, *args, code=0):
        return self.execute(SCRIPTS / "integrate_and_gc.py", command, "--repo", self.repo,
                            "--run-dir", self.run_dir, *args, code=code)

    def prepare(self, subject="feat(core): add feature"):
        self.git("worktree", "add", "-b", "t3/feature", self.wt)
        (self.wt / "feature").write_text("landed\n")
        self.git("-C", self.wt, "add", "feature")
        self.git("-C", self.wt, "commit", "-m", subject)

    def integrate(self, *args, code=0):
        return self.cli("integrate", "--worktree", self.wt, *args, code=code)

    def node(self):
        node, = json.loads((self.run_dir / "voyage.json").read_text())["nodes"]
        self.assertEqual(node["id"], "feature")
        return node

    def assert_retained(self):
        self.assertEqual(self.git("rev-parse", "HEAD"), self.original)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse((self.repo / "feature").exists())
        self.assertEqual((self.wt / "feature").read_text(), "landed\n")
        self.assertEqual(self.git("-C", self.wt, "branch", "--show-current"), "t3/feature")

    def test_gate_runs_on_cherry_pick_then_collects_worktree_and_branch(self):
        self.prepare()
        log = self.run_dir / "gate.log"
        output = self.integrate("--owned", "feature", "--check-cmd", "cat feature", "--log-file", log)
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.original)
        self.assertIn(f"INTEGRATED: {head} (1 commits, 1 files) | GC:", output)
        self.assertEqual(log.read_text(), "landed\n")
        self.assertEqual((self.repo / "feature").read_text(), "landed\n")
        self.assertFalse(self.wt.exists())
        self.assertNotIn(str(self.wt), self.git("worktree", "list", "--porcelain"))
        self.assertEqual(self.git("branch", "--list", "t3/feature"), "")
        node = self.node()
        self.assertEqual((node["status"], node["rung"], node["sha"]), ("done", "R4", head[:7]))

    def test_outside_ownership_rejected(self):
        self.prepare()
        self.assertIn("Outside --owned: feature", self.integrate("--owned", "feat", code=1))
        self.assert_retained()

    def test_invalid_subject_requires_rewrite(self):
        self.prepare("unfinished")
        self.assertIn("Invalid commit subject", self.integrate(code=1))
        self.assert_retained()
        self.integrate("--rewrite-message", "fix: finish")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "fix: finish")

    def test_failed_gate_restores_tracked_files_and_retains_checkout(self):
        self.prepare()
        error = self.integrate("--check-cmd", "cat feature && echo changed > base && exit 9", code=1)
        self.assertIn("Check failed (exit=9):\nlanded", error)
        self.assert_retained()
        self.assertEqual((self.repo / "base").read_text(), "original\n")
        node = self.node()
        self.assertEqual(node["status"], "rolled_back")
        self.assertIn("exit=9", node["excerpt"])

    def test_clean_sweeps_scratch_and_finalizes(self):
        scratch = self.run_dir / "scratch"
        scratch.mkdir()
        (scratch / "file").touch()
        output = self.cli("assert-clean")
        self.assertIn("HYGIENE: CLEAN", output)
        self.assertFalse(scratch.exists())
        state = json.loads((self.run_dir / "voyage.json").read_text())
        self.assertEqual(state["status"], "completed")
        self.assertIn(f"VOYAGE: {state['html_path']}", output)

    def test_worktree_leak(self):
        self.git("worktree", "add", "--detach", self.wt)
        self.assertIn(f"worktree: {self.wt}", self.cli("assert-clean", code=1))

    def test_ephemeral_branch_leaks(self):
        for branch in ("t3/temp", "wip/temp"):
            with self.subTest(branch=branch):
                self.git("branch", branch)
                self.assertIn(f"branch: {branch}", self.cli("assert-clean", code=1))
                self.git("branch", "-D", branch)

    def test_dirty_tree(self):
        (self.repo / "stray").touch()
        self.assertIn("dirty: ?? stray", self.cli("assert-clean", code=1))

    @unittest.skipUnless(Path("/proc/self/cmdline").exists(), "requires procfs")
    def test_live_process_in_run_directory(self):
        with subprocess.Popen([sys.executable, "-B", "-c", "input()"],
                              cwd=self.run_dir, stdin=subprocess.PIPE) as child:
            try:
                self.assertIn(f"process: pid={child.pid} ", self.cli("assert-clean", code=1))
            finally:
                child.terminate()

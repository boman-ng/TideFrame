import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tideframe/scripts"


class IntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = self.enterContext(tempfile.TemporaryDirectory())
        root = Path(temp).resolve()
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
        self.execute(
            SCRIPTS / "trace.py",
            "init",
            "--title",
            "Test",
            "--track",
            "Direct",
            "--run-dir",
            self.run_dir,
            "--out-dir",
            root / "logs",
        )

    def execute(self, *args: str | Path, code: int = 0) -> str:
        result = subprocess.run(
            args, cwd=self.repo, env=self.env, capture_output=True, text=True, timeout=15
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stderr if code else result.stdout

    def git(self, *args: str | Path) -> str:
        return self.execute("git", *args).strip()

    def cli(self, command: str, *args: str | Path, code: int = 0) -> str:
        options: tuple[str | Path, ...] = ("--repo", self.repo)
        if command != "discard":
            options += ("--run-dir", self.run_dir)
        return self.execute(SCRIPTS / "worktree.py", command, *options, *args, code=code)

    def prepare(self, subject: str = "feat(core): add feature") -> None:
        self.git("worktree", "add", "-b", "t3/feature", self.wt)
        (self.wt / "feature").write_text("landed\n")
        self.git("-C", self.wt, "add", "feature")
        self.git("-C", self.wt, "commit", "-m", subject)

    def integrate(self, *args: str | Path, node_id: str = "feature", code: int = 0) -> str:
        return self.cli("integrate", "--worktree", self.wt, "--node-id", node_id, *args, code=code)

    def node(self) -> dict[str, str]:
        (node,) = json.loads((self.run_dir / "trace.json").read_text())["nodes"]
        self.assertEqual(node["id"], "feature")
        return node

    def assert_retained(self) -> None:
        self.assertEqual(self.git("rev-parse", "HEAD"), self.original)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse((self.repo / "feature").exists())
        self.assertEqual((self.wt / "feature").read_text(), "landed\n")
        self.assertEqual(self.git("-C", self.wt, "branch", "--show-current"), "t3/feature")

    def test_gate_runs_on_cherry_pick_then_collects_worktree_and_branch(self) -> None:
        self.prepare()
        log = self.run_dir / "gate.log"
        output = self.integrate(
            "--owned", "feature", "--check-cmd", "cat feature", "--log-file", log
        )
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.original)
        self.assertIn(f"INTEGRATED: {head} (1 commits, 1 files) | GC:", output)
        self.assertEqual(log.read_text(), "landed\n")
        self.assertEqual((self.repo / "feature").read_text(), "landed\n")
        self.assertFalse(self.wt.exists())
        self.assertNotIn(str(self.wt), self.git("worktree", "list", "--porcelain"))
        self.assertEqual(self.git("branch", "--list", "t3/feature"), "")
        node = self.node()
        self.assertEqual(node["role"], "Implementer")
        self.assertEqual((node["status"], node["level"], node["sha"]), ("done", "L4", head[:7]))

    def register_running(self, node_id: str = "feature", *args: str) -> None:
        self.execute(
            SCRIPTS / "trace.py",
            "node",
            "--run-dir",
            self.run_dir,
            "--id",
            node_id,
            "--status",
            "running",
            *args,
        )

    def test_hidden_untracked_file_blocks_integration_and_clean(self) -> None:
        self.prepare()
        self.git("config", "status.showUntrackedFiles", "no")
        patch = self.repo / "user.patch"
        patch.write_text("keep")
        error = self.integrate("--check-cmd", "touch gate.out && exit 9", code=1)
        self.assertIn(f"Dirty checkout: {self.repo}", error)
        self.assert_retained()
        self.assertIn("dirty: ?? user.patch", self.cli("clean", code=1))
        self.assertEqual(patch.read_text(), "keep")

    def test_integration_requires_node_id_before_landing(self) -> None:
        self.prepare()
        error = self.cli("integrate", "--worktree", self.wt, code=2)
        self.assertIn("--node-id", error)
        self.assertIn("Missing --node-id", self.integrate(node_id="  ", code=1))
        self.assert_retained()

    def test_retry_uses_registered_id_instead_of_branch_name(self) -> None:
        self.prepare()
        self.git("-C", self.wt, "branch", "-m", "t3/uuid")
        self.register_running("slice-a", "--role", "Refactorer")
        error = self.integrate("--owned", "other", node_id="slice-a", code=1)
        self.assertIn("Outside --owned: feature", error)
        self.integrate("--owned", "feature", node_id="slice-a")
        self.cli("clean")
        state = json.loads((self.run_dir / "trace.json").read_text())
        (node,) = state["nodes"]
        self.assertEqual((node["id"], node["status"]), ("slice-a", "done"))
        self.assertEqual(node["role"], "Refactorer")
        self.assertEqual(state["status"], "completed")

    def test_parallel_integration_updates_only_selected_node(self) -> None:
        self.prepare()
        self.register_running("slice-a")
        self.register_running("slice-b")
        self.integrate(node_id="slice-b")
        state = json.loads((self.run_dir / "trace.json").read_text())
        self.assertCountEqual(
            [(n["id"], n["status"]) for n in state["nodes"]],
            [("slice-a", "running"), ("slice-b", "done")],
        )

    def test_outside_ownership_rejected(self) -> None:
        self.prepare()
        self.register_running()
        self.assertIn("Outside --owned: feature", self.integrate("--owned", "feat", code=1))
        self.assert_retained()
        self.assertEqual(self.node()["status"], "rolled_back")

    def test_invalid_subject_requires_rewrite(self) -> None:
        self.prepare("unfinished")
        self.assertIn("Invalid commit subject", self.integrate(code=1))
        self.assert_retained()
        self.assertEqual(self.node()["status"], "rolled_back")
        self.integrate("--rewrite-message", "fix: finish", "--role", "Refactorer")
        self.assertEqual(self.node()["role"], "Refactorer")
        self.assertEqual(self.node()["level"], "L2")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "fix: finish")

    def test_failed_gate_restores_tracked_files_and_retains_checkout(self) -> None:
        self.prepare()
        with (self.repo / ".git/info/exclude").open("a") as exclude:
            exclude.write("\n.venv/\n")
        ignored = self.repo / ".venv" / "marker"
        ignored.parent.mkdir()
        ignored.write_text("keep")
        error = self.integrate(
            "--check-cmd",
            "cat feature && echo changed > base && touch generated.txt && exit 9",
            code=1,
        )
        self.assertIn("Check failed (exit=9):\nlanded", error)
        self.assert_retained()
        self.assertEqual(ignored.read_text(), "keep")
        self.assertEqual((self.repo / "base").read_text(), "original\n")
        node = self.node()
        self.assertEqual(node["status"], "rolled_back")
        self.assertIn("exit=9", node["excerpt"])

    def test_retry_replaces_rollback_verdict_and_timing(self) -> None:
        self.prepare()
        self.register_running()
        self.integrate("--check-cmd", "exit 9", code=1)
        failed = self.node()
        self.assertEqual(failed["status"], "rolled_back")
        self.integrate("--check-cmd", "test -f feature")
        done = self.node()
        self.assertEqual(done["status"], "done")
        with self.subTest(field="verdict"):
            self.assertEqual(
                done["verdict"], "Integrated changes across 1 file(s).\nSlice gate check passed."
            )
        with self.subTest(field="finished_at"):
            self.assertGreater(done["finished_at"], failed["finished_at"])
        with self.subTest(field="duration_sec"):
            self.assertGreater(done["duration_sec"], failed["duration_sec"])

    def test_clean_sweeps_scratch_and_recordings_and_preserves_reports(self) -> None:
        disposable = [self.run_dir / name for name in ("scratch", "recordings")]
        for directory in disposable:
            directory.mkdir()
            (directory / "file").touch()
        report = self.run_dir / "report.md"
        report.write_text("Findings")
        self.env["RUN_DIR"] = str(self.run_dir)
        output = self.execute(SCRIPTS / "worktree.py", "clean")
        for directory in disposable:
            self.assertFalse(directory.exists())
        self.assertEqual(report.read_text(), "Findings")
        state = json.loads((self.run_dir / "trace.json").read_text())
        self.assertEqual(state["status"], "completed")
        self.assertEqual(
            output,
            "CLEAN: worktrees=1 ephemeral_branches=0 clean_tree=true\n"
            f"TRACE: {state['html_path']}\n",
        )

    def test_discard_requires_linked_checkout_and_only_deletes_ephemeral_branch(self) -> None:
        self.prepare()
        for path in (self.repo, self.run_dir):
            error = self.cli("discard", "--worktree", path, code=1)
            self.assertIn("Not a separate linked worktree", error)
            self.assertTrue(path.is_dir())
        self.assertIn(f"worktree: {self.wt}", self.cli("clean", code=1))
        self.assert_retained()
        (self.wt / "dirty").touch()
        output = self.cli("discard", "--worktree", self.wt)
        self.assertEqual(output, f"DISCARDED: {self.wt} & t3/feature\n")
        self.assertFalse(self.wt.exists())
        self.cli("clean")
        self.git("worktree", "add", "-b", "keep", self.wt)
        output = self.cli("discard", "--worktree", self.wt)
        self.assertEqual(output, f"DISCARDED: {self.wt}\n")
        self.assertFalse(self.wt.exists())
        self.assertEqual(self.git("rev-parse", "keep"), self.original)

    def test_worktree_leak(self) -> None:
        self.wt = self.run_dir / "scratch"
        self.git("worktree", "add", "--detach", self.wt)
        self.assertIn(f"worktree: {self.wt}", self.cli("clean", code=1))
        self.assertTrue((self.wt / ".git").is_file())

    def test_ephemeral_branch_leaks(self) -> None:
        for branch in ("t3/temp", "wip/temp"):
            with self.subTest(branch=branch):
                self.git("branch", branch)
                self.assertIn(f"branch: {branch}", self.cli("clean", code=1))
                self.git("branch", "-D", branch)

    def test_dirty_tree(self) -> None:
        (self.repo / "stray").touch()
        self.assertEqual("LEAKS:\ndirty: ?? stray\n", self.cli("clean", code=1))

    @unittest.skipUnless(Path("/proc/self/cmdline").exists(), "requires procfs")
    def test_live_process_in_run_directory(self) -> None:
        with subprocess.Popen(
            [sys.executable, "-B", "-c", "input()"], cwd=self.run_dir, stdin=subprocess.PIPE
        ) as child:
            try:
                self.assertIn(f"process: pid={child.pid} ", self.cli("clean", code=1))
            finally:
                child.terminate()

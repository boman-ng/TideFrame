"""Black-box CLI behavioral tests for plugins/tideframe/scripts/tide against real Git repos."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TIDE_SCRIPT = REPO_ROOT / "plugins" / "tideframe" / "scripts" / "tide"
NOTES_REF = "refs/notes/tideframe-attestations"


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def has_tree_note(repo: Path, tree_sha: str) -> bool:
    proc = subprocess.run(
        ["git", "-C", str(repo), "notes", f"--ref={NOTES_REF}", "show", tree_sha],
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0


def init_repo(root: Path) -> Path:
    repo = root / "repo"
    repo.mkdir()
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Tide Test")
    git(repo, "config", "user.email", "tide@example.com")
    (repo / "app.py").write_text("def greet():\n    return 'hi'\n", encoding="utf-8")
    (repo / "tests").mkdir()
    (repo / "tests" / "test_app.py").write_text(
        "import time\n\ndef test_a():\n    time.sleep(0.01)\n    time.sleep(0.01)\n    assert True\n",
        encoding="utf-8",
    )
    git(repo, "add", ".")
    git(repo, "commit", "-m", "chore: init")
    return repo


def run_tide(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TIDE_SCRIPT), *args, "--repo", str(repo)],
        capture_output=True,
        text=True,
    )


class TestTideGateAndPromote(unittest.TestCase):
    def test_gate_and_promote_happy_path_and_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            wt = Path(td) / "wt-feat"
            git(repo, "worktree", "add", "-b", "tide/feat-one", str(wt), "main")
            (wt / "app.py").write_text("def greet():\n    return 'hello'\n", encoding="utf-8")
            git(wt, "add", "app.py")
            git(wt, "commit", "-m", "feat: greet\n\nUnit-ID: feat-one\nPhase: rising")

            g = run_tide(
                wt,
                "gate",
                "--tier",
                "release",
                "--cmd",
                "python3 -c \"assert open('app.py').read().find('hello') != -1\"",
                "--json",
            )
            self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
            gdata = json.loads(g.stdout)
            self.assertTrue(gdata["ok"])
            self.assertEqual(gdata["tier"], "release")
            tree_sha = git(wt, "rev-parse", "HEAD^{tree}")
            self.assertEqual(gdata["tree"], tree_sha)
            self.assertEqual(git(repo, "cat-file", "-t", tree_sha), "tree")
            self.assertTrue(has_tree_note(repo, tree_sha))

            main_before = git(repo, "rev-parse", "main")
            dr = run_tide(repo, "promote", "tide/feat-one", "--dry-run", "--json")
            self.assertEqual(dr.returncode, 0, dr.stdout + dr.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_before)

            # Cleanup must fail atomically BEFORE advancing main while worktree is still attached
            pr_locked = run_tide(repo, "promote", "tide/feat-one", "--cleanup")
            self.assertNotEqual(pr_locked.returncode, 0)
            self.assertIn("checked out in worktree", pr_locked.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_before)

            git(repo, "worktree", "remove", str(wt))

            pr = run_tide(repo, "promote", "tide/feat-one", "--cleanup", "--json")
            self.assertEqual(pr.returncode, 0, pr.stdout + pr.stderr)
            pdata = json.loads(pr.stdout)
            self.assertTrue(pdata["ok"])
            self.assertEqual(pdata["tree"], tree_sha)
            self.assertEqual(pdata["cleaned_branches"], ["tide/feat-one"])
            self.assertEqual(git(repo, "rev-parse", "main^{tree}"), tree_sha)
            self.assertEqual(git(repo, "branch", "--list", "tide/feat-one"), "")

    def test_gate_fails_closed_without_writing_notes_on_errors_or_dirty_tree(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            tree_sha = git(repo, "rev-parse", "HEAD^{tree}")

            # 1. Failing command writes NO note
            r_fail = run_tide(repo, "gate", "--cmd", "python3 -c 'import sys; sys.exit(2)'")
            self.assertNotEqual(r_fail.returncode, 0)
            self.assertIn("gate command failed", r_fail.stdout)
            self.assertFalse(has_tree_note(repo, tree_sha))

            # 2. Command that dirties working tree fails closed and writes NO note
            r_dirt_cmd = run_tide(
                repo,
                "gate",
                "--cmd",
                "python3 -c \"open('untracked.tmp', 'w').write('x')\"",
            )
            self.assertNotEqual(r_dirt_cmd.returncode, 0)
            self.assertIn("uncommitted modifications", r_dirt_cmd.stderr)
            self.assertFalse(has_tree_note(repo, tree_sha))
            (repo / "untracked.tmp").unlink()

            # 3. Pre-existing dirty working tree fails closed and writes NO note
            (repo / "app.py").write_text("# dirty\n", encoding="utf-8")
            r_dirty = run_tide(repo, "gate", "--cmd", "python3 -c 'pass'")
            self.assertNotEqual(r_dirty.returncode, 0)
            self.assertIn("uncommitted changes", r_dirty.stderr)
            self.assertFalse(has_tree_note(repo, tree_sha))

    def test_gate_non_head_ref_executes_against_target_ref_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            git(repo, "checkout", "-b", "tide/other")
            (repo / "marker.txt").write_text("from-other\n", encoding="utf-8")
            git(repo, "add", "marker.txt")
            git(repo, "commit", "-m", "feat: marker")
            git(repo, "checkout", "main")
            self.assertFalse((repo / "marker.txt").exists())

            g = run_tide(
                repo,
                "gate",
                "--ref",
                "tide/other",
                "--cmd",
                "python3 -c \"assert open('marker.txt').read().strip() == 'from-other'\"",
                "--json",
            )
            self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
            gdata = json.loads(g.stdout)
            self.assertEqual(gdata["tree"], git(repo, "rev-parse", "tide/other^{tree}"))

    def test_promote_rejects_unattested_tier_tampered_diverged_and_unpromoted_cleanup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            git(repo, "checkout", "-b", "tide/u1")
            (repo / "a.txt").write_text("a\n", encoding="utf-8")
            git(repo, "add", "a.txt")
            git(repo, "commit", "-m", "feat: a")

            # Unrelated unpromoted branch
            git(repo, "checkout", "-b", "tide/unrelated", "main")
            (repo / "other.txt").write_text("other\n", encoding="utf-8")
            git(repo, "add", "other.txt")
            git(repo, "commit", "-m", "feat: unrelated")

            git(repo, "checkout", "main")
            main_sha = git(repo, "rev-parse", "main")

            # 1. Missing attestation fails and leaves main unchanged
            p1 = run_tide(repo, "promote", "tide/u1")
            self.assertNotEqual(p1.returncode, 0)
            self.assertIn("No attestation note found", p1.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_sha)

            # 2. Preview-tier rejected by default --require-tier release
            g_prev = run_tide(repo, "gate", "--ref", "tide/u1", "--tier", "preview", "--cmd", "true")
            self.assertEqual(g_prev.returncode, 0, g_prev.stderr)
            p2 = run_tide(repo, "promote", "tide/u1")
            self.assertNotEqual(p2.returncode, 0)
            self.assertIn("below required tier 'release'", p2.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_sha)

            # Explicit --require-tier preview succeeds on dry-run
            p2_ok = run_tide(repo, "promote", "tide/u1", "--require-tier", "preview", "--dry-run")
            self.assertEqual(p2_ok.returncode, 0, p2_ok.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_sha)

            # 3. Tampered notes: wrong tree, rc=1, and rc=false (Python bool==0 trap) all rejected
            u1_tree = git(repo, "rev-parse", "tide/u1^{tree}")
            tampered_cases = [
                (
                    {"schema": 1, "state": "success", "tier": "release", "tree": "0" * 40, "commands": [{"cmd": "true", "rc": 0}]},
                    "tree mismatch",
                ),
                (
                    {"schema": 1, "state": "success", "tier": "release", "tree": u1_tree, "commands": [{"cmd": "pytest", "rc": 1}]},
                    "invalid or failing command",
                ),
                (
                    {"schema": 1, "state": "success", "tier": "release", "tree": u1_tree, "commands": [{"cmd": "pytest", "rc": False}]},
                    "invalid or failing command",
                ),
            ]
            for note_obj, expected_err in tampered_cases:
                git(repo, "notes", f"--ref={NOTES_REF}", "add", "-f", "-m", json.dumps(note_obj), u1_tree)
                pt = run_tide(repo, "promote", "tide/u1")
                self.assertNotEqual(pt.returncode, 0)
                self.assertIn(expected_err, pt.stderr)
                self.assertEqual(git(repo, "rev-parse", "main"), main_sha)

            # 4. Cleanup refuses to delete unrelated unpromoted branch and leaves main unchanged
            g_rel = run_tide(repo, "gate", "--ref", "tide/u1", "--tier", "release", "--cmd", "true")
            self.assertEqual(g_rel.returncode, 0)
            p_unrel = run_tide(
                repo, "promote", "tide/u1", "--cleanup", "--cleanup-ref", "tide/unrelated"
            )
            self.assertNotEqual(p_unrel.returncode, 0)
            self.assertIn("unpromoted branch 'tide/unrelated'", p_unrel.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), main_sha)
            self.assertNotEqual(git(repo, "branch", "--list", "tide/unrelated"), "")

            # 5. Diverged main rejected even with valid release attestation
            (repo / "main_only.txt").write_text("m\n", encoding="utf-8")
            git(repo, "add", "main_only.txt")
            git(repo, "commit", "-m", "chore: advance main")
            advanced_main = git(repo, "rev-parse", "main")
            p4 = run_tide(repo, "promote", "tide/u1")
            self.assertNotEqual(p4.returncode, 0)
            self.assertIn("not a fast-forward descendant", p4.stderr)
            self.assertEqual(git(repo, "rev-parse", "main"), advanced_main)


class TestTideCompose(unittest.TestCase):
    def test_linear_compose_zero_merges_linked_worktree_guard_and_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            git(repo, "checkout", "-b", "tide/u1", "main")
            (repo / "u1.txt").write_text("one\n", encoding="utf-8")
            git(repo, "add", "u1.txt")
            git(repo, "commit", "-m", "feat: u1\n\nUnit-ID: u1\nPhase: rising")

            git(repo, "checkout", "-b", "tide/u2", "main")
            (repo / "u2.txt").write_text("two\n", encoding="utf-8")
            git(repo, "add", "u2.txt")
            git(repo, "commit", "-m", "feat: u2\n\nUnit-ID: u2\nPhase: rising")

            git(repo, "checkout", "main")

            # Linked worktree holding 'preview' MUST block compose
            wt_prev = Path(td) / "wt-prev"
            git(repo, "worktree", "add", "-b", "preview", str(wt_prev), "main")
            c_blocked = run_tide(repo, "compose", "tide/u1", "tide/u2")
            self.assertNotEqual(c_blocked.returncode, 0)
            self.assertIn("checked out in worktree", c_blocked.stderr)
            git(repo, "worktree", "remove", str(wt_prev))

            c = run_tide(repo, "compose", "tide/u1", "tide/u2", "--json")
            self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
            cdata = json.loads(c.stdout)
            self.assertEqual(len(cdata["replayed_commits"]), 2)
            self.assertEqual(git(repo, "rev-list", "--merges", "main..preview"), "")

            # Gate and promote composed preview linearly onto main with patch-equivalent cleanup
            g = run_tide(repo, "gate", "--ref", "preview", "--tier", "release", "--cmd", "true")
            self.assertEqual(g.returncode, 0, g.stderr)
            p = run_tide(
                repo,
                "promote",
                "preview",
                "--cleanup",
                "--cleanup-ref",
                "tide/u1",
                "--cleanup-ref",
                "tide/u2",
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue((repo / "u1.txt").is_file())
            self.assertTrue((repo / "u2.txt").is_file())
            self.assertEqual(git(repo, "rev-list", "--merges", "main"), "")
            self.assertEqual(git(repo, "branch", "--list", "tide/u1"), "")
            self.assertEqual(git(repo, "branch", "--list", "tide/u2"), "")

            # Conflicting branches fail closed and report conflicting ref
            git(repo, "checkout", "-b", "tide/c1", "main")
            (repo / "u1.txt").write_text("conflict-a\n", encoding="utf-8")
            git(repo, "add", "u1.txt")
            git(repo, "commit", "-m", "feat: c1")
            git(repo, "checkout", "-b", "tide/c2", "main")
            (repo / "u1.txt").write_text("conflict-b\n", encoding="utf-8")
            git(repo, "add", "u1.txt")
            git(repo, "commit", "-m", "feat: c2")
            git(repo, "checkout", "main")

            cf = run_tide(repo, "compose", "tide/c1", "tide/c2")
            self.assertNotEqual(cf.returncode, 0)
            self.assertIn("Linear composition conflict on ref 'tide/c2'", cf.stderr)


class TestTideDelta(unittest.TestCase):
    def test_delta_blocks_moves_evasion_stale_credit_and_test_bloat(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))

            # 1. Pure move/rename (net == 0, no inventory) MUST FAIL with explicit reason
            git(repo, "checkout", "-b", "tide/move-only", "main")
            git(repo, "mv", "app.py", "app_moved.py")
            git(repo, "commit", "-m", "refactor: rename")
            d_move = run_tide(repo, "delta", "--base", "main", "--head", "tide/move-only", "--json")
            self.assertNotEqual(d_move.returncode, 0)
            mdata = json.loads(d_move.stdout)
            self.assertEqual(mdata["net"], 0)
            self.assertTrue(any("must be < 0" in r for r in mdata["reasons"]))

            # 2. Evasion B1a: renaming counted text file into *.lock MUST FAIL
            git(repo, "checkout", "-b", "tide/smuggle-lock", "main")
            git(repo, "mv", "tests/test_app.py", "tests/test_app.lock")
            git(repo, "commit", "-m", "refactor: hide in lockfile")
            d_lock = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/smuggle-lock",
                "--expect-decrease",
                r"sleeps=time\.sleep\(",
                "--json",
            )
            self.assertNotEqual(d_lock.returncode, 0)
            ldata = json.loads(d_lock.stdout)
            self.assertTrue(any("evasion blocked" in r for r in ldata["reasons"]))
            # Inventory also still counted the .lock text file (2 -> 2)
            self.assertEqual(ldata["inventories"][0]["after"], 2)

            # 3. Evasion B1b: prepending NUL byte to turn text into binary MUST FAIL
            git(repo, "checkout", "-b", "tide/smuggle-bin", "main")
            orig = (repo / "tests" / "test_app.py").read_bytes()
            (repo / "tests" / "test_app.py").write_bytes(b"\x00" + orig)
            git(repo, "add", "tests/test_app.py")
            git(repo, "commit", "-m", "refactor: binary smuggle")
            d_bin = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/smuggle-bin",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--json",
            )
            self.assertNotEqual(d_bin.returncode, 0)
            bdata = json.loads(d_bin.stdout)
            self.assertTrue(any("turned into binary blob" in r for r in bdata["reasons"]))

            # 3b. Evasion B1c: renaming a file out of a scoped --expect-decrease glob MUST FAIL
            git(repo, "checkout", "-b", "tide/smuggle-glob", "main")
            git(repo, "mv", "tests/test_app.py", "tests/test_app.py.bak")
            git(repo, "commit", "-m", "refactor: hide outside glob")
            d_glob = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/smuggle-glob",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--json",
            )
            self.assertNotEqual(d_glob.returncode, 0)
            gl_data = json.loads(d_glob.stdout)
            self.assertTrue(any("renamed outside scope" in r for r in gl_data["reasons"]))

            # 4. Net <= 0 WITH strictly decreasing inventory PASSES, even with real new lockfile
            git(repo, "checkout", "-b", "tide/ebb-good", "main")
            (repo / "tests" / "test_app.py").write_text(
                "def test_a():\n    assert True\n", encoding="utf-8"
            )
            (repo / "uv.lock").write_text("line\n" * 500, encoding="utf-8")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "refactor: remove sleeps")
            d_good = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/ebb-good",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--json",
            )
            self.assertEqual(d_good.returncode, 0, d_good.stdout + d_good.stderr)
            gdata = json.loads(d_good.stdout)
            self.assertLess(gdata["net"], 0)
            self.assertIn("uv.lock", gdata["excluded_files"])
            self.assertEqual(gdata["inventories"][0]["before"], 2)
            self.assertEqual(gdata["inventories"][0]["after"], 0)

            # 5. Inventory reduction offset by test growth (net > 0) MUST FAIL unless --allow-growth
            git(repo, "checkout", "-b", "tide/ebb-bloat", "main")
            (repo / "tests" / "test_app.py").write_text(
                "def test_a():\n" + "    assert True\n" * 20, encoding="utf-8"
            )
            git(repo, "add", ".")
            git(repo, "commit", "-m", "refactor: bloat tests")
            d_bloat = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/ebb-bloat",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--json",
            )
            self.assertNotEqual(d_bloat.returncode, 0)
            self.assertTrue(any("must be <= 0" in r for r in json.loads(d_bloat.stdout)["reasons"]))

            d_override = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/ebb-bloat",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--allow-growth",
            )
            self.assertEqual(d_override.returncode, 0, d_override.stdout + d_override.stderr)

            # 6. Vacuous inventory (0 -> 0) MUST FAIL even if net < 0
            d_vac = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/ebb-good",
                "--expect-decrease",
                "nonexistent=NEVER_APPEARS",
                "--json",
            )
            self.assertNotEqual(d_vac.returncode, 0)
            self.assertTrue(any("did not strictly decrease" in r for r in json.loads(d_vac.stdout)["reasons"]))

            # 7. Stale branch credit B2: main adds 50 sleeps AFTER branch forked; branch adds 3 lines -> MUST FAIL
            git(repo, "checkout", "-b", "tide/stale-growth", "main")
            (repo / "app.py").write_text(
                "def greet():\n    x = 1\n    y = 2\n    z = 3\n    return 'hi'\n",
                encoding="utf-8",
            )
            git(repo, "add", "app.py")
            git(repo, "commit", "-m", "refactor: grew by 3")

            git(repo, "checkout", "main")
            (repo / "tests" / "test_more.py").write_text(
                "import time\n" + "time.sleep(0.01)\n" * 50, encoding="utf-8"
            )
            git(repo, "add", "tests/test_more.py")
            git(repo, "commit", "-m", "feat: main adds 50 sleeps")

            d_stale = run_tide(
                repo,
                "delta",
                "--base",
                "main",
                "--head",
                "tide/stale-growth",
                "--expect-decrease",
                r"sleeps=time\.sleep\(::tests/*.py",
                "--json",
            )
            self.assertNotEqual(d_stale.returncode, 0)
            sdata = json.loads(d_stale.stdout)
            self.assertEqual(sdata["net"], 3)
            self.assertEqual(sdata["inventories"][0]["before"], 2)
            self.assertEqual(sdata["inventories"][0]["after"], 2)


class TestTideStats(unittest.TestCase):
    def test_stats_counts_phases_strict_trailers_and_no_merge_double_count(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td))
            # 1 rising linear commit
            (repo / "feat.py").write_text("a = 1\nb = 2\nc = 3\n", encoding="utf-8")
            git(repo, "add", "feat.py")
            git(repo, "commit", "-m", "feat: add\n\nUnit-ID: r1\nPhase: rising")

            # 1 ebbing net-negative commit via historical --no-ff merge
            git(repo, "checkout", "-b", "tide/ebbing/trim-feat", "main")
            (repo / "feat.py").write_text("a = 1\n", encoding="utf-8")
            git(repo, "add", "feat.py")
            git(repo, "commit", "-m", "refactor: trim\n\nUnit-ID: trim-feat\nPhase: ebbing")
            git(repo, "checkout", "main")
            git(repo, "merge", "--no-ff", "tide/ebbing/trim-feat", "-m", "Merge branch 'refs/heads/tide/ebbing/trim-feat' into main")

            # 1 hotfix commit
            (repo / "feat.py").write_text("a = 2\n", encoding="utf-8")
            git(repo, "add", "feat.py")
            git(repo, "commit", "-m", "fix: hotfix\n\nUnit-ID: h1\nPhase: hotfix")

            # 1 untagged commit that mentions "Phase: ebbing" in prose (NOT trailer block)
            (repo / "notes.txt").write_text("doc\n", encoding="utf-8")
            git(repo, "add", "notes.txt")
            git(
                repo,
                "commit",
                "-m",
                "docs: mention phase\n\nPhase: ebbing is discussed here.\n\nNo trailers below.",
            )

            g = run_tide(repo, "gate", "--tier", "release", "--cmd", "true")
            self.assertEqual(g.returncode, 0)

            s = run_tide(repo, "stats", "--json")
            self.assertEqual(s.returncode, 0, s.stdout + s.stderr)
            sdata = json.loads(s.stdout)
            self.assertEqual(sdata["phases"]["rising"]["units"], 1)
            self.assertEqual(sdata["phases"]["rising"]["net"], 3)
            self.assertEqual(sdata["phases"]["ebbing"]["units"], 1)
            self.assertEqual(sdata["phases"]["ebbing"]["net"], -2)
            self.assertEqual(sdata["ebbing_net_negative_rate"], 1.0)
            self.assertEqual(sdata["phases"]["hotfix"]["units"], 1)
            self.assertEqual(sdata["phases"]["untagged"]["units"], 2)  # init + prose-mention commit
            self.assertEqual(sdata["total_non_merge_commits"], 5)
            self.assertAlmostEqual(sdata["hotfix_rate"], round(1 / 3, 4))
            self.assertEqual(sdata["attested_trees_reachable"], 1)


if __name__ == "__main__":
    unittest.main()

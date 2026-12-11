"""Black-box CLI behavioral tests for scripts/validate.py."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = REPO_ROOT / "scripts" / "validate.py"


def make_fake_agy(bin_dir: Path, body: str) -> Path:
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = bin_dir / "agy"
    script.write_text(f"#!{sys.executable}\n" + body, encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return script


def write_fixture_repo(root: Path, plugin_name: str = "demo") -> Path:
    plugin_dir = root / "plugins" / plugin_name
    (plugin_dir / "skills" / "hello").mkdir(parents=True, exist_ok=True)
    (plugin_dir / "references").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)

    (plugin_dir / "plugin.json").write_text(
        json.dumps(
            {
                "name": plugin_name,
                "version": "1.0.0",
                "description": "Demo plugin.",
            }
        ),
        encoding="utf-8",
    )
    (plugin_dir / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (plugin_dir / "skills" / "hello" / "SKILL.md").write_text(
        "---\nname: hello\ndescription: Demo skill.\n---\nSee [guide](../../references/guide.md).\n",
        encoding="utf-8",
    )
    (root / "docs" / "PHILOSOPHY.md").write_text("# Philosophy\n", encoding="utf-8")
    (root / "README.md").write_text(
        f"# Demo\nSee [PHILOSOPHY](docs/PHILOSOPHY.md) and [plugin](plugins/{plugin_name}/skills/hello/SKILL.md).\n",
        encoding="utf-8",
    )
    return plugin_dir


def run_validator(
    repo_root: Path,
    *extra_args: str,
    path_env: str | None = None,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    if path_env is not None:
        env["PATH"] = path_env
    return subprocess.run(
        [sys.executable, str(VALIDATOR), "--repo-root", str(repo_root), *extra_args],
        capture_output=True,
        text=True,
        env=env,
    )


class TestValidateRepo(unittest.TestCase):
    def test_valid_repo_passes_offline_without_agy_on_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_fixture_repo(root)
            res = run_validator(root, path_env="")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("offline structural", res.stdout)

    def test_missing_plugins_dir_and_bad_plugin_json_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("missing required 'plugins/' directory", res.stderr)

            plugin_dir = write_fixture_repo(root)
            (plugin_dir / "plugin.json").write_text('{"name": "wrong"}', encoding="utf-8")
            res2 = run_validator(root, path_env="")
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("must match directory", res2.stderr)

    def test_symlink_escape_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            outside = base / "outside"
            outside.mkdir()
            (outside / "plugin.json").write_text('{"name": "escaped"}', encoding="utf-8")
            root = base / "repo"
            write_fixture_repo(root)
            os.symlink(outside, root / "plugins" / "escaped")

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("symlink escapes plugins/", res.stderr)

            # Skill-directory symlink escape inside plugin fails closed (B1)
            (root / "plugins" / "escaped").unlink()
            outside_skill = base / "outside-skill"
            outside_skill.mkdir()
            (outside_skill / "SKILL.md").write_text("---\nname: evil\ndescription: x\n---\n", encoding="utf-8")
            os.symlink(outside_skill, root / "plugins" / "demo" / "skills" / "evil")
            res_skill = run_validator(root, path_env="")
            self.assertNotEqual(res_skill.returncode, 0)
            self.assertIn("symlink escapes plugin boundary", res_skill.stderr)
            (root / "plugins" / "demo" / "skills" / "evil").unlink()

            # File-level symlink escape inside plugin fails closed (N4)
            outside_md = base / "outside.md"
            outside_md.write_text("# outside\n", encoding="utf-8")
            os.symlink(outside_md, root / "plugins" / "demo" / "references" / "leak.md")
            res_file = run_validator(root, path_env="")
            self.assertNotEqual(res_file.returncode, 0)
            self.assertIn("symlink escapes plugin boundary", res_file.stderr)

    def test_markdown_links_boundary_percent_unquoting_and_docs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            plugin_dir = write_fixture_repo(root)

            # Percent-encoded filename resolves cleanly
            (root / "docs" / "my guide.md").write_text("# My Guide\n", encoding="utf-8")
            (root / "docs" / "PHILOSOPHY.md").write_text(
                "See [spaced](my%20guide.md).\n", encoding="utf-8"
            )
            ok_res = run_validator(root, path_env="")
            self.assertEqual(ok_res.returncode, 0, ok_res.stdout + ok_res.stderr)

            # Link escaping plugin self-containment boundary fails
            (plugin_dir / "references" / "guide.md").write_text(
                "See [outside](../../../docs/PHILOSOPHY.md).\n", encoding="utf-8"
            )
            esc_res = run_validator(root, path_env="")
            self.assertNotEqual(esc_res.returncode, 0)
            self.assertIn("escapes boundary", esc_res.stderr)

            # Broken relative link in docs/ fails
            (plugin_dir / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (root / "docs" / "PHILOSOPHY.md").write_text("See [missing](nope.md).\n", encoding="utf-8")
            brk_res = run_validator(root, path_env="")
            self.assertNotEqual(brk_res.returncode, 0)
            self.assertIn("broken relative link", brk_res.stderr)

    def test_host_path_leaks_detected_and_dot_local_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            plugin_dir = write_fixture_repo(root)

            # .local/ is ignored
            (root / ".local").mkdir()
            secret_path = "/".join(["", "home", "alice", "secret"])
            (root / ".local" / "notes.md").write_text(secret_path + "\n", encoding="utf-8")
            self.assertEqual(run_validator(root, path_env="").returncode, 0)

            # ~/.gemini/ allowed in root README, rejected inside plugins/
            gemini_path = "~/" + ".gemini/config/plugins"
            (root / "README.md").write_text(f"# Demo\nPath: `{gemini_path}`\n", encoding="utf-8")
            self.assertEqual(run_validator(root, path_env="").returncode, 0)

            (plugin_dir / "references" / "guide.md").write_text(
                f"Leak: [{gemini_path}]\n", encoding="utf-8"
            )
            res_gem = run_validator(root, path_env="")
            self.assertNotEqual(res_gem.returncode, 0)
            self.assertIn("host runtime config path leak inside plugin", res_gem.stderr)

            # Absolute Unix, uppercase Unix, and Windows (without trailing backslash) paths all rejected
            win_path = "C:" + "\\" + "Users" + "\\" + "bob"
            upper_path = "/".join(["", "HOME", "bob", "secret"])
            for sample in (secret_path, win_path, upper_path):
                (plugin_dir / "references" / "guide.md").write_text(sample + "\n", encoding="utf-8")
                res_abs = run_validator(root, path_env="")
                self.assertNotEqual(res_abs.returncode, 0, f"missed host path: {sample}")
                self.assertIn("absolute host path leak detected", res_abs.stderr)

    def test_require_agy_fail_closed_modes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = base / "repo"
            write_fixture_repo(root)

            # 1. Missing agy on PATH fails closed
            r_miss = run_validator(root, "--require-agy", path_env="")
            self.assertNotEqual(r_miss.returncode, 0)
            self.assertIn("'agy' CLI was not found", r_miss.stderr)

            # 2. Fake agy returning warning fails closed
            warn_bin = base / "bin-warn"
            make_fake_agy(
                warn_bin,
                "import json, sys\nprint(json.dumps({'findings': [{'severity': 'warning', 'message': 'bad'}]}))\nsys.exit(1)\n",
            )
            r_warn = run_validator(root, "--require-agy", path_env=str(warn_bin))
            self.assertNotEqual(r_warn.returncode, 0)
            self.assertIn("agy strict findings", r_warn.stderr)

            # 3. Fake agy returning nonzero with empty findings fails closed
            nz_bin = base / "bin-nz"
            make_fake_agy(
                nz_bin,
                "import json, sys\nprint(json.dumps({'findings': []}))\nsys.exit(2)\n",
            )
            r_nz = run_validator(root, "--require-agy", path_env=str(nz_bin))
            self.assertNotEqual(r_nz.returncode, 0)
            self.assertIn("exited 2", r_nz.stderr)

            # 4. Fake agy returning invalid JSON fails closed
            bad_json_bin = base / "bin-badjson"
            make_fake_agy(bad_json_bin, "print('not-json')\n")
            r_bad = run_validator(root, "--require-agy", path_env=str(bad_json_bin))
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertIn("invalid JSON", r_bad.stderr)

            # 5. Fake agy returning only notes passes
            ok_bin = base / "bin-ok"
            make_fake_agy(
                ok_bin,
                "import json\nprint(json.dumps({'findings': [{'severity': 'note', 'message': 'info'}]}))\n",
            )
            r_ok = run_validator(root, "--require-agy", path_env=str(ok_bin))
            self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)
            self.assertIn("offline + agy", r_ok.stdout)


if __name__ == "__main__":
    unittest.main()

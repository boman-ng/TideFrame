"""Hermetic contract tests for scripts/validate.py (external-port fakes only)."""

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
VALIDATE_SCRIPT = REPO_ROOT / "scripts" / "validate.py"


def make_fake_agy(bin_dir: Path, mode: str) -> None:
    """Create a hermetic executable fake 'agy' binary in bin_dir."""
    agy_path = bin_dir / "agy"
    script = f"""#!{sys.executable}
import json
import sys
from pathlib import Path

args = sys.argv[1:]
mode = {mode!r}

if args == ["--version"]:
    if mode == "version_fail":
        sys.stderr.write("version check failed\\n")
        raise SystemExit(2)
    print("1.5.23-fake")
    raise SystemExit(0)

if len(args) >= 3 and args[0] == "plugin" and args[1] == "validate":
    pdir = Path(args[2])
    payload = {{
        "dir": str(pdir),
        "manifest": "plugin.json",
        "name": pdir.name,
        "agentPluginsSpec": False,
        "components": {{"agents": 0, "hooks": 0, "mcpServers": 0, "rules": 1, "sidecars": 0, "skills": 1}},
        "findings": [],
    }}
    if mode == "pass":
        payload["findings"] = [{{"severity": "note", "file": "plugin.json", "message": "ok note"}}]
        print(json.dumps(payload))
        raise SystemExit(0)
    if mode == "warning":
        payload["findings"] = [{{"severity": "warning", "file": "plugin.json", "message": "unused field"}}]
        print(json.dumps(payload))
        raise SystemExit(1)
    if mode == "error":
        payload["findings"] = [{{"severity": "error", "file": "plugin.json", "message": "broken manifest"}}]
        print(json.dumps(payload))
        raise SystemExit(1)
    if mode == "bad_schema":
        print(json.dumps({{"ok": True}}))
        raise SystemExit(0)

sys.stderr.write(f"unexpected args: {{args}}\\n")
raise SystemExit(2)
"""
    agy_path.write_text(script, encoding="utf-8")
    agy_path.chmod(agy_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def write_fixture_repo(root: Path, with_plugin: bool = True) -> None:
    (root / "plugins").mkdir(parents=True, exist_ok=True)
    (root / "plugins" / ".gitkeep").write_text("", encoding="utf-8")
    (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text(
        "# Fixture\n\nConfigure `~/.gemini/config/plugins.json`.\n",
        encoding="utf-8",
    )

    plugins_entries = []
    if with_plugin:
        pdir = root / "plugins" / "sample-plugin"
        (pdir / "skills" / "sample-skill" / "references").mkdir(parents=True, exist_ok=True)
        (pdir / "plugin.json").write_text(
            json.dumps(
                {
                    "name": "sample-plugin",
                    "version": "0.1.0",
                    "description": "Sample plugin for validation tests.",
                    "repository": "https://github.com/example/sample",
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        (pdir / "README.md").write_text(
            "# Sample\n\n"
            "See [Guide](./skills/sample-skill/SKILL.md#overview).\n"
            "Inline placeholder `./references/nonexistent-<host>.md` is ignored.\n\n"
            "```markdown\n[ignored](./does-not-exist.md)\n```\n",
            encoding="utf-8",
        )
        (pdir / "skills" / "sample-skill" / "SKILL.md").write_text(
            "---\n"
            "name: sample-skill\n"
            "description: >-\n"
            "  Multiline folded description\n"
            "  spanning two lines.\n"
            "---\n\n"
            "# Sample Skill\n\n"
            "See [Ref](./references/ref.md).\n",
            encoding="utf-8",
        )
        (pdir / "skills" / "sample-skill" / "references" / "ref.md").write_text(
            "# Reference\n", encoding="utf-8"
        )
        plugins_entries.append(
            {
                "name": "sample-plugin",
                "version": "0.1.0",
                "description": "Sample plugin for validation tests.",
                "source": "./plugins/sample-plugin",
                "strict": False,
                "skills": ["./skills/sample-skill"],
            }
        )

    (root / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(
            {
                "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
                "name": "fixture-market",
                "description": "Fixture marketplace.",
                "owner": {"name": "Test Owner"},
                "plugins": plugins_entries,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def run_validator(
    repo_root: Path,
    require_agy: bool = False,
    path_env: str | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, str(VALIDATE_SCRIPT), "--repo-root", str(repo_root)]
    if require_agy:
        cmd.append("--require-agy")
    env = os.environ.copy()
    if path_env is not None:
        env["PATH"] = path_env
    return subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)


class TestValidateRepo(unittest.TestCase):
    def test_valid_repo_with_fake_agy_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            bin_dir = Path(td) / "bin"
            bin_dir.mkdir()
            write_fixture_repo(root, with_plugin=True)
            make_fake_agy(bin_dir, "pass")

            res = run_validator(root, require_agy=True, path_env=str(bin_dir))
            self.assertEqual(res.returncode, 0, res.stderr)

    def test_valid_empty_catalog_with_gitkeep_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            bin_dir = Path(td) / "bin"
            bin_dir.mkdir()
            write_fixture_repo(root, with_plugin=False)
            make_fake_agy(bin_dir, "pass")

            res = run_validator(root, require_agy=True, path_env=str(bin_dir))
            self.assertEqual(res.returncode, 0, res.stderr)

    def test_missing_plugins_dir_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=False)
            (root / "plugins" / ".gitkeep").unlink()
            (root / "plugins").rmdir()

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("missing required 'plugins/' directory", res.stderr)

    def test_unregistered_plugin_dir_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            (root / "plugins" / "orphan-plugin").mkdir()

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("unregistered plugin directories", res.stderr)

    def test_dangling_marketplace_entry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=False)
            mp_path = root / ".claude-plugin" / "marketplace.json"
            mp = json.loads(mp_path.read_text(encoding="utf-8"))
            mp["plugins"].append(
                {
                    "name": "ghost-plugin",
                    "version": "0.1.0",
                    "description": "Missing on disk",
                    "source": "./plugins/ghost-plugin",
                }
            )
            mp_path.write_text(json.dumps(mp), encoding="utf-8")

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("does not exist", res.stderr)

    def test_version_and_description_mismatch_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            pjson_path = root / "plugins" / "sample-plugin" / "plugin.json"
            pjson = json.loads(pjson_path.read_text(encoding="utf-8"))
            pjson["version"] = "0.2.0"
            pjson["description"] = "Drifted description"
            pjson_path.write_text(json.dumps(pjson), encoding="utf-8")

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("marketplace version", res.stderr)
            self.assertIn("marketplace description", res.stderr)

    def test_path_traversal_and_symlink_escape_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            outside = Path(td) / "outside-plugin"
            outside.mkdir()
            write_fixture_repo(root, with_plugin=False)
            (root / "plugins" / "escaped").symlink_to(outside)

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("escapes plugins/", res.stderr)

    def test_malformed_frontmatter_and_oversized_description_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            skill_md = root / "plugins" / "sample-plugin" / "skills" / "sample-skill" / "SKILL.md"
            skill_md.write_text(
                f"---\nname: sample-skill\ndescription: {'x' * 1025}\n---\n# Oversized\n",
                encoding="utf-8",
            )

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("exceeds 1024 chars", res.stderr)

            skill_md.write_text("---\nname: sample-skill\n# unclosed\n", encoding="utf-8")
            res2 = run_validator(root, path_env="")
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("missing closing YAML frontmatter", res2.stderr)

    def test_broken_relative_markdown_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            readme = root / "plugins" / "sample-plugin" / "README.md"
            readme.write_text("# Broken\n\nSee [Missing](./does-not-exist.md).\n", encoding="utf-8")

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("broken relative link", res.stderr)

    def test_host_path_leak_rules_and_root_readme_allowance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            # Dynamic construction avoids self-triggering repo-wide host-path scan.
            leaked_unix = "/".join(["", "home", "alice", "secret"])
            (root / "README.md").write_text(f"# Leak\n\n{leaked_unix}\n", encoding="utf-8")

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("absolute host path leak", res.stderr)

            # Reset root README to allowed generic ~/ guidance; inject ~/.gemini/ inside plugin.
            (root / "README.md").write_text(
                "# Clean\n\nUse `~/.gemini/config/plugins.json`.\n", encoding="utf-8"
            )
            plugin_readme = root / "plugins" / "sample-plugin" / "README.md"
            plugin_readme.write_text(
                "# Plugin\n\nBad path: ~/.gemini/config/plugins/sample-plugin\n",
                encoding="utf-8",
            )
            res2 = run_validator(root, path_env="")
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("host runtime config path leak inside plugin", res2.stderr)

    def test_require_agy_fail_closed_modes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)

            # Missing agy binary: skipped without --require-agy, fails with --require-agy.
            res_skip = run_validator(root, require_agy=False, path_env="")
            self.assertEqual(res_skip.returncode, 0, res_skip.stderr)
            self.assertIn("[INFO] agy CLI not found", res_skip.stdout)

            res_missing = run_validator(root, require_agy=True, path_env="")
            self.assertNotEqual(res_missing.returncode, 0)
            self.assertIn("not found on PATH", res_missing.stderr)

            # Fake agy returning warning, error, or malformed JSON envelope must fail closed.
            for mode, expected in (
                ("warning", "agy strict findings"),
                ("error", "agy strict findings"),
                ("bad_schema", "missing required keys"),
            ):
                bin_dir = Path(td) / f"bin_{mode}"
                bin_dir.mkdir()
                make_fake_agy(bin_dir, mode)
                res = run_validator(root, require_agy=True, path_env=str(bin_dir))
                self.assertNotEqual(res.returncode, 0, f"mode {mode} should fail")
                self.assertIn(expected, res.stderr)


if __name__ == "__main__":
    unittest.main()

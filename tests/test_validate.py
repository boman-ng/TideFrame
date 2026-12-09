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
    print("1.5.25-fake")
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

    def test_plugin_json_allowlist_and_deprecated_keys(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            pjson_path = root / "plugins" / "sample-plugin" / "plugin.json"
            base = json.loads(pjson_path.read_text(encoding="utf-8"))

            valid_full = {
                **base,
                "$schema": "https://antigravity.google/schemas/v1/plugin.json",
                "displayName": "Sample Plugin",
                "display_name": "Sample Plugin",
                "disabled": False,
                "homepage": "https://example.com/docs",
                "repository": "https://github.com/example/sample",
                "author": {
                    "name": "Alice",
                    "email": "alice@example.com",
                    "url": "https://example.com",
                },
                "license": "MIT",
                "keywords": ["git", "validation"],
                "suggestedPrompts": ["Prompt 1", "Prompt 2", "Prompt 3"],
                "suggested_prompts": ["Prompt A"],
                "extensions": {"x-tideframe": {"channel": "stable"}},
            }
            pjson_path.write_text(json.dumps(valid_full), encoding="utf-8")
            res_ok = run_validator(root, path_env="")
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)

            unknown = {**base, "unexpectedKey": "bad"}
            pjson_path.write_text(json.dumps(unknown), encoding="utf-8")
            res_unknown = run_validator(root, path_env="")
            self.assertNotEqual(res_unknown.returncode, 0)
            self.assertIn("unknown top-level field 'unexpectedKey'", res_unknown.stderr)

            for dep_key in ("source", "sourcePath", "source_path"):
                dep_manifest = {**base, dep_key: "./plugins/sample-plugin"}
                pjson_path.write_text(json.dumps(dep_manifest), encoding="utf-8")
                res_dep = run_validator(root, path_env="")
                self.assertNotEqual(res_dep.returncode, 0, dep_key)
                self.assertIn("deprecated import-only field", res_dep.stderr)

    def test_plugin_json_type_contracts_and_boolean_traps(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            pjson_path = root / "plugins" / "sample-plugin" / "plugin.json"
            mp_path = root / ".claude-plugin" / "marketplace.json"
            base = json.loads(pjson_path.read_text(encoding="utf-8"))

            invalid_cases: list[tuple[dict[str, object], str]] = [
                (
                    {"repository": {"type": "git", "url": "https://github.com/example/sample"}},
                    "'repository' must be a non-empty string starting with 'https://'",
                ),
                (
                    {"homepage": "http://example.com"},
                    "'homepage' must be a non-empty string starting with 'https://'",
                ),
                (
                    {"$schema": "http://antigravity.google/schemas/v1/plugin.json"},
                    "'$schema' must be a non-empty string starting with 'https://'",
                ),
                (
                    {"suggestedPrompts": ["p1", "p2", "p3", "p4"]},
                    "'suggestedPrompts' exceeds maxItems (3)",
                ),
                (
                    {"suggestedPrompts": ["valid", "   "]},
                    "'suggestedPrompts[1]' must be a non-empty string",
                ),
                (
                    {"author": {"name": "Alice", "role": "maintainer"}},
                    "unknown 'author' field 'role'",
                ),
                (
                    {"author": {"name": "Alice", "url": "http://example.com"}},
                    "'author.url' must be a non-empty string starting with 'https://'",
                ),
                (
                    {"disabled": 1},
                    "'disabled' must be a boolean",
                ),
                (
                    {"disabled": "false"},
                    "'disabled' must be a boolean",
                ),
                (
                    {"extensions": {"x-flag": True}},
                    "'extensions.x-flag' must be a JSON object",
                ),
            ]
            for patch, expected_err in invalid_cases:
                pjson_path.write_text(json.dumps({**base, **patch}), encoding="utf-8")
                res = run_validator(root, path_env="")
                self.assertNotEqual(res.returncode, 0, f"expected failure for {patch}")
                self.assertIn(expected_err, res.stderr)

            pjson_path.write_text(json.dumps(base), encoding="utf-8")
            mp = json.loads(mp_path.read_text(encoding="utf-8"))
            for bad_strict in (0, 1, "false"):
                mp_bad = json.loads(json.dumps(mp))
                mp_bad["plugins"][0]["strict"] = bad_strict
                mp_path.write_text(json.dumps(mp_bad), encoding="utf-8")
                res_mp = run_validator(root, path_env="")
                self.assertNotEqual(res_mp.returncode, 0)
                self.assertIn("'strict' must be a boolean", res_mp.stderr)

    def test_plugin_json_logo_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            outside_svg = Path(td) / "outside.svg"
            outside_svg.write_text("<svg/>", encoding="utf-8")
            write_fixture_repo(root, with_plugin=True)

            pdir = root / "plugins" / "sample-plugin"
            pjson_path = pdir / "plugin.json"
            base = json.loads(pjson_path.read_text(encoding="utf-8"))
            (pdir / "assets").mkdir(parents=True, exist_ok=True)
            (pdir / "assets" / "logo.svg").write_text("<svg/>", encoding="utf-8")
            (pdir / "assets" / "escaped.svg").symlink_to(outside_svg)

            for good_logo in (
                "assets/logo.svg",
                "https://www.gstatic.com/logo.svg",
                "https://lh3.googleusercontent.com/a/default-icon",
                "https://fonts.google.com/icons/hub.svg",
            ):
                pjson_path.write_text(
                    json.dumps({**base, "logo": good_logo}), encoding="utf-8"
                )
                res_ok = run_validator(root, path_env="")
                self.assertEqual(res_ok.returncode, 0, f"{good_logo}: {res_ok.stderr}")

            for bad_logo, expected_err in (
                ("https://evil-google.com/logo.svg", "gstatic.com"),
                ("https://.google.com/logo.svg", "gstatic.com"),
                ("https://user@www.gstatic.com/logo.svg", "gstatic.com"),
                ("https://www.gstatic.com/", "non-empty path"),
                ("http://www.gstatic.com/logo.svg", "https://"),
                ("assets/missing.svg", "does not exist"),
                ("assets\\logo.svg", "backslashes"),
                ("/assets/logo.svg", "relative path"),
                ("assets/escaped.svg", "escapes plugin directory"),
            ):
                pjson_path.write_text(
                    json.dumps({**base, "logo": bad_logo}), encoding="utf-8"
                )
                res_bad = run_validator(root, path_env="")
                self.assertNotEqual(res_bad.returncode, 0, bad_logo)
                self.assertIn(expected_err, res_bad.stderr)

    def test_skill_frontmatter_agentskills_and_extra_skills_parity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            pdir = root / "plugins" / "sample-plugin"
            pjson_path = pdir / "plugin.json"
            mp_path = root / ".claude-plugin" / "marketplace.json"

            extra_dir = pdir / "extra-skills" / "extra-skill"
            extra_dir.mkdir(parents=True, exist_ok=True)
            extra_md = extra_dir / "SKILL.md"
            valid_extra_text = (
                "---\n"
                "name: extra-skill\n"
                "description: Extra skill registered in plugin.json skills.\n"
                "compatibility: Requires git 2.38+ and Python 3.12+\n"
                "disable-model-invocation: true\n"
                "metadata:\n"
                "  icon: hub\n"
                "  logo: assets/logo.svg\n"
                "---\n\n"
                "# Extra Skill\n"
            )
            extra_md.write_text(valid_extra_text, encoding="utf-8")

            pjson = json.loads(pjson_path.read_text(encoding="utf-8"))
            pjson["skills"] = ["./extra-skills/extra-skill"]
            pjson_path.write_text(json.dumps(pjson), encoding="utf-8")

            mp = json.loads(mp_path.read_text(encoding="utf-8"))
            mp["plugins"][0]["skills"] = [
                "./skills/sample-skill",
                "./extra-skills/extra-skill",
            ]
            mp_path.write_text(json.dumps(mp), encoding="utf-8")

            res_ok = run_validator(root, path_env="")
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)

            # Single string form for plugin.json["skills"] is also valid.
            pjson["skills"] = "./extra-skills/extra-skill"
            pjson_path.write_text(json.dumps(pjson), encoding="utf-8")
            res_str = run_validator(root, path_env="")
            self.assertEqual(res_str.returncode, 0, res_str.stderr)

            # Oversized compatibility (> 500) must fail.
            extra_md.write_text(
                f"---\nname: extra-skill\ndescription: ok\ncompatibility: {'c' * 501}\n---\n",
                encoding="utf-8",
            )
            res_compat = run_validator(root, path_env="")
            self.assertNotEqual(res_compat.returncode, 0)
            self.assertIn("exceeds 500 chars", res_compat.stderr)

            # Invalid disable-model-invocation must fail.
            extra_md.write_text(
                "---\nname: extra-skill\ndescription: ok\ndisable-model-invocation: yes\n---\n",
                encoding="utf-8",
            )
            res_dmi = run_validator(root, path_env="")
            self.assertNotEqual(res_dmi.returncode, 0)
            self.assertIn("'disable-model-invocation' must be 'true' or 'false'", res_dmi.stderr)

            # Duplicate subkey and nested deeper map in metadata must fail.
            extra_md.write_text(
                "---\nname: extra-skill\ndescription: ok\nmetadata:\n  icon: a\n  icon: b\n---\n",
                encoding="utf-8",
            )
            res_dup = run_validator(root, path_env="")
            self.assertNotEqual(res_dup.returncode, 0)
            self.assertIn("duplicate map key 'icon'", res_dup.stderr)

            extra_md.write_text(
                "---\nname: extra-skill\ndescription: ok\nmetadata:\n  nested:\n    deep: val\n---\n",
                encoding="utf-8",
            )
            res_nested = run_validator(root, path_env="")
            self.assertNotEqual(res_nested.returncode, 0)
            self.assertIn("nested deeper map", res_nested.stderr)

            extra_md.write_text(
                "---\nname: extra-skill\ndescription: ok\nmetadata:\n    icon: a\n  logo: b\n---\n",
                encoding="utf-8",
            )
            res_indent = run_validator(root, path_env="")
            self.assertNotEqual(res_indent.returncode, 0)
            self.assertIn("inconsistent or nested map indentation", res_indent.stderr)

            # Backslash or symlink escape in plugin.json["skills"] must fail.
            extra_md.write_text(valid_extra_text, encoding="utf-8")
            pjson["skills"] = ["extra-skills\\extra-skill"]
            pjson_path.write_text(json.dumps(pjson), encoding="utf-8")
            res_bs = run_validator(root, path_env="")
            self.assertNotEqual(res_bs.returncode, 0)
            self.assertIn("backslashes", res_bs.stderr)

            outside_skill = Path(td) / "outside-skill"
            outside_skill.mkdir()
            (outside_skill / "SKILL.md").write_text(
                "---\nname: escaped-skill\ndescription: bad\n---\n", encoding="utf-8"
            )
            (pdir / "extra-skills" / "escaped-skill").symlink_to(outside_skill)
            pjson["skills"] = ["./extra-skills/escaped-skill"]
            pjson_path.write_text(json.dumps(pjson), encoding="utf-8")
            res_esc = run_validator(root, path_env="")
            self.assertNotEqual(res_esc.returncode, 0)
            self.assertIn("escapes plugin directory", res_esc.stderr)

    def test_dot_local_directory_ignored_by_host_path_scan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            leaked_unix = "/".join(["", "home", "alice", "secret"])
            local_dir = root / ".local"
            local_dir.mkdir(parents=True, exist_ok=True)
            (local_dir / "scratch.md").write_text(
                f"# Local Draft\n\n{leaked_unix}\n", encoding="utf-8"
            )

            res = run_validator(root, path_env="")
            self.assertEqual(res.returncode, 0, res.stderr)

    def test_docs_markdown_links_valid_and_broken(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            docs_dir = root / "docs"
            profiles_dir = docs_dir / "profiles"
            profiles_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "PHILOSOPHY.md").write_text(
                "# Philosophy\n\nSee [Priors](./profiles/priors.md) and [README](../README.md).\n",
                encoding="utf-8",
            )
            (profiles_dir / "priors.md").write_text(
                "# Priors\n\nSee [Philosophy](../PHILOSOPHY.md#glossary).\n",
                encoding="utf-8",
            )

            res_ok = run_validator(root, path_env="")
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)

            (profiles_dir / "priors.md").write_text(
                "# Priors\n\nSee [Missing](../DOES_NOT_EXIST.md).\n",
                encoding="utf-8",
            )
            res_bad = run_validator(root, path_env="")
            self.assertNotEqual(res_bad.returncode, 0)
            self.assertIn("broken relative link", res_bad.stderr)
            self.assertIn("docs/profiles/priors.md", res_bad.stderr)

    def test_plugin_markdown_link_escaping_plugin_boundary_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            docs_dir = root / "docs"
            docs_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "PHILOSOPHY.md").write_text("# Philosophy\n", encoding="utf-8")

            # Target exists in the repository, but lies outside plugins/sample-plugin/.
            rules_dir = root / "plugins" / "sample-plugin" / "rules"
            rules_dir.mkdir(parents=True, exist_ok=True)
            (rules_dir / "AGENTS.md").write_text(
                "# Rules\n\nSee [Philosophy](../../../docs/PHILOSOPHY.md).\n",
                encoding="utf-8",
            )

            res = run_validator(root, path_env="")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("escapes boundary 'plugins/sample-plugin'", res.stderr)

    def test_percent_encoded_markdown_link_unquotes_and_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            write_fixture_repo(root, with_plugin=True)
            docs_dir = root / "docs"
            docs_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "my doc.md").write_text("# My Doc\n", encoding="utf-8")
            (docs_dir / "index.md").write_text(
                "# Index\n\nSee [My Doc](./my%20doc.md#overview).\n",
                encoding="utf-8",
            )

            res_ok = run_validator(root, path_env="")
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)

            (docs_dir / "index.md").write_text(
                "# Index\n\nSee [Missing](./missing%20doc.md).\n",
                encoding="utf-8",
            )
            res_bad = run_validator(root, path_env="")
            self.assertNotEqual(res_bad.returncode, 0)
            self.assertIn("broken relative link", res_bad.stderr)


if __name__ == "__main__":
    unittest.main()

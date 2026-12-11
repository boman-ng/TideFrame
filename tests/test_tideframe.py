"""Manifest SSOT contract tests for the tideframe plugin."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ROOT = REPO_ROOT / "plugins" / "tideframe"
PHILOSOPHY_PATH = REPO_ROOT / "docs" / "PHILOSOPHY.md"
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


class TestTideFrameManifestContract(unittest.TestCase):
    def test_manifest_ssot_and_zero_plugin_version_literals(self) -> None:
        pjson = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson.get("name"), "tideframe")
        version_str = pjson.get("version")
        self.assertIsInstance(version_str, str)
        self.assertRegex(version_str, SEMVER_RE)

        # Suggested prompts must reference every discovered skill command
        skill_dirs = sorted(
            p.parent.name for p in (PLUGIN_ROOT / "skills").glob("*/SKILL.md")
        )
        self.assertTrue(skill_dirs, "Expected at least one skill under plugins/tideframe/skills/")
        prompts = pjson.get("suggestedPrompts")
        self.assertIsInstance(prompts, list)
        self.assertTrue(all(isinstance(p, str) and bool(p.strip()) for p in prompts))
        prompts_joined = "\n".join(prompts)
        for skill_name in skill_dirs:
            self.assertIn(f"/tideframe:{skill_name}", prompts_joined)

        # Current plugin version must live strictly in plugin.json, not hardcoded in docs/skills
        dynamic_version_re = re.compile(rf"\b{re.escape(version_str)}\b")
        scan_paths = sorted(PLUGIN_ROOT.rglob("*.md"))
        if PHILOSOPHY_PATH.is_file():
            scan_paths.append(PHILOSOPHY_PATH)
        for path in scan_paths:
            rel = path.relative_to(REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            match = dynamic_version_re.search(text)
            if match is not None:
                self.fail(
                    f"Manifest SSOT version literal leak in {rel}: {match.group(0)!r}"
                )


if __name__ == "__main__":
    unittest.main()

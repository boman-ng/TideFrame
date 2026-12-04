"""Plugin-specific architectural and SSOT contract tests for addressing-swarm."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ROOT = REPO_ROOT / "plugins" / "addressing-swarm"
MARKETPLACE_PATH = REPO_ROOT / ".claude-plugin" / "marketplace.json"

EXPECTED_FILES = {
    "plugin.json",
    "README.md",
    "rules/AGENTS.md",
    "skills/addressing-swarm/SKILL.md",
    "skills/addressing-swarm/references/axiomatic-auditor-rubric.md",
    "skills/addressing-swarm/references/swarm-core-protocol.md",
    "skills/addressing-swarm/references/platform-agy.md",
}

PORTABLE_CORE_FILES = [
    "rules/AGENTS.md",
    "skills/addressing-swarm/SKILL.md",
    "skills/addressing-swarm/references/axiomatic-auditor-rubric.md",
    "skills/addressing-swarm/references/swarm-core-protocol.md",
]

INNER_MARKDOWN_FILES = [
    "README.md",
    "rules/AGENTS.md",
    "skills/addressing-swarm/SKILL.md",
    "skills/addressing-swarm/references/axiomatic-auditor-rubric.md",
    "skills/addressing-swarm/references/swarm-core-protocol.md",
    "skills/addressing-swarm/references/platform-agy.md",
]

FORBIDDEN_VERSION_PATTERNS = [
    re.compile(r"\bv\d+\.\d+(?:\.\d+)?\b"),
    re.compile(r"\b0\.1\.0\b"),
    re.compile(r"\b3\.2\.0\b"),
    re.compile(r"\b2\.0\.0\b"),
    re.compile(r"Migration from", re.IGNORECASE),
]

AGY_LEAK_PATTERNS = [
    re.compile(r"\bagy\b", re.IGNORECASE),
    re.compile(r"\bnative_swarm\b"),
    re.compile(r"\bswarm_pane\b"),
    re.compile(r"\bswarm_monitor\b"),
    re.compile(r"\bopen_board\b"),
    re.compile(r"\bHydrogen\b"),
    re.compile(r"\bNeon\b"),
    re.compile(r"\bOpus\b"),
    re.compile(r"\bCarbon\b"),
    re.compile(r"\bOrchestrator\b"),
    re.compile(r'workspace:\s*"share"'),
]

COMPOSITION_ROOT_LINK = "./references/platform-agy.md"


class TestAddressingSwarmContracts(unittest.TestCase):
    def test_exact_seven_file_plugin_whitelist(self) -> None:
        actual = {
            str(p.relative_to(PLUGIN_ROOT).as_posix())
            for p in PLUGIN_ROOT.rglob("*")
            if p.is_file()
        }
        self.assertEqual(actual, EXPECTED_FILES)

    def test_manifest_ssot_version_baseline(self) -> None:
        pjson = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson.get("version"), "0.1.0")

        mp = json.loads(MARKETPLACE_PATH.read_text(encoding="utf-8"))
        entries = [p for p in mp.get("plugins", []) if p.get("name") == "addressing-swarm"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].get("version"), "0.1.0")
        self.assertEqual(entries[0].get("description"), pjson.get("description"))

        for rel in INNER_MARKDOWN_FILES:
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in FORBIDDEN_VERSION_PATTERNS:
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Manifest SSOT violation in {rel}: unexpected match {match.group(0)!r}"
                    )

    def test_portable_core_zero_agy_leakage(self) -> None:
        for rel in PORTABLE_CORE_FILES:
            lines = (PLUGIN_ROOT / rel).read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, start=1):
                if rel == "skills/addressing-swarm/SKILL.md" and COMPOSITION_ROOT_LINK in line:
                    continue
                for pattern in AGY_LEAK_PATTERNS:
                    match = pattern.search(line)
                    if match is not None:
                        self.fail(
                            f"AGY platform leakage in Portable Core {rel}:{lineno}: {match.group(0)!r}"
                        )

    def test_protocol_structural_integrity(self) -> None:
        skill_text = (PLUGIN_ROOT / "skills/addressing-swarm/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_text.count(COMPOSITION_ROOT_LINK), 1)

        core_text = (
            PLUGIN_ROOT / "skills/addressing-swarm/references/swarm-core-protocol.md"
        ).read_text(encoding="utf-8")
        for role in ("Coordinator", "Builder", "Integrator", "Navigator", "Release Verifier"):
            self.assertIn(f"**{role}**", core_text)
        for marker in ("[enqueue]", "[landed]", "[revise]", "[escalate]", "[done]"):
            self.assertIn(marker, core_text)


if __name__ == "__main__":
    unittest.main()

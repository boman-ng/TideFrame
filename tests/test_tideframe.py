"""Architectural, Manifest SSOT, and zero-host-leakage contract tests for tideframe."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ROOT = REPO_ROOT / "plugins" / "tideframe"
MARKETPLACE_PATH = REPO_ROOT / ".claude-plugin" / "marketplace.json"

EXPECTED_FILES = {
    "plugin.json",
    "README.md",
    "rules/AGENTS.md",
    "skills/tideframe/SKILL.md",
    "skills/tideframe/references/git-channels-and-gates.md",
    "skills/tideframe/references/ebbing-compaction.md",
    "skills/tideframe/references/platform-agy.md",
}

PORTABLE_CORE_FILES = [
    "rules/AGENTS.md",
    "skills/tideframe/SKILL.md",
    "skills/tideframe/references/git-channels-and-gates.md",
    "skills/tideframe/references/ebbing-compaction.md",
]

INNER_MARKDOWN_FILES = [
    "README.md",
    "rules/AGENTS.md",
    "skills/tideframe/SKILL.md",
    "skills/tideframe/references/git-channels-and-gates.md",
    "skills/tideframe/references/ebbing-compaction.md",
    "skills/tideframe/references/platform-agy.md",
]

FORBIDDEN_VERSION_PATTERNS = [
    re.compile(r"\bv\d+\.\d+(?:\.\d+)?\b"),
    re.compile(r"\b0\.1\.0\b"),
    re.compile(r"\b1\.5\.\d+\b"),
    re.compile(r"\b3\.2\.0\b"),
    re.compile(r"\b2\.0\.0\b"),
]

AGY_LEAK_PATTERNS = [
    re.compile(r"\bagy\b", re.IGNORECASE),
    re.compile(r"\bantigravity\b", re.IGNORECASE),
    re.compile(r"\bnative_swarm\b"),
    re.compile(r"\bnative_swarm_coordination\b"),
    re.compile(r"\bswarm_pane\b"),
    re.compile(r"\bswarm_monitor\b"),
    re.compile(r"\bswarm_narrator\b"),
    re.compile(r"\brun_workflow\b"),
    re.compile(r"\binvoke_subagent\b"),
    re.compile(r"\bask_question\b"),
    re.compile(r"\bupdate_steps\b"),
    re.compile(r"\bopen_board\b"),
    re.compile(r"\bsidecar\.json\b"),
    re.compile(r"\bagentapi\b"),
    re.compile(r"\bGEMINI\.md\b"),
    re.compile(r"customization://"),
    re.compile(r"sidecar://"),
    re.compile(r"\bHydrogen\b"),
    re.compile(r"\bNeon\b"),
    re.compile(r"\bCarbon\b"),
    re.compile(r"\bArgon\b"),
    re.compile(r"\bOpus\b"),
    re.compile(r"\bSonnet\b"),
    re.compile(r"\bOrchestrator\b"),
    re.compile(r'workspace:\s*"share"'),
    re.compile(r'workspace="share"'),
    re.compile(r'Workspace="share"'),
    re.compile(r"/grill-me\b"),
    re.compile(r"/artifact\b"),
    re.compile(r"/swarm\b"),
    re.compile(r"/plugin\b"),
    re.compile(r"/automation\b"),
    re.compile(r"/compact\b"),
    re.compile(r"`research`\s+subagent"),
]

FORBIDDEN_ARBITRARY_CUTOFF_PATTERNS = [
    re.compile(r"\bup to two\b", re.IGNORECASE),
    re.compile(r"\bbounded retry budget\b", re.IGNORECASE),
    re.compile(r"\brepair budget\b", re.IGNORECASE),
    re.compile(r"\bat most one\b", re.IGNORECASE),
    re.compile(r"\b3[–-]8\b"),
    re.compile(r"\b2[–-]5\b"),
    re.compile(r"\btwo simple shards\b", re.IGNORECASE),
    re.compile(r"\b[23]\+\s*task workers\b", re.IGNORECASE),
    re.compile(r"\b2-worker\b", re.IGNORECASE),
]

COMPOSITION_ROOT_LINK = "./references/platform-agy.md"
COMPOSITION_ROOT_MARKDOWN = "[host-adapter](./references/platform-agy.md)"


class TestTideFrameContracts(unittest.TestCase):
    def test_exact_seven_file_plugin_whitelist(self) -> None:
        self.assertTrue(PLUGIN_ROOT.is_dir())
        self.assertFalse((REPO_ROOT / "plugins" / "addressing-swarm").exists())
        self.assertFalse((REPO_ROOT / "tests" / "test_addressing_swarm.py").exists())
        self.assertTrue((REPO_ROOT / "plugins" / ".gitkeep").is_file())

        actual = {
            str(p.relative_to(PLUGIN_ROOT).as_posix())
            for p in PLUGIN_ROOT.rglob("*")
            if p.is_file()
        }
        self.assertEqual(actual, EXPECTED_FILES)

    def test_manifest_ssot_and_agy_schema(self) -> None:
        pjson = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(
            pjson.get("$schema"),
            "https://antigravity.google/schemas/v1/plugin.json",
        )
        self.assertEqual(pjson.get("name"), "tideframe")
        self.assertEqual(pjson.get("displayName"), "TideFrame")
        self.assertEqual(pjson.get("version"), "0.1.1")
        self.assertEqual(pjson.get("author"), "Boman Ng")
        self.assertEqual(pjson.get("repository"), "https://github.com/boman-ng/TideFrame")
        self.assertEqual(pjson.get("license"), "MIT")

        keywords = pjson.get("keywords")
        self.assertIsInstance(keywords, list)
        self.assertGreater(len(keywords), 0)
        self.assertTrue(all(isinstance(k, str) and bool(k.strip()) for k in keywords))

        prompts = pjson.get("suggestedPrompts")
        self.assertIsInstance(prompts, list)
        self.assertEqual(len(prompts), 3)
        self.assertTrue(all(isinstance(p, str) and bool(p.strip()) for p in prompts))

        mp = json.loads(MARKETPLACE_PATH.read_text(encoding="utf-8"))
        plugins = mp.get("plugins", [])
        self.assertEqual([p for p in plugins if p.get("name") == "addressing-swarm"], [])

        entries = [p for p in plugins if p.get("name") == "tideframe"]
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry.get("name"), pjson.get("name"))
        self.assertEqual(entry.get("version"), "0.1.1")
        self.assertEqual(entry.get("description"), pjson.get("description"))
        self.assertEqual(entry.get("source"), "./plugins/tideframe")
        self.assertIs(entry.get("strict"), False)
        self.assertEqual(entry.get("skills"), ["./skills/tideframe"])

        dynamic_version_re = re.compile(rf"\b{re.escape(str(pjson.get('version', '')))}\b")
        for rel in INNER_MARKDOWN_FILES:
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in (*FORBIDDEN_VERSION_PATTERNS, dynamic_version_re):
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Manifest SSOT version literal leak in {rel}: {match.group(0)!r}"
                    )

    def test_portable_core_zero_host_leakage(self) -> None:
        for rel in PORTABLE_CORE_FILES:
            lines = (PLUGIN_ROOT / rel).read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, start=1):
                scan_line = (
                    line.replace(COMPOSITION_ROOT_LINK, "")
                    if rel == "skills/tideframe/SKILL.md"
                    else line
                )
                for pattern in AGY_LEAK_PATTERNS:
                    match = pattern.search(scan_line)
                    if match is not None:
                        self.fail(
                            f"Host runtime leakage in Portable Core {rel}:{lineno}: {match.group(0)!r}"
                        )

    def test_protocol_structural_completeness(self) -> None:
        agents_text = (PLUGIN_ROOT / "rules/AGENTS.md").read_text(encoding="utf-8")
        for invariant in (
            "Teleological Separation",
            "Experiential Governance",
            "Git-Native State Isomorphism",
            "Compute-Proportional Elasticity",
            "local-only",
        ):
            self.assertIn(invariant, agents_text)

        skill_text = (PLUGIN_ROOT / "skills/tideframe/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_text.count(COMPOSITION_ROOT_LINK), 1)
        self.assertEqual(skill_text.count(COMPOSITION_ROOT_MARKDOWN), 1)

        for domain in (
            "Domain I: Intent & Routing",
            "Domain II: Elastic Synthesis & Hot-Context Repair",
            "Domain III: Fault-Isolating Preview & Batch Attestation",
            "Domain IV: Experiential Promotion & Ebbing Feedback",
        ):
            self.assertIn(domain, skill_text)

        for token in (
            "rising",
            "ebbing",
            "hotfix",
            "worktree prune",
            "<pre_run_sha>",
            "<interface_sha>",
            "refs/heads/quarantine/<id>",
            "Unit-ID:",
            "Phase:",
            "Local-Attestation:",
        ):
            self.assertIn(token, skill_text)

        git_gates_text = (
            PLUGIN_ROOT / "skills/tideframe/references/git-channels-and-gates.md"
        ).read_text(encoding="utf-8")
        for ref_token in (
            "refs/heads/main",
            "refs/heads/preview",
            "refs/heads/topic/",
            "refs/heads/parked/",
            "refs/heads/quarantine/",
            "refs/notes/tideframe-attestations",
        ):
            self.assertIn(ref_token, git_gates_text)

        for gate_token in (
            "./scripts/gate l0",
            "./scripts/gate l1 --base main",
            "./scripts/gate l2 --phase",
            "./scripts/gate l3",
            "./scripts/promote-main",
            "preview-manifest.json",
            "tideframe/l3-tree-attestation",
            "cancel-in-progress: false",
            "<release-tag>",
            "Unit-ID:",
            "Phase:",
            "Local-Attestation:",
        ):
            self.assertIn(gate_token, git_gates_text)

        ebbing_text = (
            PLUGIN_ROOT / "skills/tideframe/references/ebbing-compaction.md"
        ).read_text(encoding="utf-8")
        for ebbing_token in (
            "for-each-ref",
            "refs/heads/topic/",
            "refs/remotes/origin/topic/",
            "Dead Symbol, Obsolete Feature-Flag & Compatibility-Shim Zeroing",
            "Dependency Matrix Diagonalization",
            "Boundary Schema-Validation Consolidation",
            "Recurring Defect Sinking into `L0` Static Guards",
        ):
            self.assertIn(ebbing_token, ebbing_text)

        adapter_text = (
            PLUGIN_ROOT / "skills/tideframe/references/platform-agy.md"
        ).read_text(encoding="utf-8")
        for adapter_token in (
            "run_workflow",
            'workspace="share"',
            "topic/<id>-shard-",
            "swarm_pane",
            "swarm_monitor",
            "open_board",
            "<configDir>/sidecars/",
            '"builtin": "schedule"',
            "workspace_uris",
            "access_grants",
            "--sandbox",
        ):
            self.assertIn(adapter_token, adapter_text)

    def test_domain_gates_and_zero_arbitrary_cutoffs(self) -> None:
        skill_text = (PLUGIN_ROOT / "skills/tideframe/SKILL.md").read_text(encoding="utf-8")
        for token in (
            "Hard Human Authorization Gate",
            "Independent Read-Only Pre-Approval Blind Audit",
            "Decompose Compound Requests into Orthogonal Units",
            "Autonomous Local Domain III Closure",
            "monotonically narrows",
        ):
            self.assertIn(token, skill_text)

        adapter_text = (
            PLUGIN_ROOT / "skills/tideframe/references/platform-agy.md"
        ).read_text(encoding="utf-8")
        for token in (
            "/grill-me",
            "/artifact",
            'TypeName="research"',
            "Mode B1 — Multiple Approved Orthogonal",
            "Mode B2 — Interface-First Intra-Unit Sharding",
        ):
            self.assertIn(token, adapter_text)

        for rel in INNER_MARKDOWN_FILES:
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in FORBIDDEN_ARBITRARY_CUTOFF_PATTERNS:
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Arbitrary empirical cutoff in {rel}: {match.group(0)!r}"
                    )


if __name__ == "__main__":
    unittest.main()

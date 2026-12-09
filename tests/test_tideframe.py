"""Architectural, Manifest SSOT, zero-host-leakage, and protocol-identifier contract tests for tideframe."""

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
    "references/cognitive-addressing.md",
    "references/verification-axioms.md",
    "references/synthesis-kernel.md",
    "references/git-channels-and-gates.md",
    "references/platform-agy.md",
    "skills/rising/SKILL.md",
    "skills/ebbing/SKILL.md",
    "skills/promote/SKILL.md",
}

SKILL_ENTRYPOINTS = {
    "skills/rising/SKILL.md",
    "skills/ebbing/SKILL.md",
    "skills/promote/SKILL.md",
}

PORTABLE_CORE_FILES = [
    "rules/AGENTS.md",
    "references/cognitive-addressing.md",
    "references/verification-axioms.md",
    "references/synthesis-kernel.md",
    "references/git-channels-and-gates.md",
    "skills/rising/SKILL.md",
    "skills/ebbing/SKILL.md",
    "skills/promote/SKILL.md",
]

INNER_MARKDOWN_FILES = [
    "README.md",
    "rules/AGENTS.md",
    "references/cognitive-addressing.md",
    "references/verification-axioms.md",
    "references/synthesis-kernel.md",
    "references/git-channels-and-gates.md",
    "references/platform-agy.md",
    "skills/rising/SKILL.md",
    "skills/ebbing/SKILL.md",
    "skills/promote/SKILL.md",
]

FORBIDDEN_VERSION_PATTERNS = [
    re.compile(r"\bv\d+\.\d+(?:\.\d+)?\b"),
    re.compile(r"\b0\.1\.\w+\b"),
    re.compile(r"\b0\.2\.\w+\b"),
    re.compile(r"\b0\.3\.\w+\b"),
    re.compile(r"\b1\.5\.\d+\b"),
    re.compile(r"\b3\.2\.0\b"),
    re.compile(r"\b2\.0\.0\b"),
]

FORBIDDEN_METAPHOR_AND_TERM_PATTERNS = [
    re.compile(r"\bsubstrate\b", re.IGNORECASE),
    re.compile(r"\bflywheel\b", re.IGNORECASE),
    re.compile(r"\bratchet\b", re.IGNORECASE),
    re.compile(r"\bnorth\s+star\b", re.IGNORECASE),
    re.compile(r"\bBackfill\b", re.IGNORECASE),
]

AGY_LEAK_PATTERNS = [
    re.compile(r"\bagy\b", re.IGNORECASE),
    re.compile(r"\bantigravity\b", re.IGNORECASE),
    re.compile(r"\bswarm\b", re.IGNORECASE),
    re.compile(r"\bnative_swarm\b"),
    re.compile(r"\bnative_swarm_coordination\b"),
    re.compile(r"\bswarm_pane\b"),
    re.compile(r"\bswarm_monitor\b"),
    re.compile(r"\bswarm_narrator\b"),
    re.compile(r"\bswarm_wait\b"),
    re.compile(r"\bpost_message\b"),
    re.compile(r"\bread_board\b"),
    re.compile(r"\brun_workflow\b"),
    re.compile(r"\binvoke_subagent\b"),
    re.compile(r"\bask_question\b"),
    re.compile(r"\bupdate_steps\b"),
    re.compile(r"\bopen_board\b"),
    re.compile(r"\bNotificationTimeoutSeconds\b"),
    re.compile(r"\btranscript\.jsonl\b"),
    re.compile(r"\bsidecar\.json\b"),
    re.compile(r"\bagentapi\b"),
    re.compile(r"\bGEMINI\.md\b"),
    re.compile(r"customization://"),
    re.compile(r"sidecar://"),
    re.compile(r"\bGemini\b"),
    re.compile(r"\bClaude\b"),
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

FORBIDDEN_LEGACY_REF_PATTERNS = [
    re.compile(r"refs/heads/(?:topic|parked|quarantine)/"),
    re.compile(r"refs/remotes/origin/(?:topic|parked|quarantine)/"),
    re.compile(r"\btopic/(?:\*|<id>|ebbing-|hotfix-)"),
    re.compile(r"(?<!tide/)\b(?:parked|quarantine)/(?:<|\*)"),
]

FORBIDDEN_COMPACT_PATTERNS = [
    re.compile(r"/compact\b"),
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
    re.compile(r"(?:<=|≤)\s*6\s*(?:lines|行)", re.IGNORECASE),
    re.compile(r"(?:<=|≤)\s*~?1,?500"),
    re.compile(r"(?:<=|≤)\s*1\.2\s*KB", re.IGNORECASE),
]

COMPOSITION_ROOT_LINK = "../../references/platform-agy.md"
COMPOSITION_ROOT_MARKDOWN = "[host-adapter](../../references/platform-agy.md)"
MAX_SKILL_BODY_BYTES = 24_000


class TestTideFrameContracts(unittest.TestCase):
    def test_exact_eleven_file_plugin_whitelist(self) -> None:
        self.assertTrue(PLUGIN_ROOT.is_dir())
        self.assertFalse((REPO_ROOT / "plugins" / "addressing-swarm").exists())
        self.assertFalse((REPO_ROOT / "tests" / "test_addressing_swarm.py").exists())
        self.assertFalse((PLUGIN_ROOT / "skills" / "tideframe").exists())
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
        self.assertEqual(pjson.get("version"), "0.3.0")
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
        prompts_joined = "\n".join(prompts)
        for token in ("/tideframe:rising", "/tideframe:ebbing", "/tideframe:promote", "tide/"):
            self.assertIn(token, prompts_joined)

        mp = json.loads(MARKETPLACE_PATH.read_text(encoding="utf-8"))
        plugins = mp.get("plugins", [])
        self.assertEqual([p for p in plugins if p.get("name") == "addressing-swarm"], [])

        entries = [p for p in plugins if p.get("name") == "tideframe"]
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry.get("name"), pjson.get("name"))
        self.assertEqual(entry.get("version"), "0.3.0")
        self.assertEqual(entry.get("description"), pjson.get("description"))
        self.assertEqual(entry.get("source"), "./plugins/tideframe")
        self.assertIs(entry.get("strict"), False)
        self.assertEqual(
            entry.get("skills"),
            ["./skills/rising", "./skills/ebbing", "./skills/promote"],
        )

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
                    if rel in SKILL_ENTRYPOINTS
                    else line
                )
                for pattern in AGY_LEAK_PATTERNS:
                    match = pattern.search(scan_line)
                    if match is not None:
                        self.fail(
                            f"Host runtime leakage in Portable Core {rel}:{lineno}: {match.group(0)!r}"
                        )

    def test_zero_legacy_refs_and_zero_compact_coupling(self) -> None:
        scan_paths = [PLUGIN_ROOT / rel for rel in sorted(EXPECTED_FILES)] + [MARKETPLACE_PATH]
        for path in scan_paths:
            rel = path.relative_to(REPO_ROOT)
            text = path.read_text(encoding="utf-8")
            for pattern in FORBIDDEN_LEGACY_REF_PATTERNS:
                match = pattern.search(text)
                if match is not None:
                    self.fail(f"Legacy branch ref leak in {rel}: {match.group(0)!r}")

        for rel in sorted(EXPECTED_FILES):
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in FORBIDDEN_COMPACT_PATTERNS:
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Forbidden /compact coupling in plugins/tideframe/{rel}: {match.group(0)!r}"
                    )

    def test_protocol_structural_completeness(self) -> None:
        agents_text = (PLUGIN_ROOT / "rules/AGENTS.md").read_text(encoding="utf-8")
        for token in ("local-only", "`rising`", "`ebbing`", "`promote`"):
            self.assertIn(token, agents_text)

        for skill_rel in sorted(SKILL_ENTRYPOINTS):
            skill_path = PLUGIN_ROOT / skill_rel
            skill_bytes = skill_path.read_bytes()
            self.assertLessEqual(len(skill_bytes), MAX_SKILL_BODY_BYTES, skill_rel)
            skill_text = skill_bytes.decode("utf-8")
            self.assertEqual(skill_text.count(COMPOSITION_ROOT_LINK), 1, skill_rel)
            self.assertEqual(skill_text.count(COMPOSITION_ROOT_MARKDOWN), 1, skill_rel)
            self.assertNotIn("disable-model-invocation:", skill_text, skill_rel)

        rising_text = (PLUGIN_ROOT / "skills/rising/SKILL.md").read_text(encoding="utf-8")
        for token in (
            "refs/heads/tide/rising/<id>",
            "refs/heads/tide/hotfix/<id>",
            "Depends-On:",
            "local-only",
            "../../references/cognitive-addressing.md",
            "../../references/verification-axioms.md",
            "../../references/synthesis-kernel.md",
            "../../references/git-channels-and-gates.md",
        ):
            self.assertIn(token, rising_text)

        ebbing_text = (PLUGIN_ROOT / "skills/ebbing/SKILL.md").read_text(encoding="utf-8")
        for token in (
            "for-each-ref",
            "refs/heads/tide/rising/",
            "refs/heads/tide/ebbing/",
            "refs/heads/tide/hotfix/",
            "refs/heads/tide/shards/",
            "refs/remotes/origin/tide/shards/",
            "./scripts/gate l2 --phase ebbing",
            "../../references/cognitive-addressing.md",
            "../../references/verification-axioms.md",
            "../../references/synthesis-kernel.md",
            "../../references/git-channels-and-gates.md",
        ):
            self.assertIn(token, ebbing_text)

        promote_text = (PLUGIN_ROOT / "skills/promote/SKILL.md").read_text(encoding="utf-8")
        for token in (
            "git cat-file -t",
            "refs/notes/tideframe-attestations",
            "Depends-On:",
            "git merge --ff-only",
            "tide/parked/<phase>/<id>",
            "dist/preview-manifest.json",
            "../../references/verification-axioms.md",
            "../../references/git-channels-and-gates.md",
        ):
            self.assertIn(token, promote_text)

        kernel_text = (PLUGIN_ROOT / "references/synthesis-kernel.md").read_text(encoding="utf-8")
        for token in (
            "worktree prune",
            "<pre_run_sha>",
            "<interface_sha>",
            "refs/heads/tide/quarantine/<phase>/<id>",
            "refs/heads/tide/shards/<phase>/<id>-shard-<k>",
            "Unit-ID:",
            "Phase:",
            "Local-Attestation:",
            "Depends-On:",
            "./cognitive-addressing.md",
            "./verification-axioms.md",
            "./git-channels-and-gates.md",
        ):
            self.assertIn(token, kernel_text)

        git_gates_text = (
            PLUGIN_ROOT / "references/git-channels-and-gates.md"
        ).read_text(encoding="utf-8")
        for token in (
            "refs/heads/main",
            "refs/heads/preview",
            "refs/heads/tide/rising/",
            "refs/heads/tide/ebbing/",
            "refs/heads/tide/hotfix/",
            "refs/heads/tide/shards/<phase>/<id>-shard-<k>",
            "refs/heads/tide/parked/<phase>/<id>",
            "refs/heads/tide/quarantine/<phase>/<id>",
            "refs/notes/tideframe-attestations",
            'test "$(git cat-file -t "${TREE_HASH}")" = "tree"',
            "Unit-ID:",
            "Phase:",
            "Local-Attestation:",
            "Depends-On:",
            "git merge --ff-only",
            "tier=",
            "gates=",
            "./scripts/gate l0",
            "./scripts/gate l1 --base main",
            "./scripts/gate l2 --phase",
            "./scripts/gate l3",
            "./scripts/promote-main",
            "preview-manifest.json",
            "tideframe/l3-tree-attestation",
            "cancel-in-progress: false",
            "<release-tag>",
        ):
            self.assertIn(token, git_gates_text)

        adapter_text = (PLUGIN_ROOT / "references/platform-agy.md").read_text(encoding="utf-8")
        for token in (
            "/grill-me",
            "/artifact",
            'TypeName="research"',
            "transcript.jsonl",
            "refs/heads/tide/shards/<phase>/<id>-shard-<k>",
            "swarm_pane",
            "swarm_monitor",
            "open_board",
            "NotificationTimeoutSeconds",
            "<configDir>/sidecars/",
            '"builtin": "schedule"',
            "workspace_uris",
            "access_grants",
            "--sandbox",
            "./cognitive-addressing.md",
            "./verification-axioms.md",
        ):
            self.assertIn(token, adapter_text)

    def test_zero_arbitrary_cutoffs_and_banned_terms(self) -> None:
        for rel in INNER_MARKDOWN_FILES:
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in (
                *FORBIDDEN_ARBITRARY_CUTOFF_PATTERNS,
                *FORBIDDEN_METAPHOR_AND_TERM_PATTERNS,
            ):
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Forbidden cutoff or term in {rel}: {match.group(0)!r}"
                    )


if __name__ == "__main__":
    unittest.main()

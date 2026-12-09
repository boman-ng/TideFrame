"""Irreducible architectural, Manifest SSOT, zero-host-leakage, and Git protocol contract tests for tideframe."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ROOT = REPO_ROOT / "plugins" / "tideframe"
MARKETPLACE_PATH = REPO_ROOT / ".claude-plugin" / "marketplace.json"
PHILOSOPHY_PATH = REPO_ROOT / "docs" / "PHILOSOPHY.md"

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

SEMVER_LITERAL_RE = re.compile(r"\bv?\d+\.\d+\.\d+\b")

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

FORBIDDEN_NUMERIC_CUTOFF_PATTERNS = [
    re.compile(
        r"(?:<=|≤)\s*~?\d+(?:[.,]\d+)?\s*(?:lines|chars|KB|tokens|retries|rounds)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bmax[_\s-](?:attempts|retries|rounds)\s*=\s*\d+",
        re.IGNORECASE,
    ),
]

COMPOSITION_ROOT_LINK = "../../references/platform-agy.md"
COMPOSITION_ROOT_MARKDOWN = "[host-adapter](../../references/platform-agy.md)"

GIT_PROTOCOL_IDENTIFIERS = (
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
)


class TestTideFrameContracts(unittest.TestCase):
    def test_exact_eleven_file_plugin_whitelist(self) -> None:
        self.assertTrue(PLUGIN_ROOT.is_dir())
        self.assertTrue((REPO_ROOT / "plugins" / ".gitkeep").is_file())

        actual = {
            str(p.relative_to(PLUGIN_ROOT).as_posix())
            for p in PLUGIN_ROOT.rglob("*")
            if p.is_file()
        }
        self.assertEqual(actual, EXPECTED_FILES)

    def test_manifest_ssot_parity_and_zero_version_literals(self) -> None:
        pjson = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson.get("name"), "tideframe")

        prompts = pjson.get("suggestedPrompts")
        self.assertIsInstance(prompts, list)
        self.assertTrue(all(isinstance(p, str) and bool(p.strip()) for p in prompts))
        prompts_joined = "\n".join(prompts)
        for cmd in ("/tideframe:rising", "/tideframe:ebbing", "/tideframe:promote"):
            self.assertIn(cmd, prompts_joined)

        mp = json.loads(MARKETPLACE_PATH.read_text(encoding="utf-8"))
        entries = [p for p in mp.get("plugins", []) if p.get("name") == "tideframe"]
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry.get("name"), pjson.get("name"))
        self.assertEqual(entry.get("version"), pjson.get("version"))
        self.assertEqual(entry.get("description"), pjson.get("description"))
        self.assertEqual(entry.get("source"), "./plugins/tideframe")
        self.assertIs(entry.get("strict"), False)
        self.assertEqual(
            entry.get("skills"),
            ["./skills/rising", "./skills/ebbing", "./skills/promote"],
        )

        version_str = str(pjson["version"])
        dynamic_version_re = re.compile(rf"\b{re.escape(version_str)}\b")
        version_scan_paths = [PLUGIN_ROOT / rel for rel in INNER_MARKDOWN_FILES]
        if PHILOSOPHY_PATH.is_file():
            version_scan_paths.append(PHILOSOPHY_PATH)

        for path in version_scan_paths:
            rel = path.relative_to(REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            for pattern in (SEMVER_LITERAL_RE, dynamic_version_re):
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Manifest SSOT version literal leak in {rel}: {match.group(0)!r}"
                    )

    def test_portable_core_zero_host_leakage_and_single_composition_root(self) -> None:
        for rel in PORTABLE_CORE_FILES:
            lines = (PLUGIN_ROOT / rel).read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, start=1):
                scan_line = (
                    line.replace(COMPOSITION_ROOT_LINK, "", 1)
                    if rel in SKILL_ENTRYPOINTS
                    else line
                )
                for pattern in AGY_LEAK_PATTERNS:
                    match = pattern.search(scan_line)
                    if match is not None:
                        self.fail(
                            f"Host runtime leakage in Portable Core {rel}:{lineno}: {match.group(0)!r}"
                        )

        for skill_rel in sorted(SKILL_ENTRYPOINTS):
            skill_text = (PLUGIN_ROOT / skill_rel).read_text(encoding="utf-8")
            self.assertEqual(skill_text.count(COMPOSITION_ROOT_LINK), 1, skill_rel)
            self.assertEqual(skill_text.count(COMPOSITION_ROOT_MARKDOWN), 1, skill_rel)
            self.assertNotIn("disable-model-invocation:", skill_text, skill_rel)

    def test_zero_legacy_refs_compact_coupling_and_numeric_cutoffs(self) -> None:
        ref_scan_paths = [PLUGIN_ROOT / rel for rel in sorted(EXPECTED_FILES)] + [
            MARKETPLACE_PATH
        ]
        for path in ref_scan_paths:
            rel = path.relative_to(REPO_ROOT).as_posix()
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

        for rel in INNER_MARKDOWN_FILES:
            text = (PLUGIN_ROOT / rel).read_text(encoding="utf-8")
            for pattern in FORBIDDEN_NUMERIC_CUTOFF_PATTERNS:
                match = pattern.search(text)
                if match is not None:
                    self.fail(
                        f"Forbidden numeric cutoff in plugins/tideframe/{rel}: {match.group(0)!r}"
                    )

    def test_git_protocol_identifiers(self) -> None:
        git_gates_text = (
            PLUGIN_ROOT / "references/git-channels-and-gates.md"
        ).read_text(encoding="utf-8")
        for token in GIT_PROTOCOL_IDENTIFIERS:
            self.assertIn(token, git_gates_text)


if __name__ == "__main__":
    unittest.main()

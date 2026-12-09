"""Contract guards for docs/PHILOSOPHY.md and docs/profiles/greenfield-priors.md."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PHILOSOPHY_PATH = REPO_ROOT / "docs" / "PHILOSOPHY.md"
PRIORS_PATH = REPO_ROOT / "docs" / "profiles" / "greenfield-priors.md"

FORBIDDEN_VERSION_PATTERNS = (
    re.compile(r"\bv?\d+\.\d+\.\d+\b"),
    re.compile(r"\bv\d+\.\d+\b"),
)

FORBIDDEN_METAPHOR_AND_TERM_PATTERNS = (
    re.compile(r"\bsubstrate\b", re.IGNORECASE),
    re.compile(r"\bflywheel\b", re.IGNORECASE),
    re.compile(r"\bratchet\b", re.IGNORECASE),
    re.compile(r"\bnorth\s+star\b", re.IGNORECASE),
    re.compile(r"\bbackfill\b", re.IGNORECASE),
)

FORBIDDEN_VAGUE_MODIFIER_PATTERNS = (
    re.compile(r"\bgenerally\b", re.IGNORECASE),
    re.compile(r"\busually\b", re.IGNORECASE),
    re.compile(r"\bas\s+appropriate\b", re.IGNORECASE),
)

HOST_PATH_RE = re.compile(
    r"(?:\x2f(?:home|Users)\x2f[^\x2f\s\"'`]+\x2f|[A-Za-z]:\x5cUsers\x5c)",
    re.IGNORECASE,
)

REQUIRED_PHILOSOPHY_SECTIONS = (
    "## 0. Controlled Glossary",
    "## 1. Genesis",
    "## 2. Self-Evolution Invariants",
    "## 3. External-Engineering Invariants",
)

REQUIRED_GLOSSARY_TERMS = (
    "Invariant",
    "Heuristic",
    "Relational Skeleton",
    "Semantic Pointer",
    "Alignable Difference",
    "Unit",
    "Phase",
    "Gate",
    "Attestation",
    "Stigmergy",
    "One-Way Door",
    "Two-Way Door",
    "Ablate",
    "Harden",
    "Rebutting Defeater",
    "Undercutting Defeater",
    "Cold Zone",
    "Quarantine",
)

REQUIRED_PRIORS_PRECEDENCE = (
    "Universal Verification Axioms > Target Repository Authoritative SSOT > Greenfield Engineering Priors"
)

REQUIRED_PRIORS_DIMENSIONS = (
    "System & Module Architecture",
    "Programming Style & Abstraction Discipline",
    "Types, Data & State Modeling",
    "Error Handling, Concurrency & Failure Semantics",
    "Interface, Config & Interaction Design",
    "Build, Test & Delivery Engineering",
)


class TestDocsContracts(unittest.TestCase):
    def test_constitution_and_priors_files_exist(self) -> None:
        self.assertTrue(PHILOSOPHY_PATH.is_file(), f"missing {PHILOSOPHY_PATH}")
        self.assertTrue(PRIORS_PATH.is_file(), f"missing {PRIORS_PATH}")

    def test_philosophy_sections_and_controlled_glossary(self) -> None:
        text = PHILOSOPHY_PATH.read_text(encoding="utf-8")
        positions: list[int] = []
        for heading in REQUIRED_PHILOSOPHY_SECTIONS:
            pos = text.find(heading)
            self.assertNotEqual(pos, -1, f"missing required section heading: {heading!r}")
            positions.append(pos)
        self.assertEqual(positions, sorted(positions), "philosophy sections are out of order")

        glossary_section = text[positions[0] : positions[1]]
        for term in REQUIRED_GLOSSARY_TERMS:
            self.assertIn(
                f"**{term}**",
                glossary_section,
                f"missing controlled glossary term definition: {term!r}",
            )

    def test_philosophy_zero_versions_banned_metaphors_and_vague_modifiers(self) -> None:
        text = PHILOSOPHY_PATH.read_text(encoding="utf-8")
        for pattern in (
            *FORBIDDEN_VERSION_PATTERNS,
            *FORBIDDEN_METAPHOR_AND_TERM_PATTERNS,
            *FORBIDDEN_VAGUE_MODIFIER_PATTERNS,
        ):
            match = pattern.search(text)
            if match is not None:
                self.fail(
                    f"forbidden literal/term in docs/PHILOSOPHY.md: {match.group(0)!r}"
                )

    def test_greenfield_priors_precedence_and_six_dimensions(self) -> None:
        text = PRIORS_PATH.read_text(encoding="utf-8")
        self.assertIn(REQUIRED_PRIORS_PRECEDENCE, text)
        for dimension in REQUIRED_PRIORS_DIMENSIONS:
            self.assertIn(dimension, text, f"missing engineering dimension: {dimension!r}")

    def test_docs_zero_absolute_host_path_leaks(self) -> None:
        for path in (PHILOSOPHY_PATH, PRIORS_PATH):
            text = path.read_text(encoding="utf-8")
            match = HOST_PATH_RE.search(text)
            if match is not None:
                self.fail(f"absolute host path leak in {path.name}: {match.group(0)!r}")


if __name__ == "__main__":
    unittest.main()

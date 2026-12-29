#!/usr/bin/env -S python3 -B
from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True

import voyage_log  # noqa: E402

SECTION = re.compile(r"^##\s+(P[012])\b", re.I)
HEADING = re.compile(r"^###\s+(.+)$")
EMPTY = re.compile(r"^(?:none|n/a|nil)(?:[\s—\-:].*)?$", re.I)
TARGET = re.compile(r"TARGET_SHA:\s*`?([0-9a-f]+)`?", re.I)
LOCATION = re.compile(r"[\w./-]+:\d+\b")
FENCE = re.compile(r"^`{3,}|^~{3,}")
LIKELIHOOD = re.compile(
    r"^(?:[-*]\s*)?(?:\*\*)?Likelihood(?:\*\*)?\s*:\s*(?:\*\*)?\s*[`*]*"
    r"(?:(?P<high>(?:high|deterministic|certain|always)\b)|"
    r"(?P<medium>(?:medium|moderate|reachable|conditional|plausible)\b)|"
    r"(?P<low>(?:(?:very\s+)?low|negligible|theoretical|rare|unlikely)\b))",
    re.I,
)


def markdown(text: str) -> Iterator[tuple[str, str]]:
    fence = ""
    for raw in text.splitlines():
        line = raw.strip()
        if fence:
            if line.startswith(fence) and not line.rstrip(fence[0]):
                fence = ""
            line = ""
        elif match := FENCE.match(line):
            fence = match[0]
            line = ""
        yield raw, line


@dataclass
class Finding:
    title: str
    lines: list[str]
    likelihood: str | None = None
    body: list[str] = field(default_factory=list[str])

    def append(self, raw: str, line: str) -> None:
        self.lines.append(raw)
        if line:
            self.body.append(line)
        if self.likelihood is None and (match := LIKELIHOOD.match(line)):
            self.likelihood = match.lastgroup

    def placeholder(self) -> bool:
        return bool(self.body) and all(
            re.fullmatch(r"(?:[-*]\s*)?(?:none|n/a|nil)\.?", line, re.I) for line in self.body
        )

    def summary(self) -> str:
        location = LOCATION.search("\n".join([self.title, *self.body]))
        return f"- {self.title}" + (f" [{location[0]}]" if location else "")


@dataclass
class Report:
    sha: str | None
    sections: dict[str, list[Finding]]
    kept: list[Finding]
    triage: list[Finding]

    def record(self, state: voyage_log.Record, key: str) -> None:
        count, high = len(self.kept), len(self.triage)
        dropped = sum(map(len, self.sections.values())) - count - high
        verdict = (
            f"Intercepted {count} production P0 defect(s); fix wave required."
            if count
            else "Static verification passed with 0 P0 defects."
        )
        details = [
            f"P0 · {count}",
            *(f.summary() for f in self.kept),
            f"HIGH_P1_TRIAGE: {high}",
            *(f.summary() for f in self.triage),
        ]
        node = {
            "id": key,
            "status": "warning" if count else "done",
            "rung": "R3",
            "sha": self.sha[:7] if self.sha else None,
            "p0_kept": count,
            "verdict": f"{verdict}\nFiltered {dropped} low-risk item(s); "
            f"{high} high-likelihood P1 item(s) queued for triage.",
            "excerpt": "\n".join(details),
        }
        if not any(n["id"] == key for n in state["nodes"]):
            node.update(title="Static Verification", role="Static Verifier")
        voyage_log.update(state, {"nodes": [node]})


def parse(text: str, expected: str | None) -> Report:
    sections: dict[str, list[Finding]] = {}
    section: list[Finding] | None = None
    finding = None
    sha = None
    for raw, line in markdown(text):
        if sha is None and (match := TARGET.fullmatch(line)):
            sha = match[1].lower()
        elif match := SECTION.match(line):
            section = sections.setdefault(match[1].upper(), [])
            finding = None
        elif section is not None and (match := HEADING.match(line)):
            title = match[1]
            finding = None if EMPTY.fullmatch(title) else Finding(title, [raw])
            if finding:
                section.append(finding)
        elif finding:
            finding.append(raw, line)
    if expected is not None:
        validate_sha(sha, expected.lower())
    if "P0" not in sections:
        message = "malformed report (missing '## P0' section)"
        raise ValueError(message)
    sections = {key: [f for f in group if not f.placeholder()] for key, group in sections.items()}
    validate_likelihoods(sections)
    return Report(
        sha,
        sections,
        [f for f in sections["P0"] if f.likelihood != "low"],
        [f for f in sections.get("P1", []) if f.likelihood == "high"],
    )


def validate_likelihoods(sections: dict[str, list[Finding]]) -> None:
    for level in ("P0", "P1"):
        for finding in sections.get(level, []):
            if finding.likelihood is None:
                message = f"missing or unrecognized Likelihood in {level} finding: {finding.title}"
                raise ValueError(message)


def validate_sha(sha: str | None, expected: str) -> None:
    if (
        not sha
        or not re.fullmatch("[0-9a-f]+", expected)
        or not (sha.startswith(expected) or expected.startswith(sha))
    ):
        message = f"TARGET_SHA mismatch: expected {expected}, found {sha or 'missing'}"
        raise ValueError(message)


def render(report: Report) -> Iterator[str]:
    sections, kept, triage = report.sections, report.kept, report.triage
    p1 = sections.get("P1", [])
    p0 = sections["P0"]
    yield "VERDICT: REQUEST_CHANGES" if kept else "VERDICT: APPROVE"
    yield (
        f"FILTERED: P2={len(sections.get('P2', []))} P1={len(p1)} P1_high={len(triage)} "
        f"P0_dropped_low={len(p0) - len(kept)} P0_kept={len(kept)}"
    )
    for finding in kept:
        yield ""
        yield from finding.lines
    if triage:
        yield "HIGH_P1_TRIAGE:"
        yield from (finding.summary() for finding in triage)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--expect-sha")
    parser.add_argument("--run-dir", type=Path)
    parser.add_argument("--node-id")
    args = parser.parse_args()
    try:
        report = parse(args.report.read_text(encoding="utf-8"), args.expect_sha)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    sys.stdout.write("\n".join(render(report)) + "\n")
    voyage_log.hook(
        args.run_dir, lambda state: report.record(state, args.node_id or args.report.stem)
    )


if __name__ == "__main__":
    main()

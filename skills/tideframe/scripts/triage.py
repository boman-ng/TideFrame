#!/usr/bin/env -S python3 -B -P
from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path = [p for p in sys.path if Path(p or ".").resolve() != SCRIPTS_DIR]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from scripts import trace

SECTION = re.compile(r"^##\s+(P[012])\b", re.I)
HEADING = re.compile(r"^###(?!#)\s+(.+)$")
EMPTY = re.compile(r"(?:(?:[-*]|###)\s+)?(?:none|n/a|nil)\.?", re.I)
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
    if fence:
        raise ValueError("unterminated Markdown code fence")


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
        if match := LIKELIHOOD.match(line):
            if self.likelihood is not None:
                message = f"multiple Likelihood entries in finding: {self.title}"
                raise ValueError(message)
            self.likelihood = match.lastgroup

    def summary(self) -> str:
        location = LOCATION.search("\n".join([self.title, *self.body]))
        return f"- {self.title}" + (f" [{location[0]}]" if location else "")


@dataclass
class Report:
    sha: str | None
    sections: dict[str, list[Finding]]
    kept: list[Finding]
    triage: list[Finding]

    def record(self, state: trace.Record, key: str) -> None:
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
            "level": "L3",
            "sha": self.sha,
            "p0_kept": count,
            "verdict": f"{verdict}\nFiltered {dropped} low-risk item(s); "
            f"{high} high-likelihood P1 item(s) queued for triage.",
            "excerpt": "\n".join(details),
        }
        trace.record(state, node, title="Static Verification", role="Static Verifier")


def parse(text: str, expected: str | None) -> Report:
    sections: dict[str, list[Finding]] = {}
    section: list[Finding] | None = None
    empty = False
    sha = None
    for raw, line in markdown(text):
        if match := SECTION.match(line):
            if section == [] and not empty:
                raise ValueError("missing findings or explicit empty marker")
            level = match[1].upper()
            if level in sections:
                raise ValueError(f"duplicate section: {level}")
            section = sections[level] = []
            empty = False
        elif re.match(r"^#{1,6}\s+", line) and not HEADING.match(line):
            message = f"unexpected heading level: {line}"
            raise ValueError(message)
        elif section is None:
            if not line:
                continue
            if sha is not None or not (match := TARGET.fullmatch(line)):
                raise ValueError(f"unexpected line before report sections: {line}")
            sha = match[1].lower()
        elif line and empty:
            raise ValueError("unexpected content after empty marker")
        elif EMPTY.fullmatch(line):
            if section:
                raise ValueError("cannot mix findings and empty markers")
            empty = True
        elif match := HEADING.match(line):
            section.append(Finding(match[1], [raw]))
        elif section:
            section[-1].append(raw, line)
        elif line:
            raise ValueError(f"expected a finding heading or empty marker: {line}")
    if expected is not None:
        validate_sha(sha, expected.lower())
    if "P0" not in sections:
        message = "malformed report (missing '## P0' section)"
        raise ValueError(message)
    if section == [] and not empty:
        raise ValueError("missing findings or explicit empty marker")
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
        f"TRIAGED: P2={len(sections.get('P2', []))} P1={len(p1)} P1_high={len(triage)} "
        f"P0_dropped_low={len(p0) - len(kept)} P0_kept={len(kept)}"
    )
    for finding in kept:
        yield ""
        yield from finding.lines
    if triage:
        yield ""
        yield "HIGH_P1_TRIAGE:"
        for finding in triage:
            yield ""
            yield from finding.lines


def resolve_node_id(state: trace.Record, requested: str | None, stem: str) -> str:
    if requested:
        return requested
    running: list[str] = []
    matches: list[str] = []
    for node in state["nodes"]:
        key = node["id"]
        if key == stem:
            return stem
        verifier = node.get("role") == "Static Verifier"
        active = node.get("status") == "running"
        if verifier and active:
            running.append(key)
        if (verifier or active) and key.endswith(f"-{stem}"):
            matches.append(key)
    if len(running) == 1:
        return running[0]
    return matches[0] if len(matches) == 1 else stem


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--expect-sha")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--run-dir", type=Path, default=trace.default_run_dir())
    parser.add_argument("--node-id")
    args = parser.parse_args()
    try:
        report = parse(args.report.read_text(encoding="utf-8"), args.expect_sha)
    except (OSError, ValueError) as error:
        if args.check:
            parser.error(
                f"{error}\nUse TARGET_SHA: {args.expect_sha or '<sha>'} before ## P2, ## P1, "
                "and ## P0 sections. Write None or ### F<k>: <title> followed by "
                "Likelihood: High | Medium | Low."
            )
        parser.error(str(error))
    if args.check:
        sys.stdout.write("OK: valid static report\n")
        return
    sys.stdout.write("\n".join(render(report)) + "\n")
    trace.hook(
        args.run_dir,
        lambda state: report.record(state, resolve_node_id(state, args.node_id, args.report.stem)),
    )


if __name__ == "__main__":
    main()

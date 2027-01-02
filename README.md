# TideFrame

TideFrame is a multi-agent software engineering skill for T3 Code. Humans set
product direction. A Coordinator scopes and integrates work, and independent
agents test the result. Read the [philosophy](docs/PHILOSOPHY.md) for the
reasoning and the [skill](skills/tideframe/SKILL.md) for the operating contract.

## T3 Code Quickstart

Use Python 3.12+, Git, and T3 Code with both `antigravity` and `codex` configured.
The target repository's `AGENTS.md` or active session instructions can override
[role-model mappings](skills/tideframe/SKILL.md#model-routing-matrix).
Overrides follow the same fail-closed rule. An unavailable target stops the
run without silent substitution.

Replace both placeholders with absolute checkout paths and run this command.
Reserve the destination for the TideFrame symlink. Repeating the command
refreshes the link and keeps a single local ignore entry.

```sh
cd "<path-to-TideFrame>" &&
skill="$PWD/skills/tideframe" &&
test -f "$skill/SKILL.md" &&
cd "<target-repo>" &&
mkdir -p .agent/skills &&
excl=$(git rev-parse --git-path info/exclude) &&
mkdir -p "$(dirname "$excl")" &&
{ grep -qxF '/.agent/' "$excl" 2>/dev/null || printf '\n/.agent/\n' >> "$excl"; } &&
ln -sfn "$skill" .agent/skills/tideframe
```

Open the target repository in T3 Code and ask TideFrame to trace and fix a
discrepancy between two public commands using the same input. Follow findings,
fixes, and rechecks in the Execution Trace at `.agent/traces/latest.html` for
Phased, Sweep, extension activations, and Direct retries or escalations.

## Four Tracks

[Track Selection](skills/tideframe/SKILL.md#track-selection) prioritizes risk and coupling over size.

| Track | Scope | Delivery |
| --- | --- | --- |
| Inline | One known connection (<= 1 file, <= 15 LOC) | The Coordinator wires and checks it. |
| Direct | Localized, low-risk work (<= 10 files) | One Implementer builds and an independent Reviewer checks acceptance. |
| Sweep | Mechanical, behavior-preserving changes | Parallel Implementers work in isolation before serial integration and one review. |
| Phased | Coupled behavior or high failure impact | Phase 0 sets scope and contracts. Phases 1-3 follow Build -> Refactor -> Verify. |

## Scripts and Optional Workflows

- [worktree.py](skills/tideframe/scripts/worktree.py) integrates isolated changes, runs gates, and checks cleanup.
- [triage.py](skills/tideframe/scripts/triage.py) checks the report revision and selects static findings for review.
- [trace.py](skills/tideframe/scripts/trace.py) records causal dependencies and renders the Execution Trace.
- [profile.py](skills/tideframe/scripts/profile.py) prints cognitive calibration for the resolved model, or nothing for an unprofiled model.
- [stage.py](skills/tideframe/scripts/stage.py) stages terminal (`pty`) and web (`web`) flows on loopback.

The [Human Simulator](skills/tideframe/extensions/human_simulator.md) tests
discovery, feedback, and recovery through CLI, TUI, web, and onboarding flows.
[Workflow Evolution](skills/tideframe/references/evolution.md) starts only on
human request and uses observed outcomes to propose changes to the skill.

## Repository Layout

```text
docs/PHILOSOPHY.md
skills/tideframe/
    SKILL.md
    references/
        axioms.md
        contracts.md
        evolution.md
        models/
    extensions/
        human_simulator.md
        ux_guidelines.md
    scripts/
        worktree.py
        triage.py
        trace.py
        profile.py
        stage.py
scripts/validate.py
tests/
```

## Validation

With uv installed, run these checks from the TideFrame repository root.

```sh
uv run ruff check &&
uv run ruff format --check &&
uv run pyright &&
uv run python3 -B scripts/validate.py &&
uv run python3 -B -m unittest discover -s tests -v
```

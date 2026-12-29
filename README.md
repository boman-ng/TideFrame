# TideFrame

TideFrame is an axiomatic multi-agent software engineering coordination skill for
T3 Code. It separates human product judgment, implementation, and independent
verification. Read the [philosophy](docs/PHILOSOPHY.md) for the reasoning and
the [skill](skills/tideframe/SKILL.md) for the operating contract.

## T3 Code Quickstart

Replace both placeholders with checkout paths. Run this once from a shell with
an unused `.agent/skills/tideframe` destination.

```sh
cd "<path-to-TideFrame>" &&
skill="$PWD/skills/tideframe" &&
cd "<target-repo>" &&
mkdir -p .agent/skills &&
printf '\n/.agent/\n' >> "$(git rev-parse --git-path info/exclude)" &&
ln -s "$skill" .agent/skills/tideframe
```

Open the target repository in T3 Code and ask it to use TideFrame for a task.
For example, ask it to trace and fix a discrepancy between two public commands
and verify both against the same input. Parallel-Sweep and Decoupled runs, Extension Agent
activations, and Direct retries or escalations produce a causal DAG dashboard at
`.agent/voyages/latest.html`. Follow its edges from findings to fixes and rechecks.

## Four Risk-Proportional Tracks

| Track | When it fits | How work proceeds |
| --- | --- | --- |
| Coordinator Inline Glue | One small, known connection | The coordinator wires it and checks the result. |
| Direct | Localized, low-risk changes | One implementer builds and an independent reviewer checks acceptance. |
| Parallel-Sweep | Broad mechanical changes preserving behavior | Isolated writers work in parallel, then changes integrate serially for combined review. |
| Decoupled | Coupled behavior or high failure impact | Phase 0 sets scope and contracts. Phases 1–3 follow `DP1 -> DP2 -> DP3` to establish behavior, simplify while preserving it, then verify the frozen result independently. |

## Executable Scripts

- `integrate_and_gc.py` integrates isolated changes, runs gates, and checks cleanup.
- `filter_p0_findings.py` checks the review revision and filters static findings for triage.
- `voyage_log.py` records causal dependencies and renders the dashboard.
- `human_stage.py` stages interactive terminal and web flows on loopback.

The **Human Simulator extension** tests CLI, TUI, web, and onboarding flows
from the outside, including discoverability, feedback, and recovery.

**Recursive Self-Improvement (RSI)** starts on human request. It traces actual
outcomes back to coordination decisions and proposes changes to scripts or
contracts while keeping model weights fixed.

## Repository Layout

```text
docs/PHILOSOPHY.md
skills/tideframe/
    SKILL.md
    references/
        engineering_axioms.md
        prompt_contracts.md
        RSI.md
    extensions/
        human_simulator.md
        human_taste_axioms.md
    scripts/
        integrate_and_gc.py
        filter_p0_findings.py
        voyage_log.py
        human_stage.py
scripts/validate.py
tests/
```

## Validation

Run the [offline validator](scripts/validate.py) and behavioral tests from the
TideFrame repository root.

```sh
python3 -B scripts/validate.py
python3 -B -m unittest discover -s tests -v
```

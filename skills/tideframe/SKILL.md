---
name: tideframe
description: Coordinate multi-agent software engineering. Partition work by scope and risk, integrate isolated changes, verify structure and behavior independently, and challenge assumptions after repeated failures.
---

# TideFrame Coordination

The Coordinator owns scope, dependencies, integration, and adjudication. Check repository facts before asking the human. Challenge flawed premises and address the defect class. Never implement and approve a feature in the coordinating context.
Apply the [axioms](references/axioms.md). Dispatch each role with [common rules](references/contracts.md#0-common-rules) and its contract. Start every review, verification, and consultation in a fresh context with verified objectives, constraints, diffs, and evidence. Withhold author judgments. Share read-only checkouts by default. Load [Workflow Evolution](references/evolution.md) only on human request.

## Track Selection
Inspect `git diff --stat`, coupling, and failure impact. Route high risk to Phased first. Reassess when scope changes.

- **Inline** (<= 1 file, <= 15 LOC). The Coordinator wires one known connection between waves. Exclude features and `RESIDUAL` items. Wait for `tier1 exit=0` before dispatch.
- **Direct** (<= 10 files). Assign one localized, low-risk slice to an [Implementer](references/contracts.md#1-implementer-refactorer-specialist-and-scout). Integrate and obtain independent acceptance from a [Reviewer](references/contracts.md#5-reviewer).
- **Sweep**. Partition mechanical, behavior-preserving changes among parallel Implementers. Integrate serially, run the full gate once, then dispatch one Reviewer. Skip Phases 2 and 3.
- **Phased**. For coupled behavior, concurrency, state machines, schemas, or runtime upgrades, run Phases 0-3 (Build -> Refactor -> Verify).

## Phase 0: Scoping and Contract Pre-Commit
For every track, before work begins, set `SCRIPTS` to this skill's absolute scripts directory. Create a private task directory and pass absolute paths to every role.

```sh
export RUN_DIR="${XDG_RUNTIME_DIR:-/tmp/tideframe-$(id -u)}/<task-slug>"
export TMPDIR="$RUN_DIR/scratch"
install -d -m 0700 "$RUN_DIR" "$TMPDIR"
```

Initialize the [Execution Trace](scripts/trace.py) for Phased, Sweep, every extension activation, and Direct retries or escalations. Choose one `--track Phased|Sweep|Direct`.

```sh
python3 -B "$SCRIPTS/trace.py" init --run-dir "$RUN_DIR" --title "<title>" --track "<track>" --scope "<scope>"
```

Before each wave, register dependencies with `trace.py node --id <id> --role "<role>" --status running --parents <ids>` (comma-separated) or `batch --spec -`. Mark fixes `causal_fix` and premise changes `double_loop`. Close manual nodes with status, causal verdict, and [evidence](references/axioms.md#evidence-levels) (`--level L2|L3|L4|L5`). Integration and triage record their own nodes.
State lives in `$RUN_DIR/trace.json`. Check `TRACE: <path>` and link `.agent/traces/latest.html` at transitions and closeout. Retain the latest 20 traces. Display the dashboard in chat only on request.

Record one to three lines per scoping check before a Phased build or parallel dispatch.

1. Identify redundant paths, state, and compensating logic to remove.
2. Apply Near-Decomposability. Use `git grep` to map callers, guards, allowlists, and shared write targets.
3. Identify reusable dependencies and authoritative definitions for `REUSE_FIRST`.
4. List YAGNI exclusions and protect immutable provenance, snapshots, and raw evidence.
5. Design an End-to-End Integration Probe through the [public entrypoint](references/contracts.md#4-runtime-verifier). Property-test conservation across components for quotas and ledgers.

Before parallel writes, land a separate Contract & Guard Pre-Commit on `main` aligning shared schemas, ports, guard allowlists, and fixtures. Branch every slice from that commit.

## Phase 1: Build and Characterization
Assign [writers](references/contracts.md#1-implementer-refactorer-specialist-and-scout) isolated worktrees (`isolation: "worktree"`), including callers and Characterization checks. Give tightly coupled algorithms to a Specialist. [Integrate](#two-tier-gates-and-closeout) serially and atomically. Keep failed worktrees for diagnosis. Record the passing baseline and pre-refactoring SHA.

## Phase 2: Behavior-Preserving Refactoring
1. Dispatch a [Structural Reviewer](references/contracts.md#2-structural-reviewer) in `REVIEW` mode. For large or cross-domain diffs, parallelize `COUPLING_LENS` and `ENTROPY_LENS` and deduplicate findings.
2. Assign independent items to Refactorers in separate worktrees. Integrate each and recheck the baseline. Separate functional fixes.
3. Compare revisions, require tier1, and check removed symbols with `git grep`. Fix failures first.
4. Skip structural `VERIFY` only for net LOC < 0, <= 15 changed files, and zero added files or ports. Otherwise dispatch `VERIFY`.
5. Return `RESIDUAL` items to the Refactorer for at most two rounds. Escalate unresolved items.

## Phase 3: Frozen Verification and Circuit Breaker
Freeze the SHA each round. Confirm `tier1 exit=0` synchronously and wait for all gates before dispatching the [Static Verifier](references/contracts.md#3-static-verifier) and [Runtime Verifier](references/contracts.md#4-runtime-verifier) in parallel. Read static findings only through [triage.py](scripts/triage.py).

```sh
python3 -B "$SCRIPTS/triage.py" "$RUN_DIR/static-r<n>.md" --expect-sha "<sha>" --node-id "<id>" --run-dir "$RUN_DIR"
```

- Require a valid report for that SHA. Inspect `VERDICT: APPROVE | REQUEST_CHANGES`, `TRIAGED: ...`, and any `HIGH_P1_TRIAGE:`. Try to falsify each retained P0 and flagged P1. Record exclusion evidence or risk boundaries. Combine confirmed static and runtime defects in one fix wave.
- Never record `RUNTIME_VERDICT: FAIL_DEFECT` as `PASS` without an explicit `ACCEPT_RISK` or `CONTRACT_AMEND` disposition.
- Complete frozen verification before launching heavy or irreversible production or benchmark runs.
- Limit Single-Loop verification to Round 1 and Round 2. Recheck closure and direct regressions. Repeat Phase 2 on fixes only where interfaces or structure expand.
- Trip the Double-Loop Circuit Breaker after two consecutive failed rounds or two failed fixes under one premise. Trip early if a Round 1 P0 invalidates conservation, a state machine, or entrypoint equivalence. Consult the [Premise Advisor](references/contracts.md#6-premise-advisor) before further fixes. Allow at most Round 3 after consultation. On failure, stop and report unresolved premises.

## Extension Agents
Load matching contracts on demand at baseline or after Phase 3. Follow their iteration and closeout rules.

| Extension Agent | Activation surface | Contract |
| --- | --- | --- |
| Human Simulator | CLI, TUI, web, onboarding, or configuration | [human_simulator.md](extensions/human_simulator.md) |

## Two-Tier Gates and Closeout
From the main checkout, use [worktree.py](scripts/worktree.py) for each integration with synchronous tier1 (fast static and contract checks). Honor repository commit gates. Run the full suite once per final frozen SHA and supply `VERIFIED_BASELINE_GATES` to acceptance roles. Delegate long-running deployment and polling. Retain reports. Use `worktree.py discard --worktree "<wt>"` for disposable probe and adversarial worktrees before ending every track with `clean`. Require `CLEAN: worktrees=1 ephemeral_branches=0 clean_tree=true`.

```sh
python3 -B "$SCRIPTS/worktree.py" integrate --worktree "<wt>" --node-id "<id>" --owned "<slice>" --check-cmd "<tier1-gate-cmd>" --log-file "$TMPDIR/<slice>.log" --run-dir "$RUN_DIR"
python3 -B "$SCRIPTS/worktree.py" discard --worktree "<wt>"
python3 -B "$SCRIPTS/worktree.py" clean --run-dir "$RUN_DIR"
```

## Model Routing Matrix
Call `orchestrator_capabilities` once per thread before `delegate_task`. Reuse across compaction and recheck after dispatch errors. Set `clientRequestId: "<task-slug>-<role>-r<n>"` including parallel slice or lens IDs. Specify `target.providerInstanceId`, `target.model`, and `target.options` explicitly.

| Role | Target |
| --- | --- |
| Coordinator | `antigravity` / `gemini-4-neon` (`thought_level: "high"`) |
| Scout | `antigravity` / `gemini-helium` (`thought_level: "medium"`) |
| Implementer, Refactorer | `codex` / `gpt-6.3-astra` (`reasoningEffort: "medium"`) |
| Specialist, Static Verifier, Runtime Verifier, Reviewer | `codex` / `gpt-6.3-astra` (`reasoningEffort: "high"`) |
| Structural Reviewer | `antigravity` / `gemini-4-neon` (`thought_level: "xhigh"`) |
| Premise Advisor | `antigravity` / `claude-opus-5-5` (`thought_level: "high"`) |

Resolve each model using explicit target-repository `AGENTS.md` or active session role overrides first, then run [profile.py](scripts/profile.py) via `python3 -B "$SCRIPTS/profile.py" --model "<model>"`.
Apply the Coordinator's own profile at Phase 0. Inline non-empty calibration into `delegate_task.task`. Continue without calibration for unprofiled overrides.

Fail closed for every target, including extensions. Never silently substitute. Retry transient dispatch errors once on the identical target. Escalate a failed retry. Stop immediately and escalate if a provider or model is unavailable or quota is exhausted.

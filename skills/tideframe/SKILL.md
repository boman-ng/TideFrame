---
name: tideframe
description: Coordinate multi-agent software engineering. Partition work by scope and risk, integrate isolated changes, verify structure and behavior independently, and challenge assumptions after repeated failures.
---

# TideFrame Coordination

Apply the [engineering axioms](references/engineering_axioms.md) to design decisions. Dispatch each role with the [common rules](references/prompt_contracts.md#0-common-rules) and its role contract. The Coordinator scopes work, assigns slices, integrates changes, challenges findings, and adjudicates disputes. Check repository facts directly before asking the human. Treat casual phrasing as a lossy sample of intent—answer the underlying need, target the defect class, and challenge flawed premises before dispatching worktrees. Delegate features to isolated worktrees. Never implement and approve a feature in the coordinating context.

Start each review, verification, validation, and consultation in a fresh context. Supply only verified objectives, diffs, evidence, and constraints. Omit the author's judgments. Share the checkout by default for read-only work. When asked to review execution trajectories or evolve this skill, load [RSI.md](references/RSI.md) on demand.

## Track Selection

Inspect `git diff --stat`, module coupling, and failure impact. Route high-risk work to Decoupled first. Reassess when scope changes.

1. **Coordinator Inline Glue**. Wire a single known connection between waves in at most 1 file and 15 LOC. Exclude features, cross-file edits, and Phase 2 `RESIDUAL` items. Wait for the repository's fast static and contract gate (`tier1`) to exit with code 0 before downstream dispatch.
2. **Direct Track**. For localized, low-risk work in at most 10 files, assign one cohesive slice to one Implementer in a worktree. Integrate via script, then obtain independent acceptance from one [Combined Reviewer](references/prompt_contracts.md#5-combined-reviewer).
3. **Parallel-Sweep Track**. Partition broad, behavior-preserving mechanical changes such as comment, test, or documentation cleanup and syntax migrations. Run identically configured Implementers in parallel worktrees. Integrate serially, run the full gate once as Coordinator, then assign one Combined Reviewer. Skip Phases 2 and 3.
4. **Decoupled Track**. Follow all phases below for cross-module behavior, concurrency, state machines, schema changes, runtime upgrades, and other tightly coupled work.

## Phase 0 · Scoping and Contract Pre-Commit

For every track, choose a descriptive task slug and initialize a private directory before dispatch. Pass absolute paths to every role. Set `SCRIPTS` to this skill's `scripts` directory.

```sh
export RUN_DIR="${XDG_RUNTIME_DIR:-/tmp/tideframe-$(id -u)}/<task-slug>"
export TMPDIR="$RUN_DIR/scratch"
install -d -m 0700 "$RUN_DIR" "$TMPDIR"
```

### Voyage Log

Initialize the [Voyage Log](scripts/voyage_log.py) in Phase 0 for Parallel-Sweep and Decoupled, and on retry or escalation for Direct. Link `.agent/voyages/latest.html` at phase transitions and in the closing reply. Do not render HTML unsolicited in chat or the sidebar.

```sh
python3 -B "$SCRIPTS/voyage_log.py" init --run-dir "$RUN_DIR" --title "<title>" --track "<track>" --scope "<scope>"
```

Before each wave, register nodes and causal edges with `voyage_log.py node --id <id> --status running --parents <comma-separated-ids>` or `batch --spec -`. Supply a JSON `nodes` array and optional `edges` array with `from`, `to`, `kind`, and `label`. Mark fixes as `causal_fix` and changes of premise as `double_loop`. Close read-only reviews, verification, validation, and consultations with a status, a two- or three-line causal verdict, and an evidence rung. Integration and static filtering populate their nodes automatically. Finish with `assert-clean` and retain the latest 20 logs in FIFO order.

### Scope and Shared Contracts

Record one to three lines per item.

1. Identify redundant paths, state, and compensating logic to remove.
2. Apply Near-Decomposability. Use `git grep` to locate callers, guards, and allowlists. Map affected components and shared write targets.
3. Identify reusable dependencies and authoritative definitions. Provide `REUSE_FIRST` paths.
4. List YAGNI exclusions and immutable provenance records. Protect historical snapshots and raw evidence from edits.
5. Design a Cross-Layer Composition Probe through the real execution path. For quotas and ledgers, also property-test conservation of totals across components.

Before parallel work, land a separate Contract & Guard Pre-Commit on `main`. Align shared DTOs, port signatures, event or interface schemas, guard allowlists, and fixtures. Branch every slice from that commit.

## Phase 1 · Build and Characterization

Assign each independent writer `isolation: "worktree"`. Include callers and Characterization checks in each slice. Assign tightly coupled algorithms to a Specialist. Integrate slices serially and atomically. Record the passing behavioral baseline and pre-refactoring SHA. Retain failed worktrees for diagnosis. Never bypass a gate.

## Phase 2 · Behavior-Preserving Refactoring

1. Assign one [Structural Reviewer](references/prompt_contracts.md#2-structural-reviewer) in `REVIEW` mode. For large or cross-domain diffs, run `COUPLING_LENS` and `ENTROPY_LENS` in parallel and deduplicate their reports.
2. Assign independent changes to Refactoring Implementers in separate worktrees. Integrate each slice and recheck the baseline. Handle functional defects separately.
3. Compare the pre- and post-refactoring revisions. Require tier1 to pass and use `git grep` to rule out stale references to removed symbols. Fix failures first.
4. Skip Structural `VERIFY` only when net LOC < 0, at most 15 files changed, and no files or ports were added. Dispatch `VERIFY` in every other case.
5. Return `RESIDUAL` items to the refactorer for at most two rounds. List and escalate unresolved items. Never mark them as passed.

## Phase 3 · Frozen Verification and Double-Loop Circuit Breaker

Freeze the post-refactoring SHA. Confirm `tier1 exit=0` synchronously and wait for all gates to finish before dispatching Phase 3 roles. Run the [Static Verifier](references/prompt_contracts.md#3-static-verifier) and [Empirical Validator](references/prompt_contracts.md#4-dual-mode-empirical-validator) in parallel on that SHA. Apply the validator's risk criteria for read-only or mandatory adversarial execution. Read only the static findings retained by [filter_p0_findings.py](scripts/filter_p0_findings.py).

```sh
python3 -B "$SCRIPTS/filter_p0_findings.py" "$RUN_DIR/static-r<n>.md" --expect-sha "<sha>"
```

- If report validation fails, obtain a valid report for the frozen SHA first. Attempt to falsify each retained P0 and each `HIGH_P1_TRIAGE` item. Record exclusion evidence or the risk boundary. Combine confirmed findings and empirical defects in one fix wave.
- If a first-round P0 invalidates a core conservation law, state machine, or equivalence across entrypoints, consult the [Double-Loop Advisor](references/prompt_contracts.md#6-double-loop-advisor) before the first fix.
- Limit single-loop work to two rounds. Recheck only closure and direct regressions. Two consecutive failed rounds or two failed fixes under the same premise trip the Double-Loop Circuit Breaker. Consult the advisor before further fixes.
- Apply Delta Refactoring only to changes that expand interfaces or structure. After consultation, allow at most one third verification round (R3). If it fails, report unresolved premises and stop.

## Extension Agents

Optional specialized capability agents live under `extensions/` and remain unloaded for work without their target surface (such as pure internal backend, library, or algorithmic tasks).
When a deliverable exposes a matching surface, load the extension contract on demand for baseline discovery or post-Phase-3 iteration, record every pass as a `Voyage Log` node, and follow the extension's iteration loop and closeout gate.

| Extension Agent | Activation Surface | Contract | Target |
| --- | --- | --- | --- |
| Human Simulator | CLI, TUI, Web, or onboarding/configuration flows | [human_simulator.md](extensions/human_simulator.md) | Astra high · `codex` / `gpt-6.3-astra` (`reasoningEffort: "high"`) |

## Two-Tier Gates and Closeout

Follow the [prompt contracts](references/prompt_contracts.md) for shared environments (§0), slice checks (§1), and structural review permissions (§2). Always honor repository commit requirements.

As Coordinator, use [integrate_and_gc.py](scripts/integrate_and_gc.py) in the main checkout to integrate each slice and run tier1 synchronously. Run the full suite once on the final frozen SHA. Pass the SHA, commands, and results to acceptance reviewers as `VERIFIED_BASELINE_GATES`.

Delegate remote deployment and long-running E2E polling. Limit summaries to 15 lines. Remove unmerged disposable probe worktrees and branches, retain reports, and end every track with the hygiene check.

```sh
python3 -B "$SCRIPTS/integrate_and_gc.py" integrate --worktree "<wt>" --owned "<slice>" --check-cmd "<tier1-gate-cmd>" --log-file "$TMPDIR/<slice>.log"
python3 -B "$SCRIPTS/integrate_and_gc.py" assert-clean --run-dir "$RUN_DIR"
```

## Model Routing Matrix

Call `orchestrator_capabilities` once per thread before the first `delegate_task`. Recheck only after a dispatch error. Reuse the result across `/compact`. Set `clientRequestId: "<task-slug>-<role>-r<n>"`. Include the slice or lens in parallel role IDs. Set `target.providerInstanceId`, `target.model`, and `target.options` explicitly for each role.

| Role | Target |
| --- | --- |
| Coordinator | Neon high · `antigravity` / `gemini-4-neon` (`thought_level: "high"`) |
| Scout | Helium high · `antigravity` / `gemini-helium` (`thought_level: "high"`) |
| Implementer, Refactoring Implementer | Astra medium · `codex` / `gpt-6.3-astra` (`reasoningEffort: "medium"`) |
| Specialist, Static Verifier, Empirical Validator, Combined Reviewer | Astra high · `codex` / `gpt-6.3-astra` (`reasoningEffort: "high"`) |
| Structural Reviewer | Carbon high · `antigravity` / `gemini-4-carbon` (`thought_level: "high"`) |
| Double-Loop Advisor | Opus high · `antigravity` / `claude-opus-5-5` (`thought_level: "high"`) |

Explicit role-model overrides in the target repository's `AGENTS.md` or the user's active-session instructions take precedence over this matrix and retain the same fail-closed routing rules.

Never silently substitute another model. Retry a transient transport or dispatch error at most once against the identical target. If the retry fails, stop and escalate to the user. If a provider or model is unavailable or its quota is exhausted, stop immediately and escalate to the user without retrying.

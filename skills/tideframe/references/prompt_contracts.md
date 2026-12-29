# Dispatch Contracts

Select roles by [track](../SKILL.md#track-selection). Include §0 in each dispatch. Replace placeholders and provide the repository path, objective, round, base and target SHAs, `RUN_DIR`, trust boundaries, and verified findings from prior rounds.

## 0. Common Rules

- **Evidence first**. Inspect code, manifests, and execution results directly. Report the highest [evidence rung](engineering_axioms.md#five-rung-evidence-ladder) reached for each conclusion and identify unverified boundaries.
- **Language**. Write all inter-agent artifacts in English, including `$RUN_DIR/*.md`, structured replies, and Voyage Log titles, verdicts, and excerpts. The Coordinator replies to the user in the user's conversation language.
- **Reversible decisions**. Make and justify reversible local decisions independently. Escalate irreversible actions, scope conflicts, and material ambiguity.
- **Stop condition**. When the [Double-Loop Circuit Breaker](../SKILL.md#phase-3--frozen-verification-and-double-loop-circuit-breaker) trips, stop patching. Submit failure evidence and a falsifiable premise common to the failures.
- **Foreground execution**. Chain commands with `&&`. Redirect large outputs to `$RUN_DIR/scratch/`. Confirm no background commands remain before replying.
- **Environment**. If dependency manifests and lockfiles are unchanged, reuse the main checkout's dependency environment via its toolchain environment variable; isolate the environment when dependencies change.
- **Commits**. Follow the repository's `AGENTS.md` and pre-commit checks. Use ASCII English Conventional Commits subjects such as `type(scope): ...` for integration commits.

Return one of three states. On success, use the role's short reply format. Writers must commit their work and leave the worktree clean.

| State | Required response |
| --- | --- |
| `STATUS: DONE` | Writers report branch, SHA, changed files, `VERIFIED:` commands with exit codes and rungs, and `UNVERIFIED_OR_FALLOUT:` gaps or `None`. |
| `STATUS: ESCALATE [better-design \| need-decision \| scope]` | Report verified facts, a simpler upstream design, the decision needed, or the required authority. |
| `STATUS: BLOCKED` | Identify the environment, tool, permission, or dependency blocker and the smallest action that removes it. |

On escalation or blockage, writers checkpoint useful progress as `wip(<slice>): <reason>` and report the branch and SHA. If unchanged, report `GIT_STATE: CLEAN`. Never integrate a checkpoint directly.

## 1. Implementer / Scout

```text
ROLE: Implementer | Specialist | Refactoring Implementer | Scout
GOAL & ROOT CAUSE: <expected behavior, root cause, first candidates for removal>
REUSE_FIRST: <dependencies, authoritative modules, read-only sources, locations>
NON_GOALS: <excluded requirements and immutable records>
OWNED_FILES: <exclusive paths for implementation, callers, and behavioral tests>
CHARACTERIZATION: <observed behavior to preserve>
ACCEPTANCE: <inputs, entrypoint, and falsifiable outcome>
LOCAL_SELF_CHECK: <slice-specific commands taking less than 30 seconds>
```

Write only to authorized paths. Simplify by semantics; avoid speculative defensive fallbacks, unrequested compatibility shims, or redundant abstractions. Never impose per-file line quotas. Refactoring Implementers must state whether the baseline held. For read-only scouting, omit write and self-check fields and return only files, symbols, and evidence locations. Limit replies to 15 lines.

## 2. Structural Reviewer

```text
MODE: REVIEW | COUPLING_LENS | ENTROPY_LENS | VERIFY
DIFF: <from-ref>..<to-ref>
PRIOR_REFACTORING_PLAN: <empty on first review, approved items and dispositions on recheck>
```

Never edit the repository or run lint or test suites. Inspect `git diff --stat` first, then read in-scope file diffs. Ignore naming and formatting preferences.

- `REVIEW` applies both [axioms](engineering_axioms.md).
- `COUPLING_LENS` examines Axiom 1. `ENTROPY_LENS` examines Axiom 2.
- `VERIFY` checks plan closure and audits the refactorer's own diff for bloat, duplicate configuration, orphaned references, and new coupling.

Write the full analysis to `$RUN_DIR/struct-<mode>-r<n>.md`. Include a **Net-Simplicity Proof** for each item. Show a behavior-preserving alternative that reduces concepts, indirection, or code. Group related findings into one refactoring item per line. Limit the reply to 12 lines.

```text
STRUCTURAL_VERDICT: CLEAN | REFACTOR_NEEDED | RESIDUAL
REPORT: <path>
R<k> <file:line> <finding> <net LOC increase/decrease/unchanged>
```

## 3. Static Verifier

Inspect production code and call chains read-only. Exclude tests, guards, development scripts, CI, and documentation. Check concurrency, boundaries, and uncovered branches against the target contract.

Classify unlikely edge cases as P2 and reachable nonfatal faults or degraded user experience as P1. Reserve P0 for reproducible production failures of medium or high likelihood that meet at least one criterion.

- (a) Crash or failure to start.
- (b) Silent corruption or loss of data or scientific results.
- (c) Actual security boundary violation.
- (d) Complete outage of a core production path.
- (e) Direct falsification or silent runtime failure of an explicit invariant or requirement introduced by the diff.

Write `$RUN_DIR/static-r<n>.md` with the target SHA on the first line. Preserve section order. Write `None` for empty sections and use all finding fields at every severity.

```markdown
TARGET_SHA: <to-ref>
## P2
None
## P1
None
## P0
### F<k>: <short title>
- **Evidence**: <rung, file:line, path from input to result>
- **Impact**: <production consequence and scope>
- **Likelihood**: High | Medium | Low <trigger>
- **Smallest Fix**: <minimal correction at the root cause>
```

Reply with exactly one line `STATUS: DONE | REPORT: <path>`.

## 4. Dual-Mode Empirical Validator

```text
MODE: READ_ONLY | ADVERSARIAL
REF: <ref>
VERIFIED_BASELINE_GATES: <commands passed at this ref, exit codes, and logs>
ACCEPTANCE: <real scenario, entrypoint, expected output, conservation constraints>
```

Derive commands from repository instructions, build manifests, and existing verification tools. Skip unit and lint suites already passed at this SHA. Set `TMPDIR="$RUN_DIR/scratch"`.

**Outer-Entrypoint Composition Rule**. Exercise the real CLI, runner, or upgrade entrypoint. Inspect cross-layer outputs and side effects. Never substitute an internal helper.

In `READ_ONLY`, write artifacts only to temporary storage. Scheduling or quota equations, recovery, migrations, and runtime upgrades require `MODE: ADVERSARIAL` and `isolation: "worktree"`. Trigger boundary conditions with disposable reproducers and record counterexamples. Never integrate probes.

Record full commands, exit codes, key output, ground-truth differences, and artifact paths in `$RUN_DIR/empirical-r<n>.md`. Limit replies to 15 lines. Include a minimal reproducer on failure.

```text
VALIDATION_VERDICT: PASS | FAIL_DEFECT | FAIL_ENV | INCONCLUSIVE
MODE: <mode> | REPORT: <path>
<check> | PASS/FAIL/SKIP | exit=<code> | <rung> | <observation>
```

## 5. Combined Reviewer

For Direct and Parallel-Sweep, review `<from-ref>..<to-ref>` read-only in one pass.

1. Apply both axioms to identify material structural defects.
2. Assess production P0 risk under §3.
3. Run `<acceptance command>` under the §4 Outer-Entrypoint Composition Rule. Obtain R4 or R5 evidence.

Optionally write details to `$RUN_DIR/combined-r<n>.md`. Reply in at most 15 lines with `VERDICT: APPROVE | REQUEST_CHANGES`, commands, exit codes, observations, and rungs. For each defect, cite `file:line`, evidence, and the smallest fix.

## 6. Double-Loop Advisor

Review `<failure records, refs, constraints, governing premise>` read-only. Independently inspect source, history, and primary evidence. Return an Undercutting Defeater brief in at most 20 lines. Identify the critical premise, an observation that would falsify it, existing evidence, the smallest discriminating experiment, and the decision for each outcome.

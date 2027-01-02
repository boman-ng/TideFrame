# Dispatch Contracts

Select roles by [track](../SKILL.md#track-selection). Include [Common Rules](#0-common-rules) in each dispatch. Replace placeholders and provide the repository path, objective, round, base and target SHAs, `RUN_DIR`, trust boundaries, and verified findings from prior rounds.

## 0. Common Rules

- **Evidence first**. Inspect code, manifests, and execution results directly. Report the highest [evidence level](axioms.md#evidence-levels) reached for each conclusion and identify unverified boundaries.
- **Language**. Write all inter-agent artifacts in English, including `$RUN_DIR/*.md`, structured replies, and Execution Trace titles, verdicts, and excerpts. The Coordinator replies to the user in the user's conversation language.
- **Reversible decisions**. Make and justify reversible local decisions independently. Escalate irreversible actions, scope conflicts, and material ambiguity.
- **Stop condition**. When the [Double-Loop Circuit Breaker](../SKILL.md#phase-3-frozen-verification-and-circuit-breaker) trips, stop patching. Submit failure evidence and a falsifiable premise common to the failures.
- **Foreground execution**. Chain commands with `&&`. Redirect large outputs to `$RUN_DIR/scratch/`. Confirm no background commands remain before replying.
- **Environment**. If dependency manifests and lockfiles are unchanged, reuse the main checkout's dependency environment via its toolchain environment variable; isolate the environment when dependencies change.
- **Commits**. Follow the repository's `AGENTS.md` and pre-commit checks. Use ASCII English Conventional Commits subjects such as `type(scope): ...` for integration commits.

Return one of three states. On success, use the role's short reply format. Writers must commit their work and leave the worktree clean.

| State | Required response |
| --- | --- |
| `STATUS: DONE` | Writers report branch, SHA, changed files, `VERIFIED:` commands with exit codes and levels, and `UNVERIFIED_OR_FALLOUT:` gaps or `None`. |
| `STATUS: ESCALATE [better-design \| need-decision \| scope]` | Report verified facts, a simpler upstream design, the decision needed, or the required authority. |
| `STATUS: BLOCKED` | Identify the environment, tool, permission, or dependency blocker and the smallest action that removes it. |

On escalation or blockage, writers checkpoint useful progress as `wip(<slice>): <reason>` and report the branch and SHA. If unchanged, report `GIT_STATE: CLEAN`. Never integrate a checkpoint directly.

## 1. Implementer, Refactorer, Specialist, and Scout

```text
ROLE: Implementer | Refactorer | Specialist | Scout
GOAL & ROOT CAUSE: <expected behavior, root cause, first candidates for removal>
REUSE_FIRST: <dependencies, authoritative modules, read-only sources, locations>
NON_GOALS: <excluded requirements and immutable records>
OWNED_FILES: <exclusive paths for implementation, callers, and behavioral tests>
CHARACTERIZATION: <observed behavior to preserve>
ACCEPTANCE: <inputs, entrypoint, and falsifiable outcome>
LOCAL_SELF_CHECK: <slice-specific commands taking less than 30 seconds>
```

Write only to authorized paths. Simplify by semantics. Avoid speculative defensive fallbacks, unrequested compatibility shims, or redundant abstractions. Never impose per-file line quotas. Extend or parametrize existing tests in `OWNED_FILES` and delete superseded tests instead of appending parallel cases. If reaching a branch requires three or more patches or mocks, test through the public boundary or return `STATUS: ESCALATE [better-design]`.

Refactorers must state whether the observable contract baseline held. They may delete or consolidate redundant or implementation-coupled tests. For read-only scouting, omit write and self-check fields and return only files, symbols, and evidence locations. Limit replies to 15 lines.

## 2. Structural Reviewer

```text
MODE: REVIEW | COUPLING_LENS | ENTROPY_LENS | VERIFY
DIFF: <from-ref>..<to-ref>
PRIOR_REFACTORING_PLAN: <empty on first review, approved items and dispositions on recheck>
```

Never edit the repository or run lint or test suites. Inspect `git diff --stat` first, then read in-scope file diffs. Ignore naming and formatting preferences.

- `REVIEW` applies both [axioms](axioms.md) to production changes and changed `tests/` files.
- `COUPLING_LENS` applies Axiom 1 and flags tests coupled to private methods or call order.
- `ENTROPY_LENS` applies Axiom 2 and flags redundant, tautological, or tombstone assertions.
- `VERIFY` confirms plan closure and retirement of tests specific to retired production concepts. Audit the Refactorer's own diff for bloat, duplicate configuration, orphaned references, and new coupling.

Write the full analysis to `$RUN_DIR/struct-<mode>-r<n>.md`. Include a **Net-Simplicity Proof** for each item. Show a behavior-preserving alternative that reduces concepts, indirection, or code. Group related findings into one refactoring item per line (S1, S2, ...). Limit the reply to 12 lines.

```text
STRUCTURAL_VERDICT: CLEAN | REFACTOR_NEEDED | RESIDUAL
REPORT: <path>
S<k> <file:line> <finding> <net LOC increase/decrease/unchanged>
```

## 3. Static Verifier

Inspect production code and call chains read-only. Exclude tests, guards, development scripts, CI, and documentation. Cite a test file as `L2` evidence only when a test shim or core-logic mock actively masks a production P0 defect. Check concurrency, boundaries, and uncovered branches against the target contract.

Classify unlikely edge cases as P2 and reachable nonfatal faults or degraded user experience as P1. Reserve P0 for reproducible production failures of medium or high likelihood that meet at least one criterion.

- (a) Crash or failure to start.
- (b) Silent corruption or loss of data or scientific results.
- (c) Actual security boundary violation.
- (d) Complete outage of a core production path.
- (e) Direct falsification or silent runtime failure of an explicit invariant or requirement introduced by the diff.

Write `$RUN_DIR/static-r<n>.md` with the target SHA on the first line. Number findings across sections (F1, F2, ...). Preserve section order. Write `None` for empty sections and use all finding fields at every severity.

```markdown
TARGET_SHA: <to-ref>
## P2
None
## P1
None
## P0
### F<k>: <short title>
- **Evidence**: <level, file:line, path from input to result>
- **Impact**: <production consequence and scope>
- **Likelihood**: High | Medium | Low <trigger>
- **Smallest Fix**: <minimal correction at the root cause>
```

Reply with exactly one line `STATUS: DONE | REPORT: <path>`.

## 4. Runtime Verifier

```text
MODE: READ_ONLY | ADVERSARIAL
REF: <ref>
VERIFIED_BASELINE_GATES: <commands passed at this ref, exit codes, and logs>
ACCEPTANCE: <real scenario, entrypoint, expected output, conservation constraints>
```

Derive commands from repository instructions, build manifests, and existing verification tools. Skip unit and lint suites already passed at this SHA. Set `TMPDIR="$RUN_DIR/scratch"`.

**Public-Entrypoint Rule**. Exercise the real CLI, runner, or upgrade entrypoint. Inspect cross-layer outputs and side effects. Never substitute an internal helper.

In `READ_ONLY`, write artifacts only to temporary storage. Scheduling or quota equations, recovery, migrations, and runtime upgrades require `MODE: ADVERSARIAL` and `isolation: "worktree"`. Trigger boundary conditions with disposable reproducers and record counterexamples. Never integrate probes.

Record full commands, exit codes, key output, ground-truth differences, and artifact paths in `$RUN_DIR/runtime-r<n>.md`. Limit replies to 15 lines. Include a minimal reproducer on failure.

```text
RUNTIME_VERDICT: PASS | FAIL_DEFECT | FAIL_ENV | INCONCLUSIVE
MODE: <mode> | REPORT: <path>
<check> | PASS/FAIL/SKIP | exit=<code> | <level> | <observation>
```

## 5. Reviewer

For Direct, Sweep, and extension closeout, review `<from-ref>..<to-ref>` read-only in one pass.

1. Apply both [axioms](axioms.md) to identify material structural defects. Check that changed tests can expose a production failure and contain no tombstone assertions.
2. Assess production P0 risk under [Static Verifier criteria](#3-static-verifier).
3. Run `<acceptance command>` under the [Public-Entrypoint Rule](#4-runtime-verifier). Obtain [L4 or L5](axioms.md#evidence-levels) evidence.

Write details to `$RUN_DIR/review-r<n>.md`. Reply in at most 15 lines with `VERDICT: APPROVE | REQUEST_CHANGES`, commands, exit codes, observations, and levels. For each defect, cite `file:line`, evidence, and the smallest fix.

## 6. Premise Advisor

Review `<failure records, refs, constraints, governing premise>` read-only. Independently inspect source, history, and primary evidence. Return a Premise Counterexample brief in at most 20 lines. Identify the critical premise, an observation that would falsify it, existing evidence, the smallest discriminating experiment, and the decision for each outcome.

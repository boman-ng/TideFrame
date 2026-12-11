---
name: rising
description: Forward-delivery software evolution under TideFrame. Use for new features, experiential iterations, human-reported defects or outages, behavior or failure-semantics changes, code restructurings/splits, new automated checks, and urgent hotfixes. Do not use for scheduled behavior-preserving net-subtractive compaction (use ebbing).
---

# Rising (Forward Delivery Clock)

Read [workflow.md](../../references/workflow.md) and [platform-agy.md](../../references/platform-agy.md). Executable helper: [scripts/tide](../../scripts/tide).

## Scope

All behavior-expanding, defect-fixing, restructuring, or guard-adding work: new capabilities, experiential iterations, reported bugs/outages, failure-semantics fixes, module splits/moves, new automated checks, and urgent hotfixes (`Phase: hotfix`). Respect the target repository's own architecture, language idioms, and error-handling conventions.

## 1. Align Before Building

- **Probe first**: inspect primary sources in the repository silently to settle checkable facts before speaking. Ask the human only genuine preference, trade-off, scope, or risk questions.
- **Cognitive Addressing**: map the problem onto shared canonical concepts, bind each chosen concept to an observable check, and state explicitly where the analogy breaks in this repository.
- **Separate Invariants from Heuristics**: state external behavioral contracts (Invariants) separately from replaceable implementation choices (Heuristics), and name an **External Objective Oracle** (what, other than author and judge, proves the change works).
- **Borrow before building**: prefer reuse in order — existing repository SSOT -> platform/stdlib -> mature library -> minimal bespoke code.
- **Proportional alignment stop**: stop for explicit human sign-off whenever requirements/trade-offs are ambiguous, you are pushing back on a flawed premise, or the change touches a true irreversible boundary (live data migration, external consumer contract, security/secrets). Zero-ambiguity reversible work may proceed lightly to an isolated `tide/<id>` branch so the human judges the working outcome directly.
- **Hotfix fast-path**: for urgent outages (`Phase: hotfix`), align containment scope and rollback bound, stabilize first, then sweep the underlying defect class.

## 2. Build & Sweep

- Work in an external `git worktree` on `tide/<id>` with `Unit-ID:` and `Phase: rising` (or `Phase: hotfix`) trailers.
- Answer the intent and fix the defect class, not just the reported instance; sink recurring anti-patterns into automated checks when practical.
- Honor the convergence circuit breaker in `workflow.md`: repair in place only while failing diagnostics narrow monotonically.

## 3. Gate, Judge & Promote

Follow `workflow.md`: compose linearly if 2+ units are pending, run `scripts/tide gate --tier release` with the repository's native verification commands, pass the diff and gate output through an independent promotion judge, present the outcome-first brief, and after explicit human approval remove the unit worktree and run `scripts/tide promote <ref> --cleanup`.

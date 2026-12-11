---
name: ebbing
description: Scheduled, behavior-preserving net-subtractive compaction under TideFrame. Use to delete dead or shallow code, redundant wrappers, duplicate reimplementations, brittle non-behavioral tests, obsolete prose/comments, and import cycles verified by scripts/tide delta. Do not use for new features, defects, failure-semantics changes, or pure file splits/moves (use rising).
---

# Ebbing (Subtraction Clock)

Read [workflow.md](../../references/workflow.md) and [platform-agy.md](../../references/platform-agy.md). Executable helper: [scripts/tide](../../scripts/tide).

## Scope & Hard Boundary

`ebbing` is strictly **behavior-preserving subtraction**.

- **Where to look**: dead or shallow wrappers, speculative abstractions, import cycles, redundant internal checks/type escapes, duplicate reimplementations of repo/stdlib/library primitives, brittle non-behavioral tests, and obsolete rules/comments.
- **Out of scope (route to `rising`)**: pure file moves/splits that do not reduce code, runtime failure-semantics or timeout/cutoff changes (changing observable behavior under failure), and new features. If a scan uncovers a latent runtime bug or failure-semantics flaw, report it as a read-only `rising` candidate instead of mutating behavior inside `ebbing`.

## 1. Target & Pre-Register Inventory

- Anchor discovery on Git churn hotspots since the last release or `ebbing` wave, or use the human's targeted scope.
- Before proposing any deletion, verify dynamic, reflective, or config-driven callers so removals are safe.
- Pre-register concrete, machine-countable target inventories (`label=regex[::glob]` for `scripts/tide delta --expect-decrease`) so before/after reduction is computed rather than narrated.
- Stop for human alignment whenever deletion scope, contract boundaries, or an exceptional `--allow-growth` override needs approval.

## 2. Subtract in Isolation

- Work in an external `git worktree` on `tide/<id>` with `Unit-ID:` and `Phase: ebbing` trailers.
- Characterization tests are allowed before touching weakly covered paths, but their lines must be paid for inside the same unit's net-negative diff.
- Delete or reshape a test only when it is not behavioral (`workflow.md`) or its coverage is shown duplicated; itemize each in the brief.
- New L0/automated structural guards default to `rising`; they may land inside `ebbing` only if paid for within the same net-negative diff.

## 3. Computed Delta, Judge & Promote

- Run `scripts/tide delta --base main` (with every pre-registered `--expect-decrease` inventory).
- **Default acceptance (sign condition, not an arbitrary budget)**:
  - With pre-registered inventories: **`net diff <= 0` (tests included; lockfiles excluded) AND every registered inventory strictly decreases**.
  - Pure deletion units (no inventory): **`net diff < 0`**.
  - Moving or splitting code never passes as subtraction. Any `--allow-growth` exception must be granted per unit by the human, never self-granted. Discard zero-gain cosmetic diffs instead of promoting.
- Finish via `workflow.md`: run `scripts/tide gate --tier release`, run the independent promotion judge on the diff + `tide delta` + `tide gate` outputs, present the outcome-first brief (including exact before/after LOC and inventory deltas), and after explicit human approval remove the unit worktree and run `scripts/tide promote <ref> --cleanup`.

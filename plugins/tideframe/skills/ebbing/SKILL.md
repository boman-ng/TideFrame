---
name: ebbing
description: >-
  Cold-zone structural compaction and negative-entropy refactoring under
  TideFrame. Use when removing dead symbols or retired compatibility shims,
  diagonalizing module dependency cycles, consolidating redundant internal
  validation at hexagonal boundaries, sinking recurring defect patterns into L0
  static guards (and deleting superseded prose reminders), or running
  idle/headless cold-zone entropy reduction onto refs/heads/tide/ebbing/*. Do
  not use for new feature delivery or urgent hotfixes (use rising) or release
  promotion and branch lifecycle governance (use promote).
---

# TideFrame Ebbing — Cold-Zone Structural Compaction

Platform-agnostic specification for `Phase: ebbing` (`refs/heads/tide/ebbing/<id>`). Ebbing is an information-theoretic negative-entropy process — never cosmetic restyling or conflict-inducing background churn. Load shared references on demand (one hop deep):
- Domain I Cognitive Addressing engine (primary-source probing, Relational Skeleton, Semantic Pointers): [cognitive-addressing.md](../../references/cognitive-addressing.md)
- Cross-domain verification axioms (`Ablate ⊥ Harden`, Five-Rung Evidence Ladder, Reversibility tiers, Poka-Yoke): [verification-axioms.md](../../references/verification-axioms.md)
- Domain II synthesis micro-kernel & zero-trust signal contract: [synthesis-kernel.md](../../references/synthesis-kernel.md)
- Git channels, trailers & `L0`–`L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Union-of-Active-Refs Hot-Zone Exclusion (POSIX-Safe)

Diffing `main...preview` alone fails to protect in-flight units or intra-unit shards not yet composed into `preview` or temporarily skipped due to a conflict. Every Ebbing scan MUST compute the full active-ref union using explicit POSIX-safe prefixes (zero bash brace expansion) before selecting candidate files:

1. **Enumerate All Active In-Flight Refs (Including Shards & Preview)**:
   ```sh
   ACTIVE_REFS=$(git for-each-ref --format='%(refname)' \
     refs/heads/tide/rising/ \
     refs/heads/tide/ebbing/ \
     refs/heads/tide/hotfix/ \
     refs/heads/tide/shards/ \
     refs/remotes/origin/tide/rising/ \
     refs/remotes/origin/tide/ebbing/ \
     refs/remotes/origin/tide/hotfix/ \
     refs/remotes/origin/tide/shards/ \
     refs/heads/preview \
     refs/remotes/origin/preview)
   ```
2. **Compute Modified File Union ($H_0$)**:
   $$H_0 = \bigcup_{r \in \text{ACTIVE\_REFS}} \texttt{git diff --name-only main...}r$$
   ```sh
   HOT_SEEDS=$(
     for r in ${ACTIVE_REFS}; do
       git diff --name-only "main...${r}"
     done | sort -u
   )
   ```
3. **1-Hop Direct Import / Caller Neighborhood Expansion ($N_1(H_0)$)**:
   Expand $H_0$ by one hop across the static module import and symbol call graph (every file directly importing/calling symbols defined in $H_0$, plus modules directly imported by $H_0$ whose boundary signatures would shift) to form the **Excluded Hot Zone**:
   $$\text{ExcludedHotZone} = H_0 \cup N_1(H_0)$$
4. **Cold-Zone Confinement**:
   Restrict candidate generation and edits strictly to the complement:
   $$\text{ColdZone} = \text{TrackedSourceFiles}(\texttt{main}) \setminus \text{ExcludedHotZone}$$
   Re-assert $\Delta(\texttt{main...tide/ebbing/<id>}) \cap \text{ExcludedHotZone} = \emptyset$ inside `./scripts/gate l2 --phase ebbing` prior to unit emission. Any intersection immediately aborts and discards the Ebbing candidate so background compaction never collides with active Rising, Hotfix, or repair work.

---

## Step 2 — Characterization-First Safety, Four Monotonic Criteria & Approval Gate

Every `Phase: ebbing` unit (`refs/heads/tide/ebbing/<id>`) MUST satisfy two conjunctive predicates anchored by primary-source evidence ([cognitive-addressing.md](../../references/cognitive-addressing.md), [verification-axioms.md](../../references/verification-axioms.md)):

### Predicate A — Characterization-First Behavioral & Contract Equivalence
- **Characterization-First Compaction**: Before mutating any cold-zone module with weak or absent automated test coverage, add minimal behavioral characterization checks locking its observable external contract first (using real lightweight port doubles). Never refactor blind in an uncharacterized cold zone.
- Pass `./scripts/gate l0`, `./scripts/gate l1 --base main`, and `./scripts/gate l2 --phase ebbing` ([git-channels-and-gates.md](../../references/git-channels-and-gates.md)) with zero weakened/deleted behavioral assertions and 100% external public API/CLI/wire compatibility.

### Predicate B — Strict Monotonic Improvement on $\ge 1$ Structural Axis
At least one of the following four objective static metrics MUST strictly improve (and none may regress into new cycles or wider fan-out):

1. **Dead Symbol, Obsolete Feature-Flag & Compatibility-Shim Zeroing (Conservative Static/Dynamic Reachability)**:
   Eliminate exported symbols with zero reachable callers, retired feature flags, or completed migration compatibility shims, strictly reducing reachable AST/LOC surface area.
   - **Conservative Reachability Guard**: Verify both static references and dynamic dispatch surfaces (reflection, string-keyed registries, entrypoints, serialization hooks, CLI or extension loaders). Whenever reachability cannot be statically proved dead, **skip deletion** rather than breaking runtime-resolved callers.
2. **Dependency Matrix Diagonalization**:
   Break cross-layer reverse imports or circular module dependencies and strictly lower inter-module fan-out coupling in the Design Structure Matrix (DSM).
3. **Boundary Schema-Validation Consolidation**:
   Remove duplicate defensive parsing and redundant runtime schema checks along trusted internal call chains, consolidating runtime validation strictly at external hexagonal input ports.
4. **Recurring Defect Sinking into `L0` Static Guards (Structural Fix Deletes Prose)**:
   Extract recurring defect or human-correction patterns (observed across multiple fixes or `refs/heads/tide/quarantine/*` forensics) and encode them as compiler type constraints, structural architecture tests, or autofix-guided static linter rules so the entire defect class is physically blocked at `L0`.
   - **Structural Fix Deletes Prose**: Immediately after an `L0` static guard lands and passes, delete the redundant manual prose reminder from the target repository's agent rules or operational docs so prose stays lean and free of duplicate noise.

### Interactive vs. Scheduled Governance (Reversibility-Proportional)
- In interactive sessions, draft the Cold-Zone Ebbing Contract (excluded hot-zone summary, target cold-zone unit(s), measurable Predicate B axis, characterization plan, Reversibility tier, and executable `L0`–`L3` gates):
  - **One-Way Door** (cross-layer structural refactor, public symbol/schema surface changes, or new repository-wide `L0` guards): run one independent read-only blind audit before requesting approval.
  - **Two-Way Door** (localized single-module dead-code ablation or isolated boundary cleanup inside existing contracts): run fast inline control-plane verification across all four axes of [verification-axioms.md](../../references/verification-axioms.md).
  **STOP** for explicit human authorization before creating worktrees or mutating code.
- In pre-authorized unattended/headless sandbox schedules (see the active host adapter), proceed directly inside an isolated external worktree while remaining strictly `local-only` and fail-closed.

---

## Step 3 — Synthesis, Zero-Gain Discard Closure & Local Preview

1. Execute approved `refs/heads/tide/ebbing/<id>` unit(s) via [synthesis-kernel.md](../../references/synthesis-kernel.md) and the active host adapter, closing `L0 -> L1 -> L2 --phase ebbing` with Coordinator-defined objective signals and zero-trust verification (checking zero unauthorized assertion weakening).
2. **Zero-Gain Discard Closure**: Pure formatting churn, subjective identifier renames, hot-zone intersections, unprovable dynamic-symbol deletions, or speculative wrapper abstractions that fail Predicate A or fail to demonstrate strict monotonic gain under Predicate B MUST be discarded without committing: reclaim the external worktree (`git worktree remove --force`) and delete `refs/heads/tide/ebbing/<id>` so `preview` and `main` remain untouched.
3. On verified monotonic gain, emit clean Commit Trailers (`Phase: ebbing`), close local Domain III (`refs/heads/preview` + out-of-tree `dist/preview-manifest.json` + `<TREE_SHA>` `L3` attestation), and present the verified compaction proof for `promote` adjudication (`local-only` default).

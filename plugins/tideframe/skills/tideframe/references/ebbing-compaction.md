# Ebbing Compaction Engine (Cold-Zone Entropy Reduction)

Platform-agnostic specification for `Phase: ebbing` structural compaction units routed by [SKILL.md](../SKILL.md) Domains I, II, and IV. Ebbing is an information-theoretic negative-entropy process — never cosmetic restyling or conflict-inducing background churn.

---

## 1. Union-of-Active-Topics Hot-Zone Exclusion

Diffing `main...preview` alone fails to protect in-flight `topic/<k>` branches that have not yet been composed into `preview` or were temporarily skipped by `preview` due to a merge/build conflict while under active repair. Every Ebbing scan MUST compute the full active-ref union before selecting candidate files:

1. **Enumerate All Active In-Flight Refs**:
   Query every local and remote topic ref (plus `preview` when present) via `git for-each-ref`:
   ```bash
   ACTIVE_REFS=$(git for-each-ref --format='%(refname)' \
     refs/heads/topic/ \
     refs/remotes/origin/topic/ \
     refs/heads/preview \
     refs/remotes/origin/preview)
   ```
2. **Compute Modified File Union ($H_0$)**:
   Union all files changed across every active ref relative to `main`:
   $$H_0 = \bigcup_{r \in \text{ACTIVE\_REFS}} \texttt{git diff --name-only main...}r$$
   ```bash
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
   Re-assert $\Delta(\texttt{main...topic/ebbing-<id>}) \cap \text{ExcludedHotZone} = \emptyset$ inside `./scripts/gate l2 --phase ebbing` prior to unit emission. Any intersection immediately aborts and discards the Ebbing candidate so background compaction never collides with active Rising or repair work.

---

## 2. Four Monotonic Compaction Criteria

Every `Phase: ebbing` unit (`refs/heads/topic/ebbing-<id>`) MUST satisfy two conjunctive predicates:

### Predicate A — 100% Behavioral & Contract Equivalence

- Pass `./scripts/gate l0`, `./scripts/gate l1 --base main`, and `./scripts/gate l2 --phase ebbing` ([git-channels-and-gates.md](./git-channels-and-gates.md)) with zero weakened/deleted behavioral assertions and 100% external public API/CLI/wire compatibility.

### Predicate B — Strict Monotonic Improvement on $\ge 1$ Structural Axis

At least one of the following four objective static metrics MUST strictly improve (and none may regress into new cycles or wider fan-out):

1. **Dead Symbol, Obsolete Feature-Flag & Compatibility-Shim Zeroing**:
   Eliminate exported symbols with zero reachable callers, retired feature flags, or completed migration compatibility shims, strictly reducing reachable AST/LOC surface area.
2. **Dependency Matrix Diagonalization**:
   Break cross-layer reverse imports or circular module dependencies and strictly lower inter-module fan-out coupling in the Design Structure Matrix (DSM).
3. **Boundary Schema-Validation Consolidation**:
   Remove duplicate defensive parsing and redundant runtime schema checks along trusted internal call chains, consolidating runtime validation strictly at external hexagonal input ports.
4. **Recurring Defect Sinking into `L0` Static Guards**:
   Extract recurring defect or human-correction patterns (historical frequency $\ge 2$) from recent fixes or `quarantine/*` forensics and encode them as compiler type constraints, structural architecture tests, or autofix-guided static linter rules so the entire defect class is physically blocked at `L0`.

---

## 3. Zero-Gain Discard Closure

Pure formatting churn, subjective identifier renames, or speculative wrapper abstractions that fail Predicate A or fail to demonstrate strict monotonic gain under Predicate B MUST be discarded without committing: remove the external worktree (`git worktree remove --force`) and delete `refs/heads/topic/ebbing-<id>` so `preview` and `main` remain untouched.

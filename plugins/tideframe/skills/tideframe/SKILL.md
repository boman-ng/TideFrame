---
name: tideframe
description: >-
  Dual-phase AI-Native software evolution protocol pairing Rising capability
  expansion with Ebbing structural compaction across four event-decoupled
  domains, three-tier Git channels (main / preview / topic/*), L0-L4
  content-addressed tree-hash verification, and a compute-proportional
  synthesis micro-kernel.
---

# TideFrame Protocol

Platform-agnostic dual-phase software evolution kernel (`SKILL.md` / `AGENTS.md` open specification). Load references on demand:
- Git channels, tree-hash attestations & `L0`–`L4` gates: [git-channels-and-gates.md](./references/git-channels-and-gates.md)
- Cold-zone Ebbing Compaction engine: [ebbing-compaction.md](./references/ebbing-compaction.md)
- Active host runtime adapter (swap to port): [host-adapter](./references/platform-agy.md)

---

## 1. Four Event-Decoupled Domains

TideFrame decouples asynchronous engineering clocks through Stigmergy over Git refs and content-addressed `tree` attestations — zero external coordination databases:

| Domain | Clock & Trigger | Encapsulated Responsibility | Stigmergic Output |
| :--- | :--- | :--- | :--- |
| **Domain I: Intent & Routing** | Event-driven (human intent, preview feedback, or entropy telemetry) | Purify rigid **Invariants** from replaceable **Heuristics**; classify unit lifecycle (`rising`, `ebbing`, `hotfix`, in-flight `topic/<id>` update, `parked/<id>`, or discard); select execution topology. | Normalized unit contract & target `refs/heads/topic/<id>` route |
| **Domain II: Elastic Synthesis & Hot-Context Repair** | Seconds-to-minutes synchronous local loop | Shared isomorphic synthesis micro-kernel (`rising` \| `ebbing` \| `hotfix`): synthesize inside an external worktree and close `L0 -> L1 -> L2` in-place while context is hot. | Verified `refs/heads/topic/<id>` advance (or `refs/heads/quarantine/<id>` snapshot) |
| **Domain III: Fault-Isolating Preview & Batch Attestation** | Minutes-scale debounced ref-change pipeline | Declaratively recompose `refs/heads/preview` from `refs/heads/main` + active `topic/*` (isolating and skipping conflicting/broken topics); emit `Preview Artifact` + batch `L3` tree-hash attestation. | Live `Preview Artifact` (out-of-tree `dist/preview-manifest.json`) + `<TREE_SHA>` attestation |
| **Domain IV: Experiential Promotion & Ebbing Feedback** | Human experiential adjudication or idle maintenance window | Enforce `L4` promotion (`preview^{tree} == candidate^{tree}` zero-retest `--ff-only` or clean-sandbox subset `L3`) onto monotonic `refs/heads/main`; run hot-zone-excluding Ebbing scans when idle. | Monotonic `refs/heads/main` release + Cold-Zone Ebbing candidates |

---

## 2. Isomorphic Synthesis Micro-DAG (`rising` | `ebbing` | `hotfix`)

### Step 1 — Domain I Routing & Boundary Purification

1. **Separate Invariants from Heuristics**: Lock rigid external contracts, UX acceptance predicates, and security/performance bounds as **Invariants**; treat suggested internal file splits, patterns, or algorithms as replaceable **Heuristics** subject to simpler native designs.
2. **Inspect SSOTs Before Asking**: Read repository manifests, gate scripts, and empirical read-only probes first. When genuine intent ambiguity remains, ask **at most one** high-leverage clarifying question at a time with the `(Recommended)` option first.
3. **Classify Lifecycle Route**:
   - New capability or experiential iteration $\rightarrow$ `refs/heads/topic/<id>` (`Phase: rising`).
   - Cold-zone structural entropy reduction $\rightarrow$ `refs/heads/topic/ebbing-<id>` (`Phase: ebbing`; load [ebbing-compaction.md](./references/ebbing-compaction.md)).
   - Urgent production defect preemption $\rightarrow$ `refs/heads/topic/hotfix-<id>` (`Phase: hotfix`).
   - Suspend or retire unit $\rightarrow$ `git branch -m topic/<id> parked/<id>` or `git branch -D topic/<id>`, triggering `preview` recomposition ([git-channels-and-gates.md](./references/git-channels-and-gates.md)).
4. **Select Execution Topology**: Default to **cohesive single-context synthesis** ($O(1)$ zero communication loss) whenever changes target one subsystem or coupled call chain; escalate to **interface-first orthogonal sharding** (Step 3) only across $k \ge 2$ acyclic, file-disjoint modules.

### Step 2 — External Worktree Isolation, Re-Entry & Quarantine Closure

1. **External Worktree & Runtime Isolation**: Provision `<wt_dir>` **strictly outside `<main_repo>`** (sibling directory or system temp directory) so `<main_repo>` stays clean and free of nested-worktree scan pollution. Configure isolated virtual environments and build/test caches inside `<wt_dir>` so imports and artifacts never shadow `<main_repo>`.
2. **Idempotent Prune & Branch Re-Entry**: Run `git -C <main_repo> worktree prune`, then check `git -C <main_repo> show-ref --verify --quiet "refs/heads/topic/<id>"`:
   - **Existing `refs/heads/topic/<id>`** (in-flight refinement or crash re-entry): record `<pre_run_sha>` (`git -C <main_repo> rev-parse "refs/heads/topic/<id>"`) and check out `git -C <main_repo> worktree add "<wt_dir>" "topic/<id>"`.
   - **Brand-new `refs/heads/topic/<id>`**: record `<pre_run_sha>=""` and create from `main` via `git -C <main_repo> worktree add -b "topic/<id>" "<wt_dir>" main`.
3. **Bounded Hot-Context `L0 -> L1 -> L2` Loop**: Run `./scripts/gate l0` $\rightarrow$ `./scripts/gate l1 --base main` $\rightarrow$ `./scripts/gate l2 --phase <rising|ebbing|hotfix>` sequentially inside `<wt_dir>` (using native toolchain fallback discovery if `./scripts/gate` is absent; see [git-channels-and-gates.md](./references/git-channels-and-gates.md)). On failure, inject structured gate diagnostics directly into the active hot context and repair in place within a bounded retry budget (heuristic default: up to two repair attempts).
4. **Fail-Closed Quarantine & Topic Rewind**: On non-convergence after exhausting the repair budget:
   - Commit or snapshot the dirty diagnostic state onto `refs/heads/quarantine/<id>`.
   - **Prevent Domain III leakage**: rewind `refs/heads/topic/<id>` to `<pre_run_sha>` (`git -C <main_repo> update-ref "refs/heads/topic/<id>" "<pre_run_sha>"`), or delete `refs/heads/topic/<id>` (`git -C <main_repo> update-ref -d "refs/heads/topic/<id>"`) if brand-new (`<pre_run_sha>` empty).
   - Remove `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`) and report the `quarantine/<id>` ref and root-cause blockers.

### Step 3 — Interface-First Orthogonal Sharding

When Step 1 selects multi-module sharding across $k \ge 2$ acyclic orthogonal modules:
1. Author shared cross-module interfaces/types in `<wt_dir>` on `refs/heads/topic/<id>`, pass `./scripts/gate l0`, commit the contract anchor, and record `<interface_sha>`.
2. Dispatch disjoint module shards via the host runtime adapter in isolated external worktrees anchored at `<interface_sha>`, enforcing explicit per-shard owned-file whitelists, forbidden shared files, and isolated build caches.
3. Require each shard to verify scoped `L0`–`L1` and commit onto `refs/heads/topic/<id>-shard-<k>` before returning its commit SHA.
4. Merge verified shard commits onto `refs/heads/topic/<id>`, run unit-level `L0 -> L1 -> L2`, and idempotently delete all temporary `refs/heads/topic/<id>-shard-*` refs and shard worktrees on both convergence and `quarantine/<id>` rollback.

### Step 4 — Clean Unit Emission

1. Strip temporary debug probes, dead exploratory branches, and redundant explanatory comments.
2. Emit an atomic commit (or clean logical commit chain) on `refs/heads/topic/<id>` with standardized Commit Trailers:
   - `Unit-ID: <id>`
   - `Phase: rising | ebbing | hotfix`
   - `Local-Attestation: L0=ok L1=ok L2=ok`
3. Reclaim `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`). Keep delivery `local-only` unless the human explicitly authorizes remote push or `L4` promotion to `refs/heads/main`.

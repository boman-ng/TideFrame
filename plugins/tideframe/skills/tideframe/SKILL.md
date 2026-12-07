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
| **Domain I: Intent & Routing** | Event-driven (human intent, preview feedback, or entropy telemetry) | Purify rigid **Invariants** from replaceable **Heuristics**; decompose compound requests into orthogonal `topic/<id>` units (`rising`, `ebbing`, `hotfix`, in-flight update, `parked/<id>`, or discard); pass independent read-only pre-approval audit; wait for explicit human authorization. | Blind-audited Unit Routing & Invariants Contract (human-authorized) |
| **Domain II: Elastic Synthesis & Hot-Context Repair** | Synchronous local loop per approved unit | Shared isomorphic synthesis micro-kernel (`rising` \| `ebbing` \| `hotfix`): synthesize inside an external worktree and close `L0 -> L1 -> L2` in-place while diagnostics converge. | Verified `refs/heads/topic/<id>` advance (or `refs/heads/quarantine/<id>` snapshot) |
| **Domain III: Fault-Isolating Preview & Batch Attestation** | Post-Domain-II local closure or debounced ref-change pipeline | Declaratively recompose `refs/heads/preview` from `refs/heads/main` + active `topic/*` (isolating and skipping conflicting/broken topics); emit `Preview Artifact` + batch `L3` tree-hash attestation. | Live `Preview Artifact` (out-of-tree `dist/preview-manifest.json`) + `<TREE_SHA>` attestation |
| **Domain IV: Experiential Promotion & Ebbing Feedback** | Human experiential adjudication or idle maintenance window | Enforce `L4` promotion (`preview^{tree} == candidate^{tree}` zero-retest `--ff-only` or clean-sandbox subset `L3`) onto monotonic `refs/heads/main`; run hot-zone-excluding Ebbing scans when idle. | Monotonic `refs/heads/main` release + Cold-Zone Ebbing candidates |

---

## 2. Isomorphic Synthesis Micro-DAG (`rising` | `ebbing` | `hotfix`)

### Step 1 — Domain I Intent Alignment, Unit Decomposition & Hard Approval Gate

1. **Inspect SSOTs Before Asking**: Read repository manifests, gate scripts, and empirical read-only probes first. Walk through remaining genuine intent ambiguity **one decision at a time** (placing the recommended option first) across **as many rounds as needed** until zero unresolved ambiguity remains — never impose an arbitrary round cap.
2. **Separate Invariants from Heuristics**: Lock strictly external contracts, UX acceptance predicates, and security/performance envelopes as **Invariants**; exclude internal file layouts, helper names, or algorithm choices as replaceable **Heuristics** subject to simpler native designs.
3. **Decompose Compound Requests into Orthogonal Units**:
   - Do **not** collapse heterogeneous lifecycles or orthogonal domains from one prompt into a single monolithic branch. Split compound requests into independent `refs/heads/topic/<id>` units so Domain III preview isolation and Domain IV out-of-order `L4` promotion operate cleanly:
     - New capability or experiential iteration $\rightarrow$ `refs/heads/topic/<id>` (`Phase: rising`).
     - Cold-zone structural entropy reduction $\rightarrow$ `refs/heads/topic/ebbing-<id>` (`Phase: ebbing`; load [ebbing-compaction.md](./references/ebbing-compaction.md)).
     - Urgent production defect preemption $\rightarrow$ `refs/heads/topic/hotfix-<id>` (`Phase: hotfix`).
     - Suspend or retire unit $\rightarrow$ `git branch -m topic/<id> parked/<id>` or `git branch -D topic/<id>`, triggering `preview` recomposition ([git-channels-and-gates.md](./references/git-channels-and-gates.md)).
   - Select execution topology cleanly at two distinct levels:
     - **Across independent `topic/*` units**: Execute file-disjoint orthogonal units concurrently in separate external worktrees anchored at `main` via the host runtime adapter; serialize only topologically dependent units.
     - **Within one `topic/<id>` unit**: Default to cohesive single-context synthesis ($O(1)$ zero communication loss) for one subsystem or coupled call chain; escalate to interface-first orthogonal sharding (Step 3) only across $k \ge 2$ acyclic, file-disjoint modules inside that unit.
4. **Independent Read-Only Pre-Approval Blind Audit**: Before presenting the drafted **Unit Routing & Invariants Contract** to the human, run a single independent read-only audit verifying four predicates:
   - Zero internal Heuristics leaked into rigid Invariants.
   - No missed orthogonal `topic/*` decompositions across distinct lifecycles or domains.
   - Ablatable complexity, native library/wheel reuse, and missing regression/security boundaries checked.
   - Native `L0`–`L3` gate commands concretely bound and executable.
   Converge any blocking audit findings before handing the contract to the human. (Domain II and Domain III omit human-style PR/review ceremonies, relying on deterministic `L0`–`L3` machine gates and human experiential adjudication.)
5. **Hard Human Authorization Gate**: Present the blind-audited **Unit Routing & Invariants Contract** and **STOP** until the human explicitly authorizes execution. Answering an individual clarifying question NEVER implies authorization to run `git worktree add` or mutate code (exempt only when the human explicitly instructs direct execution without Domain I review).

### Step 2 — External Worktree Isolation, Re-Entry & Quarantine Closure

1. **External Worktree & Runtime Isolation**: Provision `<wt_dir>` **strictly outside `<main_repo>`** (sibling directory or system temp directory) so `<main_repo>` stays clean and free of nested-worktree scan pollution. Configure isolated virtual environments and build/test caches inside `<wt_dir>` so imports and artifacts never shadow `<main_repo>`.
2. **Idempotent Prune & Branch Re-Entry**: Run `git -C <main_repo> worktree prune`, then check `git -C <main_repo> show-ref --verify --quiet "refs/heads/topic/<id>"`:
   - **Existing `refs/heads/topic/<id>`** (in-flight refinement or crash re-entry): record `<pre_run_sha>` (`git -C <main_repo> rev-parse "refs/heads/topic/<id>"`) and check out `git -C <main_repo> worktree add "<wt_dir>" "topic/<id>"`.
   - **Brand-new `refs/heads/topic/<id>`**: record `<pre_run_sha>=""` and create from `main` via `git -C <main_repo> worktree add -b "topic/<id>" "<wt_dir>" main`.
3. **Convergence-Driven Hot-Context `L0 -> L1 -> L2` Loop**: Run `./scripts/gate l0` $\rightarrow$ `./scripts/gate l1 --base main` $\rightarrow$ `./scripts/gate l2 --phase <rising|ebbing|hotfix>` sequentially inside `<wt_dir>` (using native toolchain fallback discovery if `./scripts/gate` is absent; see [git-channels-and-gates.md](./references/git-channels-and-gates.md)). On failure, inject structured gate diagnostics directly into the active hot context and continue repairing in place **only while the failing diagnostic set monotonically narrows**. Immediately halt on stall (same or wider failing signature), oscillation, or unresolvable design conflict — never rely on arbitrary fixed retry counts.
4. **Fail-Closed Quarantine & Topic Rewind**: On non-convergence (stall, oscillation, or structural blocker):
   - Commit or snapshot the dirty diagnostic state onto `refs/heads/quarantine/<id>`.
   - **Prevent Domain III leakage**: rewind `refs/heads/topic/<id>` to `<pre_run_sha>` (`git -C <main_repo> update-ref "refs/heads/topic/<id>" "<pre_run_sha>"`), or delete `refs/heads/topic/<id>` (`git -C <main_repo> update-ref -d "refs/heads/topic/<id>"`) if brand-new (`<pre_run_sha>` empty).
   - Remove `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`) and report the `quarantine/<id>` ref and root-cause blockers.

### Step 3 — Interface-First Orthogonal Sharding (Within a Multi-Module Unit)

When Step 1 selects intra-unit sharding across $k \ge 2$ acyclic orthogonal modules inside one `refs/heads/topic/<id>`:
1. Author shared cross-module interfaces/types in `<wt_dir>` on `refs/heads/topic/<id>`, pass `./scripts/gate l0`, commit the contract anchor, and record `<interface_sha>`.
2. Dispatch disjoint module shards via the host runtime adapter in isolated external worktrees anchored at `<interface_sha>`, enforcing explicit per-shard owned-file whitelists, forbidden shared files, and isolated build caches.
3. Require each shard to verify scoped `L0`–`L1` and commit onto `refs/heads/topic/<id>-shard-<k>` before returning its commit SHA.
4. Merge verified shard commits onto `refs/heads/topic/<id>`, run unit-level `L0 -> L1 -> L2`, and idempotently delete all temporary `refs/heads/topic/<id>-shard-*` refs and shard worktrees on both convergence and `quarantine/<id>` rollback.

### Step 4 — Clean Unit Emission & Local Domain III Preview Closure

1. Strip temporary debug probes, dead exploratory branches, and redundant explanatory comments.
2. Emit an atomic commit (or clean logical commit chain) on `refs/heads/topic/<id>` with standardized Commit Trailers:
   - `Unit-ID: <id>`
   - `Phase: rising | ebbing | hotfix`
   - `Local-Attestation: L0=ok L1=ok L2=ok`
3. Reclaim `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`).
4. **Autonomous Local Domain III Closure (`local-only` Default)**:
   - Once all approved `topic/*` units in the current batch emit cleanly, automatically close local Domain III inside a clean external preview worktree ([git-channels-and-gates.md](./references/git-channels-and-gates.md)): deterministically recompose `refs/heads/preview` from `main` + healthy `topic/*` (skipping conflicting units with diagnostics), write `dist/preview-manifest.json` out-of-tree (never staged into `preview`), run `L3` regression + build the runnable `Preview Artifact`, record the `<TREE_SHA>` pass proof into `refs/notes/tideframe-attestations`, and reclaim the ephemeral preview worktree.
   - For urgent standalone `hotfix` preemption (`refs/heads/topic/hotfix-<id>`), run `L3` directly on the hotfix candidate, write its `<TREE_SHA>` attestation, and present it for immediate `L4` promotion.
   - Present the runnable `Preview Artifact`, per-unit status (`included` / `skipped` / `quarantined`), and `L4` adjudication choices (full `--ff-only` promotion, selective subset promotion, further topic iteration, `parked/*`, or discard). Keep delivery `local-only` — never promote `refs/heads/main` or push to a remote without explicit human authorization.

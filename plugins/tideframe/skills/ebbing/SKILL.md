---
name: ebbing
description: >-
  Human-guided hotspot structural compaction and contract-preserving refinement
  under TideFrame. Use for proactive or post-wave ablation of latent structural
  entropy and incidental defect scars discovered along Git churn hotspots (or a
  human-targeted scope) within Contract-Preserving Refinement onto isolated
  refs/heads/tide/ebbing/* worktrees across dead/shallow code, coupling drift,
  boundary/type leaks, redundant reimplementations, brittle non-behavioral
  tests, failure-semantics scars, and rule/comment rot. Do not use for
  human-reported defect symptoms, failures, new features, or external behavior
  changes (use rising) or preview/main promotion and branch lifecycle governance
  (use promote).
---

# TideFrame Ebbing — Hotspot Structural Compaction & Contract-Preserving Refinement

Platform-agnostic, human-governed negative-entropy compaction workflow (`Phase: ebbing`, `refs/heads/tide/ebbing/<id>`) symmetric to `rising` across Domains I–III. **Trigger Discriminator**: human-reported defect symptoms, outages, or external behavior changes route to `rising`; proactive or post-wave ablation of latent structural entropy and uncontracted incidental defect scars within **Contract-Preserving Refinement (Predicate A)** routes to `ebbing`.

Load shared references on demand (one hop deep):
- Domain I Cognitive Addressing engine: [cognitive-addressing.md](../../references/cognitive-addressing.md)
- Cross-domain verification axioms (Axes 1–4, Two-Edit Litmus, One-Way vs. Two-Way Doors): [verification-axioms.md](../../references/verification-axioms.md)
- Domain II synthesis micro-kernel, convergence & zero-trust signal contract: [synthesis-kernel.md](../../references/synthesis-kernel.md)
- Git channels, trailers, `Depends-On`, shared-contract `L3` & `L0`–`L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Domain I Cognitive Addressing, Hotspot Discovery, Axiomatic Audit & Hard Approval Gate

Execute [cognitive-addressing.md](../../references/cognitive-addressing.md) and [verification-axioms.md](../../references/verification-axioms.md) cleanly before creating worktrees or mutating files:

1. **Cynefin Triage & Dual-Entry Hotspot Discovery (Git-Native Milestones, Zero Empirical Cutoffs)**:
   - Triage with Cynefin (`Clear` skip trivial one-liners; `Complicated` streamlined Two-Way Door; `Complex` full Domain I + One-Way Door) and probe raw primary sources silently (resolve Empirical-Settleable facts directly; ask only Human-Preference decisions one at a time).
   - **Dual-Entry Targeting**:
     - *Default broad compaction sweep*: Anchor candidate discovery on **Git-native evolutionary milestones** (changes on `main` since the last `L4`/release tag, the last `Phase: ebbing` commit, or a human-specified baseline ref), ranking targets via **Behavioral Code Analysis (`Churn × Complexity`)**, high-frequency Git co-change clusters (temporal coupling), and `refs/heads/tide/quarantine/*` recurrence signals — never arbitrary numeric day or count cutoffs. When Git history is flat or degenerate (e.g., squashed initial import), fall back cleanly to human-directed scope plus `refs/heads/tide/quarantine/*` forensics and native static-analysis signals. Treat complexity metrics strictly as replaceable native Heuristics.
     - *Human-directed scope*: When the human specifies target modules, subsystems, or entropy axes, probe that exact scope directly without forcing a full-repository sweep.
2. **Advisory Baseline Freshness Check (Non-Blocking)**:
   - Optionally inspect active `refs/heads/tide/{rising,ebbing,hotfix}/*` units to advise whether overlapping unpromoted units should be promoted first (via `promote`) or sequenced via `Depends-On:`. This check is **strictly advisory and non-blocking** — never enforce an active-ref exclusion zone or an `L2` active-ref intersection assertion; incidental merge conflicts are isolated by Domain III `preview` recomposition.
3. **Conjunctive Acceptance Predicates (Predicate A $\land$ Predicate B)**:
   Every `Phase: ebbing` unit MUST satisfy both predicates:
   - **Predicate A — Contract-Preserving Refinement**:
     - Preserve every established external contract (public API, CLI, wire, schema, config semantics) and normal UX; strictly forbid smuggling user-facing features or breaking established contracts.
     - Permitted boundary adjustments are limited to: (i) removing uncontracted incidental defect scars (D6) and replacing scar-locked assertions with assertions verifying the refined legitimate contract, and (ii) ablating or reshaping non-behavioral tests (D5) itemized individually in the human-approved contract.
   - **Predicate B — Strict Monotonic Entropy Reduction Across $\ge 1$ Orthogonal Dimension (D1–D7)**:
     At least one dimension below MUST strictly improve with zero regression into new cycles, wider fan-out, or weaker safety barriers. Objective before/after deltas are **independently recomputed by the Coordinator / `L2` comparing `main` vs. `refs/heads/tide/ebbing/<id>`** (never trusted from worker prose self-reports):

     | Dimension | Core Pathology & Ablation Scope | Rung 4 Objective Before/After Delta Criterion |
     | :--- | :--- | :--- |
     | **D1 · Volume & Shallow Wrappers** | Unreachable dead symbols, retired feature flags, expired compatibility shims; single-caller pass-through wrappers, speculative adapters with no second implementation, copy-pasted duplicate logic across multiple sites | Net reduction in reachable LOC or exported/internal symbol count, eliminated shallow call hops, or reduced duplicate copies |
     | **D2 · Topology & Coupling Drift** | Circular imports, cross-layer reverse dependencies (Domain depending on Infra/UI), high-fan-out god modules, shotgun-surgery surfaces split across modules despite frequent Git co-change (temporal coupling) | Dependency cycles reduced to zero, cross-layer reverse edges reduced to zero, or strict drop in module fan-out / co-change scatter |
     | **D3 · State, Boundaries & Type Escapes** | Redundant defensive validation or `None` guards along trusted internal call chains, manually synchronized derived state copies, overly wide mutable module/global state, stacked `Any` / `# type: ignore` / lint suppressions | Fewer internal redundant validation points, narrower mutable state scope, or net reduction in type/lint suppressions |
     | **D4 · Reuse-First & Dependency Bloat** | Custom reimplementations violating the Four-Rung Reuse-First Ladder (rebuilding existing repository SSOT or standard-library primitives); unused zombie dependencies or heavy transitive trees imported for trivial logic | Custom logic consolidated onto repository SSOT / stdlib, or net removal of unused / disproportionate third-party dependencies |
     | **D5 · Behavioral Test Suite Purification** | Behavioral change-detector tests failing the Two-Edit Behavioral Test Litmus, prose lexical proxies (regex/literal surrogates for prose semantics or taste), cross-layer duplicate tests already covered by `L0` or strict CLI validators, expired migration tombstones, hardcoded version checks or mocked core logic | Count of brittle/duplicate tests ablated or reshaped per itemized human contract approval, or mocked core logic replaced with real lightweight external-port doubles |
     | **D6 · Failure Semantics & Incidental Cutoff Scars** | Uncontracted subjective magic-number budgets/cutoffs, silent broad exception swallowing (`except Exception`), synchronous blocking I/O on async paths, or recurring historical defect patterns not yet sunk into `L0` | Count of arbitrary cutoff/swallow/blocking sites eliminated, or new `L0` static guard added and proven against a real reproduction case |
     | **D7 · Rules, Comments & Context Rot** | Redundant prose rules or operational reminders already enforced by `L0` static guards, stale `"do not remove"` / workaround comments (encode genuine constraints into `L0`, types, or tests before deleting the comment), contradictory stacked rules, or drifted docs | Net lines of redundant rules/comments removed, and prose talismans deleted after encoding their invariant into `L0` |

4. **Relational Skeleton, Blast Radius Safety & `Subtract-Before-Reshape`**:
   - Extract the Relational Skeleton (`purpose`, `control_levers`, `relational_pathology`, `hard_constraints`), bind Semantic Pointers with **Alignable Differences**, and run `Steelman + Falsify`, `Ablate ⊥ Harden`, and the Four-Rung Reuse-First Ladder.
   - **Blast Radius (`Look Where Grep Stops` + `One Safety Fact`)**: Before deleting or collapsing any symbol, wrapper, or branch, audit non-grep dynamic dispatch surfaces (reflection, string-keyed registries, entrypoints, serialization hooks, CLI/extension loaders, dynamic imports, template hooks) and verify **One Safety Fact** proving removal is safe; if safety cannot be proved, **skip deletion**.
   - **Orthogonal Slicing & `Subtract-Before-Reshape`**: Partition independent targets into file-disjoint `refs/heads/tide/ebbing/<id>` units. When structural reshaping builds on dead-code or wrapper subtraction in the same area, sequence subtraction first and declare `Depends-On: tide/ebbing/<subtract-id>` on the reshaping unit.
5. **Reversibility-Proportional 4-Axis Audit (`ebbing` One-Way Door Triggers)**:
   - Execute Axes 1–4 of [verification-axioms.md](../../references/verification-axioms.md) (binding native `L0`–`L3` gates). In addition to general One-Way Door boundaries (cross-layer structural refactors, public symbol/schema surface changes), **`ebbing` specifically elevates to One-Way Door**: `D5 test ablation or reshaping`, `D6 runtime failure-semantics scar removal`, and `new repository-wide L0 static guards`. For D5 test ablation/reshaping, One-Way Door verification uses **Two-Edit Behavioral Test Litmus evidence plus `L0`/`L2` coverage proof** rather than mechanically requiring fault-injection tests for deleted tests. Localized single-module dead-code ablation, shallow-wrapper removal, or isolated internal cleanup stays **Two-Way Door** (fast inline control-plane verification).
6. **Hard Human Authorization Gate**:
   - Ebbing is strictly human-governed. Present the verified **Unit Routing & Invariants Contract** (hotspot discovery anchor, Predicate A boundaries, target D1–D7 dimensions and objective delta criteria, characterization plan, Reversibility tier, and executable `L0`–`L3` gates) and **STOP** until explicit human authorization is given before creating worktrees or mutating code.

---

## Step 2 — Domain II Characterization-First Synthesis, Zero-Gain Discard & Zero-Trust Delta Proof

Execute approved `refs/heads/tide/ebbing/<id>` units via [synthesis-kernel.md](../../references/synthesis-kernel.md) (§2–§5) and the active host adapter:

1. **Isolation & Signals**: Provision external isolated worktrees anchored at `main` (or existing `tide/ebbing/<id>` with recorded `<pre_run_sha>`) and Coordinator-defined **objective signal schemas** per [synthesis-kernel.md](../../references/synthesis-kernel.md) §2–§3 (never reading raw worker transcripts).
2. **Characterization-First Safety**: Before mutating weakly covered targets, add minimal behavioral characterization tests exercising **hexagonal external ports with real lightweight doubles** that pass the **Two-Edit Behavioral Test Litmus** ([verification-axioms.md](../../references/verification-axioms.md)). For D6 scar removal, anchor characterization tests to the **protected legitimate external contract**, never the old scar.
3. **Convergence & Structural Fix Deletes Prose**: Run `L0 -> L1 -> L2 --phase ebbing` under **Single-Loop (`Rebutting Defeater`)** repair with liveness watchdogs; trip **Double-Loop (`Undercutting Defeater`)** Quarantine (`refs/heads/tide/quarantine/ebbing/<id>`) and clean-room re-addressing on stall, oscillation, or broken premise per [synthesis-kernel.md](../../references/synthesis-kernel.md) §3. Whenever a recurring defect sinks into an `L0` static guard (D6/D7) and `L0` passes, immediately delete the redundant manual prose reminder from repository rules or docs.
4. **Zero-Gain Discard Closure**: Any candidate violating Predicate A, failing to produce a strict Rung 4 monotonic entropy drop under Predicate B, relying on unprovable dynamic-symbol deletion, or generating only cosmetic churn MUST be discarded without committing: reclaim `<wt_dir>` (`git worktree remove --force`) and delete `refs/heads/tide/ebbing/<id>` so `preview` and `main` stay untouched.
5. **Atomic Emission & Independent Coordinator Delta Proof**: Emit clean commits with standardized Commit Trailers (`Unit-ID`, `Phase: ebbing`, `Local-Attestation: L0=ok L1=ok L2=ok`, optional `Depends-On`), reclaim worktrees, and have the Coordinator independently verify Git refs, trailers, anti-oracle-gaming diff checks ([synthesis-kernel.md](../../references/synthesis-kernel.md) §2.2), and **independently recomputed before/after Rung 4 deltas directly comparing `main` vs. `refs/heads/tide/ebbing/<id>`** (never trusting worker prose self-reports).

---

## Step 3 — Autonomous Local Domain III Preview Closure (`local-only` Default)

Once approved `ebbing` units emit cleanly:

1. Close local Domain III inside a clean external preview worktree per [git-channels-and-gates.md](../../references/git-channels-and-gates.md) (§2–§3) and the active host adapter: topologically recompose `refs/heads/preview`, run the **Shared-Contract Fingerprint Check**, write out-of-tree `dist/preview-manifest.json`, execute `L3` + build the runnable `Preview Artifact`, record the `<TREE_SHA>` attestation (`tier=` and `gates=`) in `refs/notes/tideframe-attestations`, and reclaim the preview worktree.
2. Present the verified compaction proof — objectively recomputed before/after D1–D7 entropy deltas, runnable `Preview Artifact`, per-unit status (`included` / `skipped` / `quarantined`), and verified `L3` `tier`/`gates` coverage — for human adjudication via `promote` (`local-only` default; never advance `refs/heads/main` or push to a remote without explicit human authorization).

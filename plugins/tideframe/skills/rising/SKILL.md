---
name: rising
description: >-
  Forward-delivery capability expansion and urgent hotfix preemption under
  TideFrame. Use when implementing new features, iterating on experiential
  feedback, fixing human-reported defect symptoms or failures, changing external
  behavior, sweeping recurring defect anti-patterns, or synthesizing urgent
  production hotfixes onto isolated tide/rising/* or tide/hotfix/* worktrees
  with Cognitive Addressing, axiomatic verification, L0-L2 gates, and local
  Domain III preview closure. Do not use for proactive or post-wave hotspot
  structural compaction within Contract-Preserving Refinement (use ebbing) or
  standalone preview/main promotion and branch lifecycle governance (use
  promote).
---

# TideFrame Rising — Forward Delivery & Hotfix Preemption

Platform-agnostic forward-delivery workflow (`Phase: rising` and `Phase: hotfix`) across Domains I–III. Load shared references on demand (one hop deep):
- Domain I Cognitive Addressing engine: [cognitive-addressing.md](../../references/cognitive-addressing.md)
- Cross-domain verification axioms (Axes 1–4, One-Way vs. Two-Way Doors): [verification-axioms.md](../../references/verification-axioms.md)
- Domain II synthesis micro-kernel, convergence & zero-trust signal contract: [synthesis-kernel.md](../../references/synthesis-kernel.md)
- Git channels, trailers, `Depends-On`, shared-contract `L3` & `L0`–`L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Domain I Cognitive Addressing, Axiomatic Audit & Hard Approval Gate

Execute [cognitive-addressing.md](../../references/cognitive-addressing.md) and [verification-axioms.md](../../references/verification-axioms.md) cleanly before any branch or file mutation:

1. **Cynefin Triage & Silent Primary-Source Probing**:
   - Classify the request (`Clear` skip; `Chaotic` urgent `refs/heads/tide/hotfix/<id>` stabilization then re-triage; `Complicated` streamlined Two-Way Door alignment; `Complex` full Domain I alignment + One-Way Door review).
   - Read rawest primary sources first; resolve **Empirical-Settleable Uncertainty** silently via read-only probes, and surface only **Human-Preference Uncertainty** one decision at a time (recommended option first) until zero genuine ambiguity remains.
2. **Root-Cause Generalization (Anti-Pattern Sweep)**:
   - For defects, stalls, or UX friction, sweep the repository read-only for the same root-cause anti-pattern and present both options explicitly:
     - Targeted single-point preemption (`refs/heads/tide/hotfix/<id>`, `Phase: hotfix`), and/or
     - Systemic repository-wide remediation (`refs/heads/tide/rising/<id>`, `Phase: rising`) paired with sinking the defect class into an `L0` static guard.
3. **Baseline Freshness Check**:
   - Before stacking a new iteration onto existing unpromoted `refs/heads/tide/{rising,ebbing,hotfix}/*` units with overlapping modified files, check whether already-verified stable units should be promoted first (via `promote`) to refresh `main`, or whether the new unit should declare `Depends-On: tide/<phase>/<parent-id>`.
4. **Relational Skeleton, `Steelman + Falsify` & Reuse-First Decomposition**:
   - Extract the four-slot Relational Skeleton (`purpose`, `control_levers`, `relational_pathology`, `hard_constraints`), bind competing Semantic Pointers with operational checks and **Alignable Differences**, and run `Steelman + Falsify` (honoring human known-risk overrides), `Ablate ⊥ Harden`, and the Four-Rung Reuse-First Ladder.
   - Lock rigid external **Invariants** separately from replaceable **Heuristics**, name the **External Objective Oracle**, split independent lifecycles into orthogonal `refs/heads/tide/rising/<id>` or `refs/heads/tide/hotfix/<id>` units, and choose inter-unit concurrency vs. intra-unit sharding per [synthesis-kernel.md](../../references/synthesis-kernel.md) §1 & §4.
5. **Reversibility-Proportional 4-Axis Audit**:
   - Verify the drafted **Unit Routing & Invariants Contract** across Axes 1–4 of [verification-axioms.md](../../references/verification-axioms.md) (binding native executable `L0`–`L3` gates): run one mandatory **independent read-only pre-approval blind audit** plus fail-closed/rollback/resource bounds and negative fault coverage for **One-Way Doors** (converging all blockers first), or fast **inline control-plane verification** for **Two-Way Doors**.
6. **Hard Human Authorization Gate**:
   - Present the verified **Unit Routing & Invariants Contract** and **STOP** until the human explicitly authorizes execution. Answering a clarifying question NEVER implies authorization to run `git worktree add` or mutate code (exempt only when the human explicitly instructs direct execution without Domain I review).

---

## Step 2 — Domain II Synthesis, Convergence & Zero-Trust Proof

Execute approved units via [synthesis-kernel.md](../../references/synthesis-kernel.md) (§2–§5) and the active host adapter:

1. Provision external isolated worktrees (`<wt_dir>` outside `<main_repo>`, isolated venvs/caches) anchored at `main` (or existing `tide/<phase>/<id>` with recorded `<pre_run_sha>`), defining an explicit Coordinator **objective signal schema** per delegated worker (zero unsolicited prose, zero raw inline logs, never reading worker transcripts).
2. Run `L0 -> L1 -> L2` under **Single-Loop (`Rebutting Defeater`)** repair guarded by liveness watchdogs; on **Double-Loop (`Undercutting Defeater`)** stall, oscillation, or broken premise, execute Quarantine closure (`refs/heads/tide/quarantine/<phase>/<id>`), lossless rewind, and clean-room re-addressing per [synthesis-kernel.md](../../references/synthesis-kernel.md) §3 and [cognitive-addressing.md](../../references/cognitive-addressing.md).
3. Emit atomic commits with standardized Commit Trailers (`Unit-ID`, `Phase`, `Local-Attestation`, optional `Depends-On`), reclaim worktrees, and independently verify Git refs, trailers, diffstats, and all anti-oracle-gaming test diff checks in [synthesis-kernel.md](../../references/synthesis-kernel.md) §2.2 before entering Domain III.

---

## Step 3 — Autonomous Local Domain III Preview Closure (`local-only` Default)

Once approved units emit cleanly:

1. Close local Domain III inside a clean external preview worktree per [git-channels-and-gates.md](../../references/git-channels-and-gates.md) (§2–§3) and the active host adapter: topologically recompose `refs/heads/preview` across composable `tide/{rising,ebbing,hotfix}/*` units, run the **Shared-Contract Fingerprint Check**, write out-of-tree `dist/preview-manifest.json`, execute `L3` + build the runnable `Preview Artifact`, record the `<TREE_SHA>` attestation (`tier=` and `gates=`) in `refs/notes/tideframe-attestations`, and reclaim the preview worktree.
2. For urgent standalone `hotfix` preemption (`refs/heads/tide/hotfix/<id>`), run `L3` directly on the hotfix candidate, write its `<TREE_SHA>` attestation, and present it for immediate `L4` promotion via `promote`.
3. Present the runnable `Preview Artifact`, per-unit objective status (`included` / `skipped` / `quarantined`), verified `L3` `tier` and `gates` coverage, and next adjudication choices (route to `promote` for full `--ff-only` promotion, selective subset promotion, `park`/`discard`, or continue iterating with `rising`). Keep delivery strictly `local-only` — never advance `refs/heads/main` or push to a remote without explicit human authorization.

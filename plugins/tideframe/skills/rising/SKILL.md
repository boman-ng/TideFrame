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
- Domain I Cognitive Addressing engine (Cynefin, primary-source probing, Relational Skeleton, Semantic Pointers): [cognitive-addressing.md](../../references/cognitive-addressing.md)
- Cross-domain verification axioms (`Steelman + Falsify`, `Ablate ⊥ Harden`, Reuse-First Ladder, Evidence Ladder, One-Way vs. Two-Way Doors): [verification-axioms.md](../../references/verification-axioms.md)
- Domain II synthesis micro-kernel, Single-Loop/Double-Loop convergence & zero-trust signal contract: [synthesis-kernel.md](../../references/synthesis-kernel.md)
- Git channels, trailers, `Depends-On`, shared-contract `L3` check & `L0`–`L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Domain I Cognitive Addressing, Axiomatic Audit & Hard Approval Gate

Execute [cognitive-addressing.md](../../references/cognitive-addressing.md) and [verification-axioms.md](../../references/verification-axioms.md) cleanly before any branch or file mutation:

1. **Cynefin Triage & Silent Primary-Source Probing**:
   - Classify the request (`Clear` skip; `Chaotic` urgent `refs/heads/tide/hotfix/<id>` stabilization then re-triage; `Complicated` streamlined Two-Way Door alignment; `Complex` full Domain I alignment and One-Way Door review).
   - Read rawest primary sources first (code, schemas, manifests, gate scripts, tests, logs). Resolve **Empirical-Settleable Uncertainty** silently via read-only probes or minimal throwaway experiments; surface only **Human-Preference Uncertainty** one decision at a time (recommended option first) across as many rounds as needed until zero genuine ambiguity remains.
2. **Root-Cause Generalization (Anti-Pattern Sweep)**:
   - When responding to defects, stalls, or UX friction, sweep the repository read-only for the same root-cause anti-pattern. Present both paths explicitly so the human chooses consciously:
     - Targeted single-point preemption (`refs/heads/tide/hotfix/<id>`, `Phase: hotfix`), and/or
     - Systemic repository-wide remediation (`refs/heads/tide/rising/<id>`, `Phase: rising`) paired with sinking the defect class into an `L0` static guard.
3. **Baseline Freshness Check**:
   - Before stacking a new iteration onto existing unpromoted `refs/heads/tide/{rising,ebbing,hotfix}/*` units with overlapping modified files, check whether already-verified stable units should be promoted first (via `promote`) to refresh `main`, or whether the new unit should explicitly declare `Depends-On: tide/<phase>/<parent-id>`.
4. **Relational Skeleton, `Steelman + Falsify` & Reuse-First Decomposition**:
   - Extract the four-slot Relational Skeleton (`purpose`, `control_levers`, `relational_pathology`, `hard_constraints`), route symptoms to competing Semantic Pointers with operational checks and explicit **Alignable Differences**, and run `Steelman + Falsify` (honoring explicit human known-risk overrides).
   - Apply `Ablate ⊥ Harden` and the **Four-Rung Reuse-First Ladder** (repo SSOT $\rightarrow$ platform/stdlib native $\rightarrow$ mature library for complex primitives only $\rightarrow$ minimal custom code).
   - Separate rigid external **Invariants** from replaceable internal **Heuristics**, name the **External Objective Oracle**, and split compound requests along independent lifecycles into orthogonal composable units (`refs/heads/tide/rising/<id>` or `refs/heads/tide/hotfix/<id>`). Select inter-unit concurrency vs. intra-unit interface-first sharding per [synthesis-kernel.md](../../references/synthesis-kernel.md).
5. **Reversibility-Proportional Pre-Approval Verification (4-Axis Check)**:
   Verify the drafted **Unit Routing & Invariants Contract** across all four axes of [verification-axioms.md](../../references/verification-axioms.md):
   - **Axis 1 (Epistemic & Specification Validity)**: `Steelman + Falsify` completed; zero internal Heuristics leaked into rigid external Invariants.
   - **Axis 2 (Independence, `Ablate ⊥ Harden` & Reuse-First)**: Orthogonal `tide/rising/*` or `tide/hotfix/*` decomposition matches independent lifecycles; accidental complexity ablated; missing safety boundaries hardened; Four-Rung Reuse-First Ladder satisfied.
   - **Axis 3 (Verification Independence & Evidence Floor)**: External Objective Oracle explicitly named; external ports tested with real lightweight doubles; concrete executable native `L0`–`L3` gates bound.
   - **Axis 4 (Reversibility-Proportional Safety)**:
     - **One-Way Door** (persistence/schema, public contracts/configs, security/secrets/trust boundaries, concurrency/lifecycle, multi-unit/structural refactors): run one mandatory **independent read-only pre-approval blind audit** (citing Rung 2–4 evidence) verifying all four axes plus explicit fail-closed/rollback/resource bounds and negative/fault tests; converge every blocking finding before presenting the contract.
     - **Two-Way Door** (small, localized, single-unit reversible change inside existing contracts): perform fast **inline control-plane verification** across all four axes without spinning up a ceremonial blind audit.
6. **Hard Human Authorization Gate**:
   - Present the verified **Unit Routing & Invariants Contract** and **STOP** until the human explicitly authorizes execution. Answering an individual clarifying question NEVER implies authorization to run `git worktree add` or mutate code (exempt only when the human explicitly instructs direct execution without Domain I review).

---

## Step 2 — Domain II Synthesis, Single-Loop vs. Double-Loop Convergence & Zero-Trust Proof

Execute all approved units via [synthesis-kernel.md](../../references/synthesis-kernel.md) and the active host adapter:

1. Provision external isolated worktrees anchored at `main` (or existing `tide/<phase>/<id>` recording `<pre_run_sha>`), with isolated virtual environments and build/test caches.
2. In every worker delegation brief, define the exact **objective signal schema** required or permitted (branch ref, commit/tree SHA, gate results, log file path) — zero unsolicited subjective prose, zero raw inline logs, and never reading raw worker conversation transcripts.
3. Run `L0 -> L1 -> L2` in place under **Single-Loop (`Rebutting Defeater`)** repair while failing diagnostics monotonically narrow, guarded by bounded liveness timeouts/watchdogs. On **Double-Loop (`Undercutting Defeater`)** stall, oscillation, or broken premise, snapshot onto `refs/heads/tide/quarantine/<phase>/<id>`, rewind `refs/heads/tide/<phase>/<id>` to `<pre_run_sha>` (or delete if brand-new), drop polluted context, and escalate only objective Rung 4–5 forensic artifacts to clean-room arbitration or re-addressing via [cognitive-addressing.md](../../references/cognitive-addressing.md).
4. Emit clean commits with standardized Commit Trailers (`Unit-ID`, `Phase`, `Local-Attestation`, optional `Depends-On`), reclaim worktrees, and independently verify objective Git refs, trailers, diffstats, and all three anti-oracle-gaming test diff checks in [synthesis-kernel.md](../../references/synthesis-kernel.md) §2.2 (real lightweight port doubles, zero assertion weakening untraceable to an approved Domain I contract, and zero newly introduced behavioral change-detector tests, prose lexical proxies, or `L0`-redundant duplicate guards) before entering Domain III.

---

## Step 3 — Autonomous Local Domain III Preview Closure (`local-only` Default)

Once all approved units in the current batch emit cleanly:

1. Close local Domain III inside a clean external preview worktree per [git-channels-and-gates.md](../../references/git-channels-and-gates.md) and the active host adapter:
   - Deterministically recompose `refs/heads/preview` from `main` + composable `refs/heads/tide/rising/`, `refs/heads/tide/ebbing/`, and `refs/heads/tide/hotfix/` units in topological `Depends-On:` order (skipping conflicting/broken units with diagnostics; never sweeping `tide/shards/`, `tide/parked/`, or `tide/quarantine/`).
   - Run the **Shared-Contract Fingerprint Check** so concurrent units touching shared interfaces, schemas, or configs undergo consumer `L3` interaction verification.
   - Write out-of-tree `dist/preview-manifest.json` (never staged into `preview`), run `L3` regression + build the runnable `Preview Artifact`, verify `test "$(git cat-file -t "${TREE_HASH}")" = "tree"`, record the `<TREE_SHA>` attestation (`tier=` and `gates=`) in `refs/notes/tideframe-attestations`, and reclaim the ephemeral preview worktree.
2. For urgent standalone `hotfix` preemption (`refs/heads/tide/hotfix/<id>`), run `L3` directly on the hotfix candidate, write its `<TREE_SHA>` attestation, and present it for immediate `L4` promotion via `promote`.
3. Present the runnable `Preview Artifact`, per-unit objective status (`included` / `skipped` / `quarantined`), verified `L3` `tier` and `gates` coverage, and next adjudication choices (route to `promote` for full `--ff-only` promotion, selective subset promotion, `park`/`discard`, or continue iterating with `rising`). Keep delivery strictly `local-only` — never promote `refs/heads/main` or push to a remote without explicit human authorization.

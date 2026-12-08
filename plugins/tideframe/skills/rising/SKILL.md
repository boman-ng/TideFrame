---
name: rising
description: >-
  Forward-delivery capability expansion and urgent hotfix preemption under
  TideFrame. Use when implementing new features, iterating on experiential
  feedback, fixing bugs, sweeping recurring defect anti-patterns, or synthesizing
  urgent production hotfixes onto isolated tide/rising/* or tide/hotfix/*
  worktrees with Domain I alignment, blind audit, L0-L2 verification, and local
  Domain III preview closure. Do not use for cold-zone structural compaction
  (use ebbing) or standalone preview/main promotion and branch lifecycle
  governance (use promote).
---

# TideFrame Rising — Forward Delivery & Hotfix Preemption

Platform-agnostic forward-delivery workflow (`Phase: rising` and `Phase: hotfix`) across Domains I–III. Load shared references on demand (one hop deep):
- Domain II synthesis micro-kernel & zero-trust signal contract: [synthesis-kernel.md](../../references/synthesis-kernel.md)
- Git channels, trailers, `Depends-On` & `L0`–`L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Domain I Intent Alignment, Decomposition & Hard Approval Gate

1. **Inspect SSOTs Before Asking**: Read repository manifests, gate scripts, and quick read-only probes first. Walk through remaining genuine intent ambiguity **one decision at a time** (placing the recommended option first) across **as many rounds as needed** until zero unresolved ambiguity remains — never impose an arbitrary round cap.
2. **Root-Cause Generalization (Anti-Pattern Sweep)**: When responding to defects, latency/blocking stalls, or UX friction, perform a read-only probe for the same root-cause anti-pattern across the repository. Explicitly present both paths in the contract so the human chooses consciously:
   - Targeted single-point preemption (`refs/heads/tide/hotfix/<id>`, `Phase: hotfix`), and/or
   - Systemic repository-wide remediation (`refs/heads/tide/rising/<id>`, `Phase: rising`) paired with sinking the defect class into an `L0` static guard.
3. **Baseline Freshness Check**: Before stacking a new iteration onto existing unpromoted `refs/heads/tide/{rising,ebbing,hotfix}/*` units that overlap in modified files, check whether already-verified stable units should be promoted first (via `promote`) to refresh `main`, or whether the new unit should explicitly declare `Depends-On: tide/<phase>/<parent-id>` so selective `L4` promotion remains transparent.
4. **Separate Invariants from Heuristics**: Lock strictly external contracts, UX acceptance predicates, and security/performance envelopes as **Invariants**; exclude internal file layouts, helper names, or algorithm choices as replaceable **Heuristics** subject to simpler native designs.
5. **Decompose Compound Requests into Orthogonal Units**:
   - Never collapse heterogeneous lifecycles or orthogonal domains from one prompt into a single monolithic branch. Split compound requests into independent composable units so Domain III preview isolation and Domain IV out-of-order `L4` promotion operate cleanly:
     - New capability or experiential iteration $\rightarrow$ `refs/heads/tide/rising/<id>` (`Phase: rising`).
     - Urgent production defect preemption $\rightarrow$ `refs/heads/tide/hotfix/<id>` (`Phase: hotfix`).
   - Select inter-unit concurrency vs intra-unit interface-first sharding per [synthesis-kernel.md](../../references/synthesis-kernel.md).
6. **Independent Read-Only Pre-Approval Blind Audit**: Before presenting the drafted **Unit Routing & Invariants Contract** to the human, run one independent read-only audit (requiring structured, evidence-cited findings) verifying four predicates:
   - Zero internal Heuristics leaked into rigid Invariants.
   - No missed orthogonal `tide/rising/*` or `tide/hotfix/*` decompositions across distinct lifecycles or domains.
   - Ablatable complexity, native library/wheel reuse, and missing regression/security boundaries checked.
   - Native `L0`–`L3` gate commands concretely bound and executable.
   Converge any blocking audit findings before handing the contract to the human.
7. **Hard Human Authorization Gate**: Present the blind-audited **Unit Routing & Invariants Contract** and **STOP** until the human explicitly authorizes execution. Answering an individual clarifying question NEVER implies authorization to run `git worktree add` or mutate code (exempt only when the human explicitly instructs direct execution without Domain I review).

---

## Step 2 — Domain II Synthesis, Liveness-Safe Convergence & Zero-Trust Verification

Execute all approved units via [synthesis-kernel.md](../../references/synthesis-kernel.md) and the active host adapter:

1. Provision external isolated worktrees anchored at `main` (or existing `tide/<phase>/<id>` recording `<pre_run_sha>`), with isolated virtual environments and build/test caches.
2. In every worker delegation brief, define the exact **objective signal schema** required or permitted (branch ref, commit/tree SHA, gate results, log file path) — zero unsolicited subjective prose, zero raw inline logs, and never reading raw worker conversation transcripts.
3. Close `L0 -> L1 -> L2` in-place while failing diagnostics monotonically narrow, guarded by bounded liveness timeouts/watchdogs; snapshot non-convergent blockers onto `refs/heads/tide/quarantine/<phase>/<id>` and rewind `refs/heads/tide/<phase>/<id>` to `<pre_run_sha>` (or delete if brand-new) before escalating objective forensic artifacts to a clean-room arbitrator.
4. Emit clean commits with standardized Commit Trailers (`Unit-ID`, `Phase`, `Local-Attestation`, optional `Depends-On`), reclaim worktrees, and independently verify objective Git refs, trailers, and diffstats directly before entering Domain III.

---

## Step 3 — Autonomous Local Domain III Preview Closure (`local-only` Default)

Once all approved units in the current batch emit cleanly:

1. Close local Domain III inside a clean external preview worktree per [git-channels-and-gates.md](../../references/git-channels-and-gates.md) and the active host adapter:
   - Deterministically recompose `refs/heads/preview` from `main` + composable `refs/heads/tide/rising/`, `refs/heads/tide/ebbing/`, and `refs/heads/tide/hotfix/` units in topological `Depends-On:` order (skipping conflicting/broken units with diagnostics; never sweeping `tide/shards/`, `tide/parked/`, or `tide/quarantine/`).
   - Write out-of-tree `dist/preview-manifest.json` (never staged into `preview`), run `L3` regression + build the runnable `Preview Artifact`, verify `test "$(git cat-file -t "${TREE_HASH}")" = "tree"`, record the `<TREE_SHA>` attestation (`tier=` and `gates=`) in `refs/notes/tideframe-attestations`, and reclaim the ephemeral preview worktree.
2. For urgent standalone `hotfix` preemption (`refs/heads/tide/hotfix/<id>`), run `L3` directly on the hotfix candidate, write its `<TREE_SHA>` attestation, and present it for immediate `L4` promotion via `promote`.
3. Present the runnable `Preview Artifact`, per-unit objective status (`included` / `skipped` / `quarantined`), verified `L3` `tier` and `gates` coverage, and next adjudication choices (route to `promote` for full `--ff-only` promotion, selective subset promotion, `park`/`discard`, or continue iterating with `rising`). Keep delivery strictly `local-only` — never promote `refs/heads/main` or push to a remote without explicit human authorization.

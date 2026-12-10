---
name: promote
description: >-
  Domain III and Domain IV preview adjudication, L4 production promotion, branch
  lifecycle governance, and post-promotion hotspot compaction triage under
  TideFrame. Use when recomposing preview, inspecting preview-manifest.json or
  L3 tree-hash attestations, promoting all or a subset of tide/* units to main
  via --ff-only, parking/resuming/discarding tide/* branches, pushing authorized
  releases, or surfacing post-L4 hotspot compaction candidates. Do not use for
  authoring new features or hotfixes (use rising) or executing structural
  compaction edits (use ebbing).
---

# TideFrame Promote — Preview Adjudication & L4 Release Governance

Platform-agnostic Domain III/IV governance workflow for `refs/heads/preview`, `refs/heads/main`, and `refs/heads/tide/*` lifecycles. Load shared references on demand (one hop deep):
- Cross-domain verification axioms (Five-Rung Evidence Ladder, zero-trust proof, fail-closed release safety): [verification-axioms.md](../../references/verification-axioms.md)
- Git channels, topological preview composition, shared-contract `L3` check, `<TREE_SHA>` attestations & `L4` gates: [git-channels-and-gates.md](../../references/git-channels-and-gates.md)
- Active host runtime adapter (swap to port): [host-adapter](../../references/platform-agy.md)

---

## Step 1 — Objective Inventory & Attestation Inspection

Before mutating any branch ref, directly inspect objective repository state (Rung 4–5 evidence only per [verification-axioms.md](../../references/verification-axioms.md)):

1. Enumerate active composable units (`refs/heads/tide/rising/`, `refs/heads/tide/ebbing/`, `refs/heads/tide/hotfix/`), parked units (`refs/heads/tide/parked/`), and quarantined snapshots (`refs/heads/tide/quarantine/`) using explicit POSIX-safe `git for-each-ref` prefixes.
2. Read out-of-tree `dist/preview-manifest.json` (if present) alongside `Depends-On:` trailers on active unit heads to verify `included`, `skipped`, `quarantined`, shared-contract compatibility status, and dependency relationships.
3. Verify the `L3` attestation on `preview^{tree}`:
   - Assert `test "$(git cat-file -t "${PREVIEW_TREE}")" = "tree"`.
   - Read `refs/notes/tideframe-attestations` for `${PREVIEW_TREE}` and transparently surface `state`, `tier` (`preview` vs. `release`), and `gates` coverage to the human so `L4` approval is never granted under an incomplete gate illusion.

---

## Step 2 — Hard Human Authorization Gate

- **Never** advance `refs/heads/main`, create release tags, or `git push` to any remote without explicit human authorization.
- Confirm which exact action the human authorizes:
  - **Full-set `L4` promotion** (all healthy preview units),
  - **Selective subset `L4` promotion** (displaying the minimal `Depends-On:` transitive closure before proceeding),
  - **Lossless park / resume / discard** of specific `tide/<phase>/<id>` units, or
  - **Preview recomposition only** (staying `local-only`).

---

## Step 3 — Execute Authorized Lifecycle Transition

### A. Full-Set Zero-Retest `L4` Promotion
1. Assemble `candidate` from `refs/heads/main` + all approved composable `tide/*` units in topological `Depends-On:` order inside a clean external sandbox worktree (**never** reverse-merge `refs/heads/preview` into `refs/heads/main`).
2. Compute `CAND_TREE=$(git rev-parse candidate^{tree})`, assert `test "$(git cat-file -t "${CAND_TREE}")" = "tree"`, and verify `CAND_TREE` matches a `state=success` attestation in `refs/notes/tideframe-attestations` covering the required release gate scope.
3. Reclaim the candidate worktree, advance `refs/heads/main` strictly via `git merge --ff-only <candidate_sha>`, delete promoted `refs/heads/tide/<phase>/<id>` refs (and stale `refs/heads/preview` if no active units remain), and clean ephemeral preview artifacts (`dist/preview-manifest.json`, preview binary).
4. Trigger an independent cold `Production Artifact` build on promoted `main` (delegated per the active host adapter). Push `main` (and tags/notes if requested) **only** if explicitly authorized.

### B. Selective Subset `L4` Promotion (Zero `revert` Pollution)
1. Compute the minimal `Depends-On:` transitive closure of the approved subset.
2. Assemble only that subset onto `refs/heads/main` inside a clean external `candidate` worktree, delegate one `L3` verification pass (including shared-contract consumer verification per [git-channels-and-gates.md](../../references/git-channels-and-gates.md) and the active host adapter), write the verified `tree` attestation onto `candidate^{tree}` (asserting `cat-file -t == tree`), and advance `refs/heads/main` via `git merge --ff-only`.
3. Delete promoted (and any explicitly discarded) `refs/heads/tide/<phase>/<id>` refs, trigger the cold `Production Artifact` build on `main`, and recompose `refs/heads/preview` over `new main + remaining active tide/*`.

### C. Lossless Park, Resume & Discard
- **Suspend (lossless phase preservation)**: `git branch -m "tide/<phase>/<id>" "tide/parked/<phase>/<id>"`
- **Resume**: `git branch -m "tide/parked/<phase>/<id>" "tide/<phase>/<id>"`
- **Discard**: `git branch -D "tide/<phase>/<id>"`
- After any ref mutation, recompose `refs/heads/preview` and refresh `dist/preview-manifest.json` + `<TREE_SHA>` attestation.

---

## Step 4 — Post-L4 Hotspot Compaction Trigger (Closing the Dual-Phase Loop)

Whenever `refs/heads/main` promotion closes a delivery wave:

1. Optionally perform a lightweight read-only scan of the newly promoted churn hotspots and `refs/heads/tide/quarantine/*` history for clear contract-preserving compaction opportunities (dead symbols or retired compatibility shims, coupling drift, non-behavioral brittle tests, or recurring defect classes ready to sink into `L0` guards and delete redundant prose reminders).
2. Present a concise, read-only candidate list so the human can choose whether to invoke `ebbing` next — never start `ebbing` mutations automatically during `promote`.

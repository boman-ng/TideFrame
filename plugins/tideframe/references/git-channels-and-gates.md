# Git Channels, Tree-Hash Attestations & L0–L4 Gates

Git-native infrastructure contract shared by [rising](../skills/rising/SKILL.md), [ebbing](../skills/ebbing/SKILL.md), [promote](../skills/promote/SKILL.md), [verification-axioms.md](./verification-axioms.md), and [synthesis-kernel.md](./synthesis-kernel.md). Zero external state databases or custom coordination ledgers are used.

---

## 1. Three-Tier Git Ref Space & Commit Trailers

| Ref Namespace | Role | Evolution & Protection Invariants |
| :--- | :--- | :--- |
| `refs/heads/main` | **Production Delivery Channel** | Strictly monotonic `--ff-only` advance; force-push and unattested direct push forbidden; each update triggers an independent cold `Production Artifact` build. |
| `refs/heads/preview` | **Ephemeral Preview Channel** | Declaratively rebuilt from latest `refs/heads/main` + composable `tide/{rising,ebbing,hotfix}/*` units to drive `Preview Artifact` builds and batch `L3` attestation. **Never reverse-merge `refs/heads/preview` into `refs/heads/main`.** |
| `refs/heads/tide/rising/<id>` | **Rising Work Unit** | Branched from `refs/heads/main` (or an explicit `Depends-On` parent); carries capability expansion and multi-round experiential iterations. |
| `refs/heads/tide/ebbing/<id>` | **Ebbing Work Unit** | Branched from `refs/heads/main`; carries hotspot structural compaction verified against contract-preserving refinement and monotonic entropy-reduction criteria (independently recomputed before/after delta). |
| `refs/heads/tide/hotfix/<id>` | **Hotfix Preemption Unit** | Branched directly from `refs/heads/main`; carries urgent production defect fixes for immediate `L3` + `L4` promotion and downstream preview propagation. |
| `refs/heads/tide/shards/<phase>/<id>-shard-<k>` | **Non-Composed Intra-Unit Shard** | Ephemeral vertical-slice branch anchored at `<interface_sha>` (`-shard-<k>` flat suffix avoids Git D/F ref collisions); strictly excluded from `preview` composition and deleted idempotently after merge or quarantine. |
| `refs/heads/tide/parked/<phase>/<id>` | **Suspended Work Unit** | Losslessly renamed via `git branch -m tide/<phase>/<id> tide/parked/<phase>/<id>` (resumed via reverse rename); excluded from `preview` composition while preserving phase and history. |
| `refs/heads/tide/quarantine/<phase>/<id>` | **Failure Forensic Snapshot** | Captures non-convergent diagnostic state after `refs/heads/tide/<phase>/<id>` is rewound to `<pre_run_sha>` (or deleted if brand-new); preserves `<phase>` and is excluded from all automated composition. |
| `refs/notes/tideframe-attestations` | **Tree-Hash Attestation Ledger** | Directly annotates verified Git **`tree`** objects (`<TREE_SHA>`, strictly never `commit` objects) with `L3` pass proofs, tier, and gate scope for $O(1)$ local/offline lookup across transient branch rebuilds. |

### Standardized Commit Trailers

Every finalized unit commit advancing `refs/heads/tide/<phase>/<id>` ends with machine-parsable Git trailers:

```text
<domain>(<module>): <imperative summary of behavioral or structural change>

<concise rationale or verified invariant summary>

Unit-ID: <id>
Phase: rising | ebbing | hotfix
Local-Attestation: L0=ok L1=ok L2=ok
Depends-On: tide/<phase>/<parent-id>   # optional, repeatable only when stacked on an unpromoted unit
```

---

## 2. Fault-Isolating Preview Composition & Out-of-Tree Watermark

Whenever any composable `tide/{rising,ebbing,hotfix}/*` unit advances, parks, deletes, or `refs/heads/main` advances — including automatically at the end of a `local-only` Domain II batch — Domain III recomposes `refs/heads/preview` deterministically inside an external ephemeral preview worktree (zero model token cost):

1. **POSIX-Safe Explicit Active-Ref Enumeration (Zero Brace Expansion, Zero Shard/Parked Leakage)**:
   - Provision an ephemeral preview worktree outside `<main_repo>` anchored at `main` and reset `preview` cleanly: `git checkout -B preview main`.
   - Enumerate **strictly** the three composable prefixes using explicit POSIX-safe arguments (never bash-only `{a,b,c}` brace expansion, and never sweeping `tide/shards/`, `tide/parked/`, or `tide/quarantine/`):
     ```sh
     ACTIVE_UNITS=$(git for-each-ref --sort=refname --format='%(refname)' \
       refs/heads/tide/rising/ \
       refs/heads/tide/ebbing/ \
       refs/heads/tide/hotfix/)
     ```
     *(In remote CI, enumerate `refs/remotes/origin/tide/rising/ refs/remotes/origin/tide/ebbing/ refs/remotes/origin/tide/hotfix/`.)*
2. **Topological `Depends-On` Ordering & Fault Isolation**:
   - Inspect `Depends-On:` trailers on each active unit's head commit and compute a topological merge order with deterministic alphabetical refname tie-breaking.
   - If a unit declares `Depends-On: tide/<phase>/<parent>` and that parent is missing, cyclic, or `skipped`, immediately mark the dependent unit `skipped` with diagnostic context without attempting a broken merge.
   - For each remaining unit $r$: record `STEP_BASE=$(git rev-parse HEAD)` and attempt `git merge --no-ff --no-edit "${r}"` (optionally followed by a fast compile check).
   - If merge conflicts or fast compile fails, immediately abort/reset (`git merge --abort 2>/dev/null || git reset --hard "${STEP_BASE}"`), record $r$ (and any downstream dependents) as `skipped` with diagnostic conflict context, and continue composing remaining healthy units so single-unit faults never block global preview delivery.
3. **Shared-Contract Fingerprint Check (Semantic Compatibility Guard)**:
   - A clean textual Git merge across concurrent `tide/*` units does not guarantee semantic compatibility when one unit alters a shared interface, schema, wire type, or configuration contract while another unit consumes or assumes the previous contract.
   - Before writing `preview-manifest.json` and finalizing `L3`, compute the set of shared contract files (public interfaces, schemas, manifests, config specs) modified by any included unit. Whenever two or more concurrently composed units touch a shared contract or its direct consumer surface, trigger full consumer `L3` interaction verification (and mark any incompatible consumer unit `skipped` with diagnostic context rather than shipping a semantically broken `preview`).
4. **Hard Out-of-Tree Manifest Watermark Invariant**:
   - Write the active unit inventory (`included`, `skipped`, `quarantined`, per-unit `depends_on` DAG, `preview_sha`, `tree_sha`, `l3_gates`, and `artifact` metadata) to a persistent out-of-tree `dist/preview-manifest.json` outside the ephemeral worktree — **NEVER stage or commit `preview-manifest.json` into `refs/heads/preview`**.
   - Keeping `preview^{tree}` strictly equal to the pure source tree of `main + included_units` guarantees `preview^{tree} == candidate^{tree}` during full-set `L4` promotion, enabling zero-retest `--ff-only` promotion.
   - **Never reverse-merge `refs/heads/preview` into `refs/heads/main`**.
5. **Local `L3` Attestation & Preview Worktree Reclamation**:
   - Inside the external preview worktree, run `./scripts/gate l3` (or the repository's native full regression + `Preview Artifact` build fallback), persist `refs/heads/preview` and the `<TREE_SHA>` note in `refs/notes/tideframe-attestations`, copy the runnable `Preview Artifact` and `dist/preview-manifest.json` to persistent out-of-tree paths, and reclaim the ephemeral preview worktree on both pass and fail.

---

## 3. Dual-Mode Content-Addressed `L3` Tree-Hash Attestation

Because identical source trees arrive via distinct transient merge commit SHAs across `preview` rebuilds and `candidate` promotion sandboxes, `L3` attestations bind **strictly** to the content-addressed Git **`tree`** object `TREE_HASH=$(git rev-parse HEAD^{tree})`, guarded by a mandatory `git cat-file -t` type assertion:

1. **Local / Offline Git-Native SSOT (`refs/notes/tideframe-attestations`)**:
   - Record `tier` (`preview` for rapid preview regression vs `release` when full real-stack E2E ran) and explicit `gates` coverage (`gates=<csv>`) so `L4` adjudication never suffers a "green-light illusion":
     ```sh
     TREE_HASH=$(git rev-parse preview^{tree})
     test "$(git cat-file -t "${TREE_HASH}")" = "tree"
     git notes --ref=tideframe-attestations add -f \
       -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s\ntier=%s\ngates=%s' "${TREE_HASH}" "${TIER:-preview}" "${GATES}")" \
       "${TREE_HASH}"
     ```
   - Query parity in $O(1)$ during `L4` promotion without scanning commit logs, and surface `tier` and `gates` to the human:
     ```sh
     CAND_TREE=$(git rev-parse candidate^{tree})
     test "$(git cat-file -t "${CAND_TREE}")" = "tree"
     git notes --ref=tideframe-attestations show "${CAND_TREE}" 2>/dev/null | grep -qx "state=success"
     ```
2. **Remote CI Mirror (Commit Status + Optional Notes Sync)**:
   - Publish Commit Status on `PREVIEW_SHA=$(git rev-parse preview)` with `state="success"`, `context="tideframe/l3-tree-attestation"`, and `description="tree:${TREE_HASH}"` (optionally pushing `refs/notes/tideframe-attestations` alongside).

---

## 4. Clean Out-of-Order `L4` Promotion & Hotfix Preemption

1. **Full-Set Zero-Retest Fast Path**:
   - Assemble `candidate` from `refs/heads/main` + all approved composable `tide/*` units (in topological `Depends-On` order) inside a clean external sandbox worktree.
   - Compute `CAND_TREE=$(git rev-parse candidate^{tree})` and assert `test "$(git cat-file -t "${CAND_TREE}")" = "tree"`.
   - When `CAND_TREE` already holds a `state=success` `L3` attestation in `refs/notes/tideframe-attestations` (or matches `origin/preview`'s `tree:${CAND_TREE}` Commit Status, i.e., `preview^{tree} == candidate^{tree}`) covering the required release gate scope, skip `L3` re-execution, advance `refs/heads/main` via `git merge --ff-only candidate`, delete promoted `tide/<phase>/<id>` refs, and trigger the independent cold `Production Artifact` build.
2. **Subset Selective Promotion (Minimal Transitive Closure, Zero `revert` Pollution)**:
   - When experiential review approves a subset of units, compute the minimal `Depends-On:` transitive closure of the approved set (surfacing any required parent units transparently before advancing).
   - Assemble only that clean subset onto `main` inside an external `candidate` worktree, execute `./scripts/gate l3` **once**, write the verified `tree` attestation onto `candidate^{tree}`, advance `refs/heads/main` via `git merge --ff-only candidate`, delete promoted (and discarded) `tide/<phase>/<id>` refs, and recompose `preview` over `new main + remaining active tide/*`. `refs/heads/main` never suffers `revert` or `revert-the-revert` merge-base corruption.
3. **Hotfix Preemption & Downstream Propagation**:
   - Synthesize urgent production fixes on `refs/heads/tide/hotfix/<id>` directly from `refs/heads/main` (`Phase: hotfix`), verify `L0 -> L1 -> L2 -> L3`, write the `<TREE_SHA>` attestation, and promote immediately to `refs/heads/main` upon human approval. Advancing `main` automatically triggers `preview` recomposition, injecting the hotfix downstream into active previews.

---

## 5. `L0`–`L4` Cost-Gradient Gate Contract (`./scripts/gate`)

| Gate | Standard Entrypoint | Scope & Verification Mechanism | Execution Domain | Deduplication / Efficiency Property |
| :--- | :--- | :--- | :--- | :--- |
| **`L0`** | `./scripts/gate l0` | Compiler typecheck, syntax/format check, static security lints, acyclic module-layer assertions | Local worktree (synchronous) | Zero LLM token cost; blocks syntax, type, and layer violations upfront |
| **`L1`** | `./scripts/gate l1 --base main` | Reverse-import Test Impact Analysis affected unit tests + hermetic external-port contract suites | Local worktree pre-commit | Shrinks routine test cost from $O(N)$ full-repo to $O(\Delta)$ impacted graph |
| **`L2`** | `./scripts/gate l2 --phase <rising\|ebbing\|hotfix>` | `rising`/`hotfix`: live CLI/API/headless behavioral probe; `ebbing`: contract-preserving refinement + monotonic entropy drop (recomputed before/after delta) | Local worktree pre-emission | Catches "green tests, wrong behavior" and zero-gain cosmetic refactors early |
| **`L3`** | `./scripts/gate l3` | Full-repo regression suite (covering dynamic reflection/shared state) + E2E (recorded via `tier=` / `gates=`) + `Preview Artifact` build | Debounced `preview` pipeline or subset `candidate` sandbox | Binds pass proof directly to `HEAD^{tree}` so identical source trees never re-run `L3` |
| **`L4`** | `./scripts/promote-main` | **Human Experiential Approval** $\land$ **Matching `L3` `<TREE_SHA>` Attestation** $\rightarrow$ atomic `main` `--ff-only` | `refs/heads/main` release boundary | Zero-retest `--ff-only` when `candidate^{tree}` is already attested; triggers cold production build |

### Native Toolchain Fallback Discovery

When a repository does not yet define `./scripts/gate` or `./scripts/promote-main`, inspect repository manifests (`Makefile`, `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `.github/workflows/*`) and bind `L0` (compiler/typecheck/linter), `L1` (impacted unit/contract test modules), `L2` (targeted behavioral or structural complexity probe), and `L3` (full test + artifact build) onto existing native commands without introducing third-party dependencies.

### Reference GitHub Actions Workflows

#### `.github/workflows/tide-preview.yml`

```yaml
name: Tide Preview Compose & Attest

on:
  push:
    branches:
      - "tide/rising/**"
      - "tide/ebbing/**"
      - "tide/hotfix/**"
      - "main"
  delete:

concurrency:
  group: tide-preview-compose
  cancel-in-progress: true

permissions:
  contents: write
  statuses: write

jobs:
  compose-verify-package:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Recompose Ephemeral Preview Branch (Fault-Isolating, Topological)
        run: >-
          ./scripts/compose-preview --base origin/main
          --prefixes "refs/remotes/origin/tide/rising/ refs/remotes/origin/tide/ebbing/ refs/remotes/origin/tide/hotfix/"
          --out preview

      - name: Build & Publish Preview Artifact (Out-of-Tree Watermark)
        run: ./scripts/build-dist --channel preview --manifest-out dist/preview-manifest.json

      - name: Execute L3 Full Regression & E2E Suite
        run: ./scripts/gate l3

      - name: Emit Dual-Mode Content-Addressed Tree Attestation
        run: |
          PREVIEW_SHA=$(git rev-parse preview)
          TREE_HASH=$(git rev-parse "${PREVIEW_SHA}^{tree}")
          test "$(git cat-file -t "${TREE_HASH}")" = "tree"
          git notes --ref=tideframe-attestations add -f \
            -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s\ntier=preview\ngates=l3' "${TREE_HASH}")" \
            "${TREE_HASH}"
          git push origin refs/notes/tideframe-attestations --force
          gh api "repos/${GITHUB_REPOSITORY}/statuses/${PREVIEW_SHA}" \
            -f state="success" \
            -f context="tideframe/l3-tree-attestation" \
            -f description="tree:${TREE_HASH}"
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

#### `.github/workflows/tide-promote.yml`

```yaml
name: Tide Production Promotion

on:
  workflow_dispatch:
    inputs:
      units:
        description: "Approved tide/* units ('*' for all healthy preview units, or comma-separated 'tide/rising/a,tide/hotfix/b')"
        required: true
        default: "*"
      release_version:
        description: "Production release tag (for example <release-tag>)"
        required: true

concurrency:
  group: tide-promote-main
  cancel-in-progress: false

permissions:
  contents: write
  statuses: write

jobs:
  promote-to-main:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Assemble Candidate Tree & Check L3 Tree-Hash Parity
        id: check_tree
        run: |
          git fetch origin refs/notes/tideframe-attestations:refs/notes/tideframe-attestations || true
          ./scripts/assemble-candidate --base origin/main --units "${UNITS}" --out candidate
          CAND_TREE=$(git rev-parse candidate^{tree})
          test "$(git cat-file -t "${CAND_TREE}")" = "tree"
          if git notes --ref=tideframe-attestations show "${CAND_TREE}" 2>/dev/null | grep -qx "state=success"; then
            echo "reuse_proof=true" >> "${GITHUB_OUTPUT}"
            exit 0
          fi
          PREV_SHA=$(git rev-parse origin/preview)
          ATTESTED=$(gh api "repos/${GITHUB_REPOSITORY}/commits/${PREV_SHA}/status" \
            --jq '.statuses[] | select(.context == "tideframe/l3-tree-attestation" and .state == "success") | .description' | head -n 1)
          if [ "${ATTESTED}" = "tree:${CAND_TREE}" ]; then
            echo "reuse_proof=true" >> "${GITHUB_OUTPUT}"
          else
            echo "reuse_proof=false" >> "${GITHUB_OUTPUT}"
          fi
        env:
          UNITS: ${{ inputs.units }}
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Run L3 Once on Subset Candidate (Only When Tree Differs)
        if: steps.check_tree.outputs.reuse_proof != 'true'
        run: |
          git checkout candidate
          ./scripts/gate l3
          CAND_TREE=$(git rev-parse candidate^{tree})
          test "$(git cat-file -t "${CAND_TREE}")" = "tree"
          git notes --ref=tideframe-attestations add -f \
            -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s\ntier=release\ngates=l3' "${CAND_TREE}")" \
            "${CAND_TREE}"

      - name: Atomic Promotion to main & Tag Release
        run: |
          git checkout main
          git merge --ff-only candidate
          git tag -a "${RELEASE_TAG}" -m "Release ${RELEASE_TAG}"
          git push origin main --follow-tags
          git push origin refs/notes/tideframe-attestations --force
          ./scripts/cleanup-promoted-units --units "${UNITS}"
        env:
          RELEASE_TAG: ${{ inputs.release_version }}
          UNITS: ${{ inputs.units }}

      - name: Build & Sign Production Artifact
        run: ./scripts/build-dist --channel production --version "${{ inputs.release_version }}"
```

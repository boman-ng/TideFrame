# Git Channels, Tree-Hash Attestations & L0–L4 Gates

Git-native infrastructure contract for [SKILL.md](../SKILL.md) Domains II–IV. Zero external state databases or custom coordination ledgers are used.

---

## 1. Three-Tier Git Ref Space & Commit Trailers

| Ref Namespace | Role | Evolution & Protection Invariants |
| :--- | :--- | :--- |
| `refs/heads/main` | **Production Delivery Channel** | Strictly monotonic `--ff-only` advance; force-push and unattested direct push forbidden; each update triggers an independent cold `Production Artifact` build. |
| `refs/heads/topic/<id>` | **Independent Work Unit** | Branched from `refs/heads/main` (or an `L0`-verified `<interface_sha>` on `topic/<id>`); carries initial synthesis and multi-round experiential iterations. |
| `refs/heads/parked/<id>` | **Suspended Work Unit** | Renamed via `git branch -m topic/<id> parked/<id>` when paused; excluded from `preview` composition while preserving history (discarded units delete `refs/heads/topic/<id>`). |
| `refs/heads/preview` | **Ephemeral Preview Channel** | Declaratively rebuilt from latest `refs/heads/main` + active `topic/*` to drive `Preview Artifact` builds and batch `L3` attestation. **Never reverse-merge `refs/heads/preview` into `refs/heads/main`.** |
| `refs/heads/quarantine/<id>` | **Failure Forensic Snapshot** | Captures non-convergent diagnostic state after `refs/heads/topic/<id>` is rewound to `<pre_run_sha>` (or deleted if brand-new); excluded from all automated composition. |
| `refs/notes/tideframe-attestations` | **Tree-Hash Attestation Ledger** | Directly annotates verified Git `tree` objects (`<TREE_SHA>`) with `L3` pass proofs for $O(1)$ offline/local lookup across transient branch rebuilds. |

### Standardized Commit Trailers

Every finalized unit commit advancing `refs/heads/topic/<id>` ends with machine-parsable Git trailers:

```text
<domain>(<module>): <imperative summary of behavioral or structural change>

<concise rationale or verified invariant summary>

Unit-ID: u-9c4e
Phase: rising | ebbing | hotfix
Local-Attestation: L0=ok L1=ok L2=ok
```

---

## 2. Fault-Isolating Preview Composition & Out-of-Tree Watermark

Whenever any `topic/<id>` advances, parks, deletes, or `refs/heads/main` moves forward — including automatically at the end of a `local-only` Domain II batch — Domain III recomposes `refs/heads/preview` deterministically inside an external ephemeral worktree (zero model token cost):

1. **Deterministic Reset & Ordered Merge**:
   - Provision an ephemeral preview worktree outside `<main_repo>` and reset `preview` cleanly to `main`: `git checkout -B preview main`.
   - Enumerate active topics in deterministic sorted order (`git for-each-ref --sort=refname --format='%(refname)' refs/heads/topic/` locally, or `refs/remotes/origin/topic/` in CI).
   - For each topic $r$: record `STEP_BASE=$(git rev-parse HEAD)` and attempt `git merge --no-ff --no-edit "${r}"` (optionally followed by a fast compile check).
   - **Fault Isolation**: If merge conflicts or fast build fails, immediately abort/reset (`git merge --abort 2>/dev/null || git reset --hard "${STEP_BASE}"`), record $r$ as `skipped` with diagnostic conflict context, emit an asynchronous conflict-remediation signal for $r$, and continue composing remaining healthy topics so single-unit faults never block global preview delivery.
2. **Hard Out-of-Tree Manifest Watermark Invariant**:
   - Write the active included/skipped unit inventory to `dist/preview-manifest.json` (untracked build artifact directory or Git Note metadata) — **NEVER stage or commit `preview-manifest.json` into `refs/heads/preview`**.
   - Keeping `preview^{tree}` strictly equal to the pure source tree of `main + included_topics` guarantees `preview^{tree} == candidate^{tree}` during full-set `L4` promotion, enabling zero-retest fast-forward promotion.
   - **Never reverse-merge `refs/heads/preview` into `refs/heads/main`**.
3. **Local `L3` Attestation & Preview Worktree Reclamation**:
   - Inside the external preview worktree, run `./scripts/gate l3` (or the repository's native full regression + `Preview Artifact` build fallback), annotate `preview^{tree}` in `refs/notes/tideframe-attestations`, and remove the ephemeral preview worktree while preserving `refs/heads/preview`, the local `Preview Artifact`, and `dist/preview-manifest.json` for human experiential review.

---

## 3. Dual-Mode Content-Addressed `L3` Tree-Hash Attestation

Because identical source trees can arrive via distinct transient merge commit SHAs across `preview` rebuilds and `candidate` promotion sandboxes, `L3` attestations bind directly to the content-addressed Git **`tree` object** `TREE_HASH=$(git rev-parse HEAD^{tree})`:

1. **Local / Offline Git-Native SSOT (`refs/notes/tideframe-attestations`)**:
   - Directly annotate `${TREE_HASH}` (the `tree` object SHA itself, not the ephemeral merge commit SHA):
     ```bash
     TREE_HASH=$(git rev-parse preview^{tree})
     git notes --ref=tideframe-attestations add -f \
       -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s' "${TREE_HASH}")" \
       "${TREE_HASH}"
     ```
   - Query parity in $O(1)$ during `L4` promotion without scanning commit logs:
     ```bash
     CAND_TREE=$(git rev-parse candidate^{tree})
     git notes --ref=tideframe-attestations show "${CAND_TREE}" 2>/dev/null | grep -qx "state=success"
     ```
2. **Remote CI Mirror (Commit Status + Optional Notes Sync)**:
   - Publish Commit Status on `PREVIEW_SHA=$(git rev-parse preview)` with `state="success"`, `context="tideframe/l3-tree-attestation"`, and `description="tree:${TREE_HASH}"` (optionally pushing `refs/notes/tideframe-attestations` alongside).

---

## 4. Clean Out-of-Order `L4` Promotion & Hotfix Preemption

1. **Full-Set Zero-Retest Fast Path**:
   - Assemble `candidate` from `refs/heads/main` + approved `topic/*` inside a clean external sandbox worktree.
   - Compute `CAND_TREE=$(git rev-parse candidate^{tree})`. When `CAND_TREE` already holds a `state=success` `L3` attestation in `refs/notes/tideframe-attestations` (or matches `origin/preview`'s `tree:${CAND_TREE}` Commit Status, i.e., `preview^{tree} == candidate^{tree}`), skip `L3` re-execution, advance `refs/heads/main` via `git merge --ff-only candidate`, and delete promoted `topic/*` refs.
2. **Subset Selective Promotion (Zero `revert` History Pollution)**:
   - When experiential review approves only a subset (for example `topic/c` approved while `topic/a` iterates and `topic/b` is discarded), merge/rebase only `topic/c` onto `main` in a clean external `candidate` worktree, execute `./scripts/gate l3` **once**, write the `L3` attestation onto `candidate^{tree}`, advance `refs/heads/main` via `git merge --ff-only candidate`, delete `topic/c` (and discarded `topic/b`), and trigger `preview` recomposition over `new main + topic/a`. `refs/heads/main` never suffers `revert` or `revert-the-revert` merge-base corruption.
3. **Hotfix Preemption & Downstream Propagation**:
   - Synthesize urgent production fixes on `refs/heads/topic/hotfix-<id>` directly from `refs/heads/main` (`Phase: hotfix`), verify `L0 -> L1 -> L2 -> L3`, and promote immediately to `refs/heads/main`. The `main` advance automatically triggers `preview` recomposition, injecting the hotfix downstream into active previews.

---

## 5. `L0`–`L4` Cost-Gradient Gate Contract (`./scripts/gate`)

| Gate | Standard Entrypoint | Scope & Verification Mechanism | Execution Domain | Deduplication / Efficiency Property |
| :--- | :--- | :--- | :--- | :--- |
| **`L0`** | `./scripts/gate l0` | Compiler typecheck, syntax/format check, static security lints, acyclic module-layer assertions | Local worktree (synchronous) | Zero LLM token cost; blocks syntax, type, and layer violations upfront |
| **`L1`** | `./scripts/gate l1 --base main` | Reverse-import Test Impact Analysis affected unit tests + hermetic external-port contract suites | Local worktree pre-commit | Shrinks routine test cost from $O(N)$ full-repo to $O(\Delta)$ impacted graph |
| **`L2`** | `./scripts/gate l2 --phase <rising\|ebbing\|hotfix>` | `rising`/`hotfix`: live CLI/API/headless behavioral probe; `ebbing`: public API equivalence + monotonic entropy drop | Local worktree pre-emission | Catches "green tests, wrong behavior" and zero-gain cosmetic refactors early |
| **`L3`** | `./scripts/gate l3` | Full-repo regression suite (covering dynamic reflection/shared state) + real E2E + `Preview Artifact` build | Debounced `preview` pipeline or subset `candidate` sandbox | Binds pass proof to `HEAD^{tree}` so identical source trees never re-run `L3` |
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
      - "topic/**"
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

      - name: Recompose Ephemeral Preview Branch (Fault-Isolating)
        run: ./scripts/compose-preview --base origin/main --topics "origin/topic/*" --out preview

      - name: Build & Publish Preview Artifact (Out-of-Tree Watermark)
        run: ./scripts/build-dist --channel preview --manifest-out dist/preview-manifest.json

      - name: Execute L3 Full Regression & E2E Suite
        run: ./scripts/gate l3

      - name: Emit Dual-Mode Content-Addressed Tree Attestation
        run: |
          PREVIEW_SHA=$(git rev-parse preview)
          TREE_HASH=$(git rev-parse "${PREVIEW_SHA}^{tree}")
          git notes --ref=tideframe-attestations add -f \
            -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s' "${TREE_HASH}")" \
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
      topics:
        description: "Approved topic units ('*' for all healthy preview topics, or 'topic/a,topic/c')"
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
          ./scripts/assemble-candidate --base origin/main --topics "${TOPICS}" --out candidate
          CAND_TREE=$(git rev-parse candidate^{tree})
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
          TOPICS: ${{ inputs.topics }}
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Run L3 Once on Subset Candidate (Only When Tree Differs)
        if: steps.check_tree.outputs.reuse_proof != 'true'
        run: |
          git checkout candidate
          ./scripts/gate l3
          CAND_TREE=$(git rev-parse candidate^{tree})
          git notes --ref=tideframe-attestations add -f \
            -m "$(printf 'context=tideframe/l3-tree-attestation\nstate=success\ntree=%s' "${CAND_TREE}")" \
            "${CAND_TREE}"

      - name: Atomic Promotion to main & Tag Release
        run: |
          git checkout main
          git merge --ff-only candidate
          git tag -a "${RELEASE_TAG}" -m "Release ${RELEASE_TAG}"
          git push origin main --follow-tags
          git push origin refs/notes/tideframe-attestations --force
          ./scripts/cleanup-promoted-topics --topics "${TOPICS}"
        env:
          RELEASE_TAG: ${{ inputs.release_version }}
          TOPICS: ${{ inputs.topics }}

      - name: Build & Sign Production Artifact
        run: ./scripts/build-dist --channel production --version "${{ inputs.release_version }}"
```

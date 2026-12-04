# Swarm Core Protocol (Portable Core)

Platform-agnostic **Stage 4** protocol (5 orthogonal roles, strict single-writer invariant). Host tools, model IDs, and UI live strictly in the platform adapter.

---

## 1. Orthogonal Roles & Capability Tiers

| Role | Responsibility | Lifetime & Boundary | Capability Tier |
| --- | --- | --- | --- |
| **Coordinator** | Sole schedule SSOT: wave scheduling, `[escalate]` triage, lazy spawns, reclamation, and read-only `<main_repo>` closure backstop. Zero edits, merges, pushes, inline tests, or self-reviews. | Full run; metadata only | Session default |
| **Builder** | **Sole repository writer (production & test code)**. Implements a disjoint slice or fix in an isolated worktree, passes Tier 1+2, commits SHA(s), sends `[enqueue]`. | Active slice; reclaimed on `[landed]` | `Standard` (`Fast/Mechanical` if boilerplate) |
| **Integrator** | Sole `<target_branch>` writer, deterministic gate runner (integration Tier 1+2 + final clean-`HEAD` **Tier 1 + Tier 3**), and release/quarantine authority. **Never edits repo code.** | Full run; detached staging worktree | `Fast/Mechanical` |
| **Navigator** | On-demand local-optimum breaker. Fresh read-only research across SSOTs + external OSS/docs to steer peers or suggest Builder replacement. | **Absent by default**; spawned on `[escalate]`, reclaimed on `[done]` | `Frontier Reasoning` |
| **Release Verifier** | Independent **repo-code read-only** authority spawned lazily on Integrator's first `[done]` (reused live on fix re-runs). Audits Anti-Tampering + Intent Alignment → `evidence-report.md` in own out-of-repo dir. | Final Gate Step 2; isolated from Builders & Navigator | `Frontier Reasoning` |

---

## 2. AI-Native Three-Tier Verification

- **Tier 1 (Deterministic Static & Structural Gates)**: Strict static typing, linter, formatter, arch/layer guards, schema checks, plus **Worktree Runtime Isolation** (imports/binaries resolve inside active worktree, never shadowing `<main_repo>`) — fast, deterministic, zero external runtime.
- **Tier 2 (Scoped Behavioral & Contract Gates)**: Prefer uncoupled single-wave wide parallelism whenever slices share no new interfaces. Add thin **`Wave 0` only when** slices add/modify shared cross-slice interfaces, requiring executable contract guards only for runtime invariants Tier 1 static checks cannot enforce (verified green by Integrator before unlocking downstream waves). Use **hermetic fakes / in-memory adapters at external hexagonal ports only**; never mock internal collaborators or run full-repo suites in slice/staging loops.
- **Tier 3 (Once, Post-Integration)**: Full regression + real E2E + build run alongside Tier 1 by `Integrator` in a cleanly reset staging worktree on clean `HEAD` with raw cmds, exit codes & checksums.

---

## 3. Minimal Handoffs (4 Intuitive Markers + `[done]`)

Address only the next peer (`@name` is a doorbell, not CC). Reference prior output by `#seq`:

| Marker | Flow | Content |
| --- | --- | --- |
| **`[enqueue]`** | Builder → Integrator | Slice, worktree, branch, commit SHA(s), `depends_on`, Tier 2 passed. |
| **`[landed]`** | Integrator → Coordinator | Landed slice(s), new SHA(s), updated `<target_branch>` `HEAD`. |
| **`[revise]`** | Integrator → Builder | Conflict, empty/no-op enqueue, or Tier 1/2 failure, current `HEAD`, `#seq` evidence. |
| **`[escalate]`** | Any peer → Coordinator | Local-optimum trap, scope conflict, infeasible assumption, Tier 1+3 defect, **any `Release Verifier` Pillar 1/2 defect**, or systemic blocker. |
| **`[done]`** | Integrator / Navigator / Release Verifier → Coordinator; Coordinator unaddressed closure | Exact SHAs, `#seq` raw proofs, retained staging path (if any), or out-of-repo report path (`evidence-report.md` / `quarantine-report.md`). |

---

## 4. Universal Circuit Breaker & On-Demand `Navigator`

- **One Circuit Breaker**: Any debug loop, `[revise]`, `Integrator/RV → Fix Builder → Integrator` cycle, or `Navigator` attempt hitting **repeated same-root-cause or non-convergent failures** MUST halt and `[escalate]` (or trigger **Fail-Closed Quarantine**).
- **Coordinator Triage**: Resolve simple scope/ordering conflicts directly; spawn fresh read-only `Navigator` (`Frontier Reasoning`) only for local-optimum traps, assumption conflicts, or systemic drift.
- **`Navigator` Hard Negative Boundary**: Brand-new context (never inheriting a context-rotted Builder); researches SSOTs + OSS/docs; returns `@coordinator [done]` with an evidence-backed strategy (or Builder replacement) and is reclaimed immediately. **Immutable Rule**: zero authority to alter approved Stage 1/3 goals — if infeasible, Fail-Closed Quarantine to human.

---

## 5. Single Integrator (Stateless Merge Queue, Final Tier 1+3 & Quarantine)

1. **Turn-1 Pre-Flight**: Assert `<main_repo>` `git status --porcelain == ""` BEFORE recording `base_sha` (if dirty, `@coordinator [escalate]`). Create one detached staging worktree at `base_sha`. Integrator holds zero global wave schedule state (Coordinator owns completion SSOT).
2. **Batch-Then-Sequential Integration**:
   - Assert `<main_repo>` `git status --porcelain == ""`, pop queued ready independent slices (`depends_on` landed), and ensure objects exist (`git cat-file -e <sha> || git fetch <ws> <branch>`).
   - Reject empty/no-op enqueues (`<slice_head_sha> == <current_target_head>`) via `[revise]` (never `[landed]`).
   - **Zero-Delta Single-Slice Fast-Forward**: When batch size == 1, `<slice_head_sha> != <current_target_head>` (strict non-empty progress), `git merge-base --is-ancestor <current_target_head> <slice_head_sha>`, and not a `Wave 0` slice: skip duplicate Tier 1+2 and run `git -C <main_repo> merge --ff-only <slice_head_sha>` → `@coordinator [landed]`.
   - **Batch / Moved-`HEAD` / `Wave 0` Staging**: Ensure staging exists and reset cleanly (`git checkout --detach <current_target_head> && git clean -fdx`), cherry-pick batch, verify Worktree Runtime Isolation, run **Tier 1 + deduplicated Tier 2** once. Green → `git -C <main_repo> merge --ff-only <staging_sha>` → `@coordinator [landed]`. Conflict/Red → reset staging to `<current_target_head>`, fall back **1-by-1**, land clean slices, `[revise]` only culprits (1 flake re-run on isolated non-determinism).
3. **Final Clean-`HEAD` Gate (`Tier 1 + Tier 3`)** (triggered by Coordinator after all slices/Fix Builders `[landed]` and Builders are reclaimed):
   - Ensure staging exists and reset cleanly: `git checkout --detach <head_sha> && git clean -fdx` (assert pre-run staging `git status --porcelain == ""`).
   - Run **Tier 1 + Tier 3** once on clean `<head_sha>` (never edit repo code), capturing raw cmds, exit codes & checksums; when declared untracked deliverables are built, assert post-build `git diff --quiet`.
   - **Red**: `@coordinator [escalate]` with `<head_sha>` and raw logs.
   - **Green**: Default `local-only` with no untracked deliverables → remove staging (`git worktree remove --force`) & post `@coordinator [done]` with `base_sha..head_sha` + raw proofs. For `auto-push` or declared untracked deliverables → retain staging & post `@coordinator [done]` with staging path, SHAs, raw proofs & checksums.
4. **Conditional Final Atomic Release** (ONLY for `auto-push` or untracked deliverables after `Release Verifier` `[done]`):
   - Assert `<main_repo>` `git status --porcelain == ""` and `git -C <main_repo> rev-parse HEAD == <head_sha>`. Push **ONLY** if `auto-push` authorized (never `--force`; `non-fast-forward` → Fail-Closed). Copy verified untracked deliverables from staging confirming checksum parity with `evidence-report.md`; remove staging → `@coordinator [done]`.
5. **Fail-Closed Quarantine** (unrecovered failure / circuit breaker / infeasible goal / dirty-tree backstop failure):
   - Coordinator kills active Builders AND live `Release Verifier` (if spawned) first. If `<main_repo>` is dirty, `git stash push -u -m "quarantine-<run_id>"`. Run `git branch quarantine/<run_id> HEAD && git reset --hard <base_sha>`, idempotently remove staging/temp worktrees (`git worktree remove --force`), write `quarantine-report.md` in own out-of-repo dir → `@coordinator [done]`.

---

## 6. Sequential Two-Pillar Final Gate & `evidence-report.md`

1. **Step 1 (`Integrator` Tier 1+3)**: After all slices (or Fix Builders) `[landed]`, Coordinator reclaims those Builders and triggers `@integrator` (§5.3) → `@coordinator [done]`.
2. **Step 2 (Lazy `Release Verifier`)**: Spawned lazily on Integrator's first `[done]`; on fix re-runs, Coordinator forwards updated `head_sha` + `#seq` to the existing live `@release-verifier`. Audits clean `<main_repo>` `base_sha..head_sha`:
   - **Pillar 1 (Truth & Anti-Tampering)**: Assert `<main_repo>` `git status --porcelain == ""` & `git -C <main_repo> rev-parse HEAD == <head_sha>`, scan full `git diff` for unauthorized test-assertion weakening/deletions, skips/suppressions, out-of-scope edits, secret/path leaks, and verify Integrator's `#seq` raw Tier 1+3 proofs match `head_sha` & declared commands.
   - **Pillar 2 (Intent & Architecture Alignment)**: Check locked requirements, plan criteria, repo `AGENTS.md` invariants & L0–L4 / cross-cutting boundaries ([axiomatic-auditor-rubric.md](./axiomatic-auditor-rubric.md); drift/defects only — never re-litigate approved L0/L1 decisions).
   - **Defect Routing**: ANY Pillar 1/2 defect routes strictly via **`@coordinator [escalate]`** (consult `Navigator` if systemic → Fix `Builder` → `Integrator` `[landed]` → reclaim Fix `Builder` & re-run §5.3 `[done]` → wake existing live `@release-verifier`; or Quarantine).
   - **Pass**: Write 5-section `evidence-report.md` in own out-of-repo dir: (1) Scope & Rollback (`base_sha..head_sha` + `git revert`), (2) Machine Gate Proofs (raw Tier 1/2/3 cmds & exit codes), (3) Anti-Tampering & Security verdict, (4) Intent & Architecture Alignment Table (zero `DRIFT`), (5) Deliverable Checksums (`sha256sum` or tree manifest) → `@coordinator [done]`.
3. **Closure**:
   - **Default `local-only` (no untracked deliverables)**: Coordinator runs one read-only `<main_repo>` backstop (`git -C <main_repo> status --porcelain == ""` and `git -C <main_repo> rev-parse HEAD == <head_sha>`). If violated, Fail-Closed → `Integrator` Quarantine; if clean, reclaim `Release Verifier` & `Integrator` directly and post unaddressed `[done]`.
   - **`auto-push` / untracked deliverables**: Trigger `Integrator` Final Atomic Release (§5.4) → on `[done]`, reclaim `Release Verifier` & `Integrator` and post unaddressed `[done]`.

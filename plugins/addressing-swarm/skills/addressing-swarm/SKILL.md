---
name: addressing-swarm
description: >-
  Use for non-trivial engineering tasks following the AI-Native Software
  Factory cadence: /grill-me framing ablation & alignment, dynamic-commit
  planning (uncoupled parallelism first, conditional Wave 0), blind independent
  MIT Axiomatic & Reuse-First plan audit, human approval gate, and 5-role
  single-writer multi-agent execution with Three-Tier Verification, a single
  Merge Queue + Tier 1/3 Integrator, an on-demand Navigator, and a Two-Pillar
  Final Gate producing an auditable Evidence Report.
---

# Addressing Swarm Runbook

Platform-agnostic 4-stage runbook (`SKILL.md` / `AGENTS.md` open spec). Load references on demand:
- Blind plan audit rubric: [axiomatic-auditor-rubric.md](./references/axiomatic-auditor-rubric.md)
- Portable 5-role protocol & 4+1 handoffs: [swarm-core-protocol.md](./references/swarm-core-protocol.md)
- Active host adapter (swap to port): [host-adapter](./references/platform-agy.md)

---

## Stage 1: Alignment (`/grill-me`)

1. Restate underlying engineering/UX intent; **challenge initial framing & ownership sovereignty first** (ablate/omit first, or human/platform vs. system), and surface unclosed loops or failure gaps.
2. Read repo SSOTs, run read-only empirical probes when root cause is unknown, and survey mature OSS/docs/RFCs before asking questions.
3. Lock open trade-offs one decision at a time (`(Recommended)` first with concise rationale).

---

## Stage 2: Dynamic Plan & Blind Independent Audit

Run automatically after Stage 1 decisions lock:

1. **Draft Plan** (hidden while auditing):
   - Zero pre-planned commits (package post-verification); non-Git assets use a pre-edit backup snapshot + checksums.
   - Declare **Three-Tier Gates**: Tier 1 (deterministic static/arch/isolation, zero external runtime), Tier 2 (scoped contracts/properties/probes — hermetic external-port fakes only, no brittle internal mocks or full-repo suites), Tier 3 (integrated regression & real E2E), plus `delivery_mode` (`local-only` default; push requires explicit human authorization).
   - **Wide Parallelism (Conditional `Wave 0`)**: Prefer uncoupled single-wave disjoint slices (`Owned`, `Forbidden`, `depends_on`, `Tier 2`, `Acceptance`); add thin `Wave 0` **only when** slices add/modify shared interfaces, with executable guards only for runtime invariants Tier 1 cannot enforce.
2. **Blind Audit**: Load [axiomatic-auditor-rubric.md](./references/axiomatic-auditor-rubric.md) and the host adapter to run an isolated read-only auditor given only raw intent, draft plan path, explicit SSOT paths, and a mechanically listed repo context manifest (zero self-justification).
3. **Bounded Convergence (Re-check Once)**: Fix valid P0/P1 findings on `VERDICT: REVISE` and re-check once; surface any remaining major disagreement in `## Auditor Disagreements` for human adjudication.

---

## Stage 3: Human Approval Gate

1. Present the audited plan concisely (never re-summarize verbatim) with auditor verdict and `delivery_mode`.
2. Wait for explicit human approval:
   - Multi-slice: prompt the user to start multi-agent execution manually (never start unprompted).
   - Small tightly coupled single-slice: explain briefly why direct post-approval execution is leaner (still run 1 lightweight independent read-only final verification for architectural/high-risk changes; low-risk edits may skip).

---

## Stage 4: AI-Native Software Factory (5-Role Single-Writer)

Load [swarm-core-protocol.md](./references/swarm-core-protocol.md) and the host adapter. Operate strictly as a **Pure Coordinator** (zero edits, merges, pushes, inline tests, or self-reviews):

1. **Bootstrap**: Spawn single Merge Queue `Integrator` + Wave-ready isolated-worktree `Builders` (sole repo writers; zero pre-spawned slice reviewers).
2. **Build & Integrate**: Builders verify Tier 1+2, commit dynamically, and send `[enqueue]` to `Integrator`. `Integrator` fast-forwards verified zero-delta single slices or batches multi-slice/moved-`HEAD`/`Wave 0` work in staging (1-by-1 fallback), lands local `ff-only`, and posts `[landed]` → Coordinator reclaims Builders and unblocks downstream waves.
3. **Circuit Breaker & `Navigator`**: Repeated same-root-cause or non-convergent failures send `[escalate]`. Coordinator resolves simple conflicts directly, spawns fresh read-only `Navigator` on local-optimum traps/systemic blockers (never alters approved goals; reclaimed on `[done]`), or triggers **Fail-Closed Quarantine**.
4. **Two-Pillar Final Gate & Closure**: After all slices `[landed]` and Builders are reclaimed, `Integrator` runs deterministic **Tier 1 + Tier 3** on reset staging `HEAD` → `[done]` → lazy read-only `Release Verifier` audits anti-tampering + intent alignment → `evidence-report.md` (defects escalate via Coordinator → Fix `Builder` → `Integrator` → live `Release Verifier`) → default `local-only` closes after Coordinator's read-only clean-`<main_repo>`/`HEAD` backstop; `auto-push`/untracked deliverables run `Integrator` Final Release (or Quarantine).

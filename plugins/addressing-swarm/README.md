# Addressing Swarm (`addressing-swarm`)

Portable, bias-resistant **AI-Native Software Factory** plugin following MIT Axiomatic Design (Independence & Information Axioms), *The Bitter Lesson*, and open `agentskills.io` (`SKILL.md`) / `AGENTS.md` standards — cleanly split between a **100% platform-agnostic Portable Core** and a **thin Google Antigravity (AGY) Adapter**.

## Architecture

```mermaid
flowchart LR
    S1["1. /grill-me\nFrame Ablation & OSS Survey"] --> S2["2. Dynamic Plan\nUncoupled Slices / Conditional Wave 0"]
    S2 --> S2b["2b. Blind Auditor\nMIT Axioms + Reuse-First"]
    S2b -- "REVISE (re-check once)" --> S2
    S2b --> S3["3. Human Gate\ndelivery_mode: local-only|auto-push"]
    S3 --> B["4a. Parallel Builders\nSole Repo Writers (Tier 1 + Tier 2)"]
    B -- "[enqueue]" --> INT["4b. Single Integrator\nMerge Queue + Final Clean-HEAD Tier 1+3"]
    B -. "[escalate]" .-> NAV["On-Demand Navigator\nOSS Research (Hard Goal Boundary)"]
    INT -. "Tier 1+3 defect [escalate]" .-> B
    INT -- "[done]" --> RV["4c. Release Verifier\nTwo-Pillar Audit -> evidence-report.md"]
    RV -. "defect [escalate]" .-> B
    RV -- "[done]" --> REL["4d. Direct Clean-Tree Close\n/ Atomic Release or Quarantine"]
```

## Core Principles

1. **Zero Human PR & Brittle-Mock Ceremony**: Stage 2's blind plan audit locks architecture upfront (uncoupled wide parallelism first; conditional thin `Wave 0` only for new/changed cross-slice interfaces). Builders — the **sole repository writers** — verify **Tier 1 (static/arch/isolation)** + **Tier 2 (scoped contracts/properties/probes with hermetic external-port fakes only)** and enqueue to a single Merge Queue **Integrator** (zero-delta single-slice `ff-only` fast path; staging batch for multi-slice/moved-`HEAD`/`Wave 0`).
2. **Unattended Trust Pillars (Single-Writer Two-Pillar Final Gate)**: After all slices land and Builders are reclaimed, the non-writing `Integrator` resets staging (`git clean -fdx`) and runs deterministic **Tier 1 + Tier 3** on clean `HEAD`, followed by lazy read-only `Release Verifier` auditing **Pillar 1 (anti-tampering + Tier 1+3 proofs)** and **Pillar 2 (intent/architecture alignment)** into a 5-section out-of-repo `evidence-report.md`. Default `local-only` closes directly after a read-only `<main_repo>` clean-tree/`HEAD` backstop; `auto-push` or untracked deliverables run atomic release; unrecovered failures execute **Fail-Closed Quarantine** (`git branch quarantine/<id> HEAD && git reset --hard <base_sha>`).
3. **On-Demand Local-Optimum Breaker (`Navigator`)**: Dormant by default. Spawned fresh and read-only on non-convergent loops or systemic blockers to research SSOTs and OSS/docs, bound by one hard rule: **never alter human-approved goals** (infeasible goals Fail-Closed to the human).
4. **Hexagonal Portability (Portable Core ⊥ Thin Platform Adapter)**:
   - **Portable Core (0% lock-in)**: `rules/AGENTS.md` (minimal always-on trigger/invariant pointer), `skills/addressing-swarm/SKILL.md`, `references/axiomatic-auditor-rubric.md`, `references/swarm-core-protocol.md`.
   - **Thin Platform Adapter**: `references/platform-agy.md` (compliant with official AGY `native_swarm`, `swarm_pane`, `swarm_monitor`; frequency-tiered `(High)` model routing; human quota sovereignty).

## Porting to Another Agent Runtime (Claude Code / Codex / LangGraph)

1. Copy `rules/AGENTS.md` and `skills/addressing-swarm/` (`SKILL.md`, `references/axiomatic-auditor-rubric.md`, `references/swarm-core-protocol.md`) verbatim — zero edits needed in Core.
2. Replace `references/platform-agy.md` with `references/platform-<host>.md` mapping the 5 abstract roles, 3 capability tiers (`Fast/Mechanical`, `Standard`, `Frontier Reasoning`), isolated worktrees, and out-of-repo artifact directory.
3. Update the single Composition Root link in `skills/addressing-swarm/SKILL.md` to `./references/platform-<host>.md`.

## Validation

```bash
agy plugin validate plugins/addressing-swarm --strict --json
python3 scripts/validate.py --require-agy
```

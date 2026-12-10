# TideFrame (`tideframe`)

Dual-phase **AI-Native Software Evolution** plugin combining **Cognitive Addressing**, **Axiomatic Verification**, **Rising** capability expansion, **Ebbing** hotspot structural compaction, and **Promote** release governance over a content-addressed Git DAG — separated cleanly into a **100% host-agnostic Portable Core** and a **thin Google Antigravity (AGY) Runtime Adapter**.

## Architecture

```mermaid
flowchart TB
    subgraph D1["Domain I: Cognitive Addressing & Axiomatic Verification (rising | ebbing)"]
        IN_H["Human Intent / Experiential Feedback"] --> ADDR["cognitive-addressing.md\nCynefin | Primary-Source Probe\nRelational Skeleton | Semantic Pointers"]
        IN_E["Churn Hotspot Entropy Telemetry"] --> ADDR
        ADDR --> AXIOM["verification-axioms.md\nSteelman+Falsify | Ablate ⊥ Harden\nReuse Ladder | One-Way vs Two-Way Gate"]
    end

    subgraph D2["Domain II: Elastic Synthesis & Double-Loop Circuit Breaker"]
        AXIOM --> KERNEL["synthesis-kernel.md\nExternal Worktrees | tide/shards/*\nSingle-Loop Repair vs Double-Loop Quarantine"]
        KERNEL --> GATES_LOCAL["Convergence-Driven Left-Shift Gates\nL0 Static -> L1 Impacted -> L2 Probe"]
    end

    subgraph D3["Domain III: Fault-Isolating Preview & Shared-Contract Attestation"]
        GATES_LOCAL --> UNITS["tide/{rising,ebbing,hotfix}/<id>"]
        UNITS --> PREVIEW["Ephemeral refs/heads/preview\nTopological Depends-On + Shared-Contract L3"]
        PREVIEW --> ART_P["Preview Artifact Delivery"]
        PREVIEW --> L3["L3 Full Suite & Gate Scope\nDirect <TREE_SHA> Attestation"]
    end

    subgraph D4["Domain IV: Experiential Promotion & Ebbing Feedback (promote)"]
        ART_P -. "Human Adjudication / Subset / Park / Discard" .-> L4{"L4 Promotion Predicate\nApproval + Matching <TREE_SHA>"}
        L3 --> L4
        L4 -- "Zero-Retest --ff-only / Subset Sandbox L3" --> MAIN["refs/heads/main\nCold Production Artifact"]
        MAIN -. "Post-L4 Hotspot Compaction Scan" .-> IN_E
    end
```

## Three Clock-Aligned Skills

| Skill | Slash Command | Engineering Clock & Responsibility |
| :--- | :--- | :--- |
| **`rising`** | `/tideframe:rising` | Forward delivery (`tide/rising/*`, `tide/hotfix/*`): Cynefin triage, primary-source probing, Relational Skeleton & Semantic Pointers, `Steelman + Falsify`, `Ablate ⊥ Harden`, reversibility-proportional audit, Domain II synthesis, and local Domain III preview closure. |
| **`ebbing`** | `/tideframe:ebbing` | Hotspot structural compaction (`tide/ebbing/*`): human-guided Git churn-hotspot discovery (or targeted scope), Contract-Preserving Refinement (Predicate A), 7-dimension orthogonal entropy-reduction criteria (D1–D7, Predicate B, with structural-fix-deletes-prose), characterization-first safety, dynamic reachability blast-radius guards, zero-gain discard closure, and independently recomputed before/after delta proof. |
| **`promote`** | `/tideframe:promote` | Release governance (`preview`, `main`, `tide/*`): `preview-manifest.json` & `<TREE_SHA>` (`tier`/`gates`) inspection, full/subset `L4` `--ff-only` promotion, lossless `tide/parked/<phase>/<id>` & discard transitions, and post-L4 hotspot compaction triage. |

## Core Architectural Invariants

1. **Cognitive Addressing & Falsifiable Intent**: Triage with Cynefin, probe raw primary sources silently before asking humans (empirical-settleable questions resolved by agent; human-preference decisions presented one at a time), compress problems into a 4-slot Relational Skeleton + Semantic Pointers with explicit Alignable Differences, and lock external **Invariants** separately from replaceable **Heuristics**.
2. **Axiomatic Independence, `Ablate ⊥ Harden` & Reuse-First**: Partition work cleanly across independent lifecycles, subtract accidental complexity (`Ablate`), add missing isolation or fault barriers (`Harden`), and follow the Four-Rung Reuse-First Ladder (repo SSOT $\rightarrow$ platform/stdlib native $\rightarrow$ mature library for complex primitives $\rightarrow$ minimal custom code).
3. **Zero-Trust Verification & Five-Rung Evidence Ladder**: Name an External Objective Oracle in Domain I; exercise external ports with real lightweight doubles; enforce the Two-Edit Behavioral Test Litmus (with an explicit structural guard carve-out); reject test assertion weakening untraceable to an approved Domain I contract; verify Git refs, diffs, and `L0`–`L4` gate outputs directly (never raw transcripts); require Rung 4–5 executed evidence for execution and arbitration claims.
4. **Reversibility-Proportional Safety & Git-Native Stigmergy**: Match review ceremony to blast radius (One-Way Door mandatory read-only blind audit + negative fault bounds vs. Two-Way Door inline control-plane check); map all state onto native Git refs (`main`, `preview`, `tide/{rising,ebbing,hotfix,shards,parked,quarantine}/*`), Commit Trailers, and `<TREE_SHA>` attestations; default strictly to `local-only`.

## Hexagonal Portability (`Portable Core` ⊥ `Thin Host Adapter`)

This self-contained 11-file pure-Markdown/JSON bundle splits cleanly across **4 Portable Core references + 1 Thin Host Adapter**:

- **Portable Core (`0%` host lock-in — 8 files)**:
  - [rules/AGENTS.md](./rules/AGENTS.md) — Compact always-on invariants and 3-skill intent router.
  - [skills/rising/SKILL.md](./skills/rising/SKILL.md) — Rising & Hotfix forward-delivery workflow.
  - [skills/ebbing/SKILL.md](./skills/ebbing/SKILL.md) — Hotspot structural compaction and contract-preserving refinement engine.
  - [skills/promote/SKILL.md](./skills/promote/SKILL.md) — Preview adjudication, `L4` promotion, and lifecycle governance.
  - [references/cognitive-addressing.md](./references/cognitive-addressing.md) — Domain I engine: Cynefin triage, primary-source probing, neutral trade-off orientation framing, Relational Skeleton, Semantic Pointer routing, Alignable Differences, and Clean Handoff contract (with optional backend model authorization).
  - [references/verification-axioms.md](./references/verification-axioms.md) — Cross-domain immune system: 4 verification axes, `Steelman + Falsify`, `Ablate ⊥ Harden`, Four-Rung Reuse-First Ladder, Five-Rung Evidence Ladder, One-Way vs. Two-Way Doors, and structural-fix-deletes-prose.
  - [references/synthesis-kernel.md](./references/synthesis-kernel.md) — Domain II micro-kernel: external worktree isolation, Single-Loop (`Rebutting Defeater`) repair vs. Double-Loop (`Undercutting Defeater`) quarantine, `tide/shards/*`, and anti-oracle-gaming zero-trust verification.
  - [references/git-channels-and-gates.md](./references/git-channels-and-gates.md) — Domain III–IV infrastructure: `tide/*` channels, topological `Depends-On` preview composition, shared-contract `L3` fingerprint check, out-of-tree `dist/preview-manifest.json`, direct `tree` attestations (`tier=` / `gates=`), `L0`–`L4` gates, and reference CI workflows.
- **Thin Host Adapter (1 file)**:
  - [references/platform-agy.md](./references/platform-agy.md) — Binds read-only `run_workflow` fan-out, default skill-authorized `swarm` with native-skill delegation and clean-room overlays, strict control-plane Coordinator, contract-authorized fail-closed model routing, and liveness watchdogs onto Google Antigravity.
- **Bundle Metadata & Docs (2 files)**:
  - [plugin.json](./plugin.json) — Single Source of Truth plugin manifest.
  - [README.md](./README.md) — This architecture and portability guide.

### Porting to Another Agent Runtime (Claude Code / Codex / LangGraph)

1. Copy all 8 Portable Core files (`rules/AGENTS.md`, `skills/{rising,ebbing,promote}/SKILL.md`, `references/cognitive-addressing.md`, `references/verification-axioms.md`, `references/synthesis-kernel.md`, and `references/git-channels-and-gates.md`) verbatim — zero edits required.
2. Replace `references/platform-agy.md` with `references/platform-<host>.md` binding external worktree isolation, `tide/shards/*` fan-out, model routing, and liveness watchdogs onto host primitives.
3. Update the single host-adapter link `[host-adapter](../../references/platform-<host>.md)` in `skills/{rising,ebbing,promote}/SKILL.md`.

## Validation

```bash
agy plugin validate plugins/tideframe --strict --json
python3 scripts/validate.py --require-agy
python3 -m unittest discover -s tests -v
```

# TideFrame (`tideframe`)

Dual-phase **AI-Native Software Evolution** plugin uniting **Cognitive Addressing**, **Axiomatic Verification**, **Rising** forward delivery, **Ebbing** hotspot structural compaction, and **Promote** release governance over a content-addressed Git DAG — separated cleanly into a **100% host-agnostic Portable Core** and a **thin Google Antigravity (AGY) Runtime Adapter**.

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

| Skill | Slash Command | Engineering Clock & Scope |
| :--- | :--- | :--- |
| **`rising`** | `/tideframe:rising` | Forward delivery & urgent hotfixes (`tide/rising/*`, `tide/hotfix/*`): Domain I Cognitive Addressing + axiomatic audit, Domain II isolated synthesis, and local Domain III preview closure. |
| **`ebbing`** | `/tideframe:ebbing` | Hotspot structural compaction (`tide/ebbing/*`): Git churn-hotspot or human-targeted compaction under Contract-Preserving Refinement (Predicate A) and D1–D7 monotonic entropy reduction (Predicate B) with independently recomputed before/after delta proof. |
| **`promote`** | `/tideframe:promote` | Release governance (`preview`, `main`, `tide/*`): `preview-manifest.json` & `<TREE_SHA>` (`tier`/`gates`) adjudication, full/subset `L4` `--ff-only` promotion, lossless `tide/parked/*` & discard lifecycle, and post-L4 hotspot triage. |

## Core Architectural Invariants

1. **Cognitive Addressing & Falsifiable Intent**: Cynefin triage, silent primary-source probing (empirical vs. preference uncertainty), Relational Skeleton + Semantic Pointers with Alignable Differences, and rigid external **Invariants** separated from replaceable **Heuristics**.
2. **Axiomatic Independence, `Ablate ⊥ Harden` & Reuse-First**: Orthogonal unit boundaries, accidental complexity subtraction (`Ablate`), requisite safety barriers (`Harden`), and the Four-Rung Reuse-First Ladder.
3. **Zero-Trust Verification & Evidence Ladder**: External Objective Oracle, real lightweight external-port doubles, Two-Edit Behavioral Test Litmus (with structural guard carve-out), contract-traceable test diffs, direct Git/gate proof (never transcripts), and Rung 4–5 evidence for execution/arbitration.
4. **Reversibility-Proportional Safety & Git-Native Stigmergy**: One-Way Door blind audit + fault bounds vs. Two-Way Door inline check; native Git refs, Commit Trailers, and `<TREE_SHA>` attestations; strict `local-only` default.

## Hexagonal Portability (`Portable Core` ⊥ `Thin Host Adapter`)

This self-contained 11-file pure-Markdown/JSON bundle splits cleanly across **4 Portable Core references + 1 Thin Host Adapter**:

- **Portable Core (`0%` host lock-in — 8 files)**:
  - [rules/AGENTS.md](./rules/AGENTS.md) — Always-on invariants and 3-skill intent router.
  - [skills/rising/SKILL.md](./skills/rising/SKILL.md) — Rising & Hotfix forward-delivery workflow.
  - [skills/ebbing/SKILL.md](./skills/ebbing/SKILL.md) — Hotspot structural compaction and contract-preserving refinement workflow.
  - [skills/promote/SKILL.md](./skills/promote/SKILL.md) — Preview adjudication, `L4` promotion, and lifecycle governance.
  - [references/cognitive-addressing.md](./references/cognitive-addressing.md) — Domain I intent alignment, neutral trade-off framing, and Clean Handoff contract.
  - [references/verification-axioms.md](./references/verification-axioms.md) — Cross-domain verification axes, Evidence Ladder, One-Way/Two-Way Doors, and structural-fix-deletes-prose.
  - [references/synthesis-kernel.md](./references/synthesis-kernel.md) — Domain II external worktrees, Single-Loop/Double-Loop convergence, `tide/shards/*`, and zero-trust diff inspection.
  - [references/git-channels-and-gates.md](./references/git-channels-and-gates.md) — Domain III–IV `tide/*` channels, topological preview composition, shared-contract `L3`, `<TREE_SHA>` attestations, and `L0`–`L4` gates.
- **Thin Host Adapter (1 file)**:
  - [references/platform-agy.md](./references/platform-agy.md) — Google Antigravity binding for read-only `run_workflow` fan-out, skill-authorized `swarm` overlays, fail-closed model routing, and liveness watchdogs.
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

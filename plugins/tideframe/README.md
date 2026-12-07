# TideFrame (`tideframe`)

Dual-phase **AI-Native Software Evolution** plugin pairing **Rising** capability expansion with **Ebbing** structural compaction over a content-addressed Git DAG — cleanly separated into a **100% host-agnostic Portable Core** and a **thin Google Antigravity (AGY) Runtime Adapter**.

## Architecture

```mermaid
flowchart TB
    subgraph D1["Domain I: Intent & Routing"]
        IN_H["Human Intent / Experiential Feedback"] --> ROUTE["Invariants vs Heuristics\nMulti-Unit Decomposition"]
        IN_E["Idle Entropy Telemetry"] --> ROUTE
        ROUTE --> AUDIT["Independent Read-Only Audit\n+ Explicit Human Approval Gate"]
    end

    subgraph D2["Domain II: Elastic Synthesis & Hot-Context Repair"]
        AUDIT --> KERNEL["Isomorphic Synthesis Micro-DAG\nParallel topic/* | Interface-First Shards"]
        KERNEL --> GATES_LOCAL["Convergence-Driven Left-Shift Gates\nL0 Static -> L1 Impacted -> L2 Probe"]
    end

    subgraph D3["Domain III: Fault-Isolating Preview & Batch Attestation"]
        GATES_LOCAL --> TOPIC["refs/heads/topic/<id>"]
        TOPIC --> PREVIEW["Local / CI Ephemeral refs/heads/preview\nmain + Healthy topic/* (Out-of-Tree Manifest)"]
        PREVIEW --> ART_P["Preview Artifact Delivery"]
        PREVIEW --> L3["L3 Full Suite & E2E\nDirect <TREE_SHA> Attestation"]
    end

    subgraph D4["Domain IV: Experiential Promotion & Ebbing Feedback"]
        ART_P -. "Human Experiential Approval / Selective Reject" .-> L4{"L4 Promotion Predicate\nApproval + Matching <TREE_SHA>"}
        L3 --> L4
        L4 -- "Zero-Retest --ff-only / Subset Sandbox L3" --> MAIN["refs/heads/main\nCold Production Artifact"]
        MAIN -. "Union Hot-Zone Exclusion Scan" .-> IN_E
    end
```

## Orthogonal Architectural Invariants

1. **Teleological Separation**: Input specifications strictly decouple non-negotiable **Invariants** (external behavioral contracts, UX predicates, security/performance envelopes) from replaceable **Heuristics** (suggested internal module splits or algorithms).
2. **Experiential Governance**: Human bandwidth concentrates on upstream intent boundaries and downstream `Preview Artifact` judgment, while deterministic `L0`–`L4` machine gates own code correctness and regression safety.
3. **Git-Native State Isomorphism**: Zero external coordination databases or custom state ledgers; all lifecycle state maps onto standard Git refs (`refs/heads/{main,preview,topic/*,parked/*,quarantine/*}`), Commit Trailers, and dual-mode content-addressed `L3` `<TREE_SHA>` attestations (`refs/notes/tideframe-attestations` + CI Commit Status).
4. **Compute-Proportional Elasticity**: Cohesive units execute in a single context inside an external isolated worktree ($O(1)$ zero coordination overhead); acyclic multi-module units commit `L0`-verified shared interfaces (`<interface_sha>`) before fanning out disjoint shards.

## Hexagonal Portability (`Portable Core` ⊥ `Thin Runtime Adapter`)

- **Portable Core (`0%` host lock-in)**:
  - [rules/AGENTS.md](./rules/AGENTS.md) — Compact always-on trigger and invariant guardrails.
  - [skills/tideframe/SKILL.md](./skills/tideframe/SKILL.md) — Four-domain Stigmergy model and isomorphic synthesis micro-DAG.
  - [git-channels-and-gates.md](./skills/tideframe/references/git-channels-and-gates.md) — Three-tier Git channels, out-of-tree `dist/preview-manifest.json` watermark, direct `<TREE_SHA>` `L3` attestations, `L0`–`L4` `./scripts/gate` contract, and reference GitHub Actions workflows.
  - [ebbing-compaction.md](./skills/tideframe/references/ebbing-compaction.md) — Union-of-active-topics hot-zone exclusion (`git for-each-ref`) and four monotonic compaction criteria.
- **Thin Host Adapter**:
  - [platform-agy.md](./skills/tideframe/references/platform-agy.md) — Maps autonomous `run_workflow` sharding, explicit `/swarm` (`native_swarm_coordination` + `swarm_pane` / `swarm_monitor`), session model inheritance, and scheduled `automation` sidecars onto Google Antigravity.

### Porting to Another Agent Runtime (Claude Code / Codex / LangGraph)

1. Copy `rules/AGENTS.md` and `skills/tideframe/` (`SKILL.md`, `references/git-channels-and-gates.md`, `references/ebbing-compaction.md`) verbatim — zero edits required in Portable Core.
2. Replace `references/platform-agy.md` with `references/platform-<host>.md` binding external worktree isolation, `<interface_sha>` shard fan-out, session model inheritance, and idle Ebbing scheduling onto host primitives.
3. Update the single Composition Root link `[host-adapter](./references/platform-<host>.md)` in `skills/tideframe/SKILL.md`.

## Validation

```bash
agy plugin validate plugins/tideframe --strict --json
python3 scripts/validate.py --require-agy
python3 -m unittest tests/test_tideframe.py -v
```

# TideFrame (`tideframe`)

Dual-phase **AI-Native Software Evolution** plugin pairing **Rising** capability expansion, **Ebbing** cold-zone structural compaction, and **Promote** release governance over a content-addressed Git DAG — cleanly separated into a **100% host-agnostic Portable Core** and a **thin Google Antigravity (AGY) Runtime Adapter**.

## Architecture

```mermaid
flowchart TB
    subgraph D1["Domain I: Intent & Routing (rising | ebbing)"]
        IN_H["Human Intent / Experiential Feedback"] --> ROUTE["Invariants vs Heuristics\nRoot-Cause Sweep & Unit Split"]
        IN_E["Cold-Zone Entropy Telemetry"] --> ROUTE
        ROUTE --> AUDIT["Independent Read-Only Blind Audit\n+ Hard Human Authorization Gate"]
    end

    subgraph D2["Domain II: Elastic Synthesis & Liveness-Safe Repair"]
        AUDIT --> KERNEL["Isomorphic Synthesis Micro-Kernel\nExternal Worktrees | tide/shards/* | Signal-Only"]
        KERNEL --> GATES_LOCAL["Convergence-Driven Left-Shift Gates\nL0 Static -> L1 Impacted -> L2 Probe"]
    end

    subgraph D3["Domain III: Fault-Isolating Preview & Batch Attestation"]
        GATES_LOCAL --> UNITS["tide/{rising,ebbing,hotfix}/<id>"]
        UNITS --> PREVIEW["Ephemeral refs/heads/preview\nTopological Depends-On Merge (Out-of-Tree Manifest)"]
        PREVIEW --> ART_P["Preview Artifact Delivery"]
        PREVIEW --> L3["L3 Full Suite & Gate Scope\nDirect <TREE_SHA> Attestation"]
    end

    subgraph D4["Domain IV: Experiential Promotion & Ebbing Feedback (promote)"]
        ART_P -. "Human Adjudication / Subset / Park / Discard" .-> L4{"L4 Promotion Predicate\nApproval + Matching <TREE_SHA>"}
        L3 --> L4
        L4 -- "Zero-Retest --ff-only / Subset Sandbox L3" --> MAIN["refs/heads/main\nCold Production Artifact"]
        MAIN -. "Post-L4 Cold-Zone Scan (Union Hot-Zone Exclusion)" .-> IN_E
    end
```

## Three Clock-Aligned Skills

| Skill | Slash Command | Engineering Clock & Responsibility |
| :--- | :--- | :--- |
| **`rising`** | `/tideframe:rising` | Forward delivery (`tide/rising/*`, `tide/hotfix/*`): Domain I alignment, root-cause generalization, baseline freshness check, blind audit, Domain II synthesis, and local Domain III preview closure. |
| **`ebbing`** | `/tideframe:ebbing` | Cold-zone compaction (`tide/ebbing/*`): union-of-active-refs hot-zone exclusion (including `tide/shards/*`), four monotonic entropy-reduction criteria, zero-gain discard closure, and headless sandbox schedules. |
| **`promote`** | `/tideframe:promote` | Release governance (`preview`, `main`, `tide/*`): `preview-manifest.json` & `<TREE_SHA>` (`tier`/`gates`) inspection, full/subset `L4` `--ff-only` promotion, lossless `tide/parked/<phase>/<id>` & discard transitions, and post-L4 cold-zone triage. |

## Orthogonal Architectural Invariants

1. **Teleological Separation**: Input contracts strictly separate non-negotiable **Invariants** (external behavioral contracts, UX predicates, security/performance envelopes) from replaceable **Heuristics** (internal module splits or algorithm choices).
2. **Experiential Governance**: Human bandwidth concentrates on upstream intent boundaries and downstream `Preview Artifact` adjudication, while deterministic `L0`–`L4` machine gates own correctness and regression safety.
3. **Git-Native State Isomorphism**: Zero external coordination databases; all lifecycle state maps onto standard Git refs (`refs/heads/{main,preview}`, `refs/heads/tide/{rising,ebbing,hotfix}/<id>`, `refs/heads/tide/shards/<phase>/<id>-shard-<k>`, `refs/heads/tide/{parked,quarantine}/<phase>/<id>`), Commit Trailers (`Unit-ID`, `Phase`, `Local-Attestation`, `Depends-On`), and content-addressed `L3` `tree` attestations (`refs/notes/tideframe-attestations`).
4. **Compute-Proportional Elasticity & Zero-Trust Verification**: Execution topology scales without arbitrary empirical cutoffs; delegated workers emit Coordinator-defined objective signals verified directly against Git and gate ground truth rather than raw subjective transcripts.

## Hexagonal Portability (`Portable Core` ⊥ `Thin Runtime Adapter`)

- **Portable Core (`0%` host lock-in)**:
  - [rules/AGENTS.md](./rules/AGENTS.md) — Compact always-on invariants and 3-skill intent router.
  - [skills/rising/SKILL.md](./skills/rising/SKILL.md) — Rising & Hotfix forward-delivery workflow.
  - [skills/ebbing/SKILL.md](./skills/ebbing/SKILL.md) — Cold-zone compaction engine and hot-zone exclusion.
  - [skills/promote/SKILL.md](./skills/promote/SKILL.md) — Preview adjudication, `L4` promotion, and lifecycle governance.
  - [references/synthesis-kernel.md](./references/synthesis-kernel.md) — Isomorphic Domain II worktree, liveness-safe convergence, quarantine, sharding, and zero-trust signal contract.
  - [references/git-channels-and-gates.md](./references/git-channels-and-gates.md) — `tide/*` channels, topological `Depends-On` preview composition, out-of-tree `dist/preview-manifest.json`, direct `tree` attestations (`tier=` / `gates=`), `L0`–`L4` gate contract, and reference CI workflows.
- **Thin Host Adapter**:
  - [references/platform-agy.md](./references/platform-agy.md) — Binds default skill-authorized `swarm`, strict control-plane Coordinator, native-first dynamic & cross-family clean-room arbitration, liveness watchdogs, and scheduled `automation` sidecars onto Google Antigravity.

### Porting to Another Agent Runtime (Claude Code / Codex / LangGraph)

1. Copy `rules/AGENTS.md`, `skills/{rising,ebbing,promote}/SKILL.md`, `references/synthesis-kernel.md`, and `references/git-channels-and-gates.md` verbatim — zero edits required in Portable Core.
2. Replace `references/platform-agy.md` with `references/platform-<host>.md` binding external worktree isolation, `tide/shards/*` fan-out, model routing, and idle Ebbing scheduling onto host primitives.
3. Update the single host-adapter link `[host-adapter](../../references/platform-<host>.md)` in `skills/{rising,ebbing,promote}/SKILL.md`.

## Validation

```bash
agy plugin validate plugins/tideframe --strict --json
python3 scripts/validate.py --require-agy
python3 -m unittest discover -s tests -v
```

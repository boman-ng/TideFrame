# TideFrame Philosophy

This document defines the constitutional principles and non-negotiable invariants of TideFrame. Every term carries one fixed meaning defined in Section 0.

## 0. Controlled Glossary

- **Invariant**: An externally verifiable rule that a change must satisfy. Breaking an Invariant rejects the change.
- **Heuristic**: A replaceable design or implementation choice inside an Invariant boundary. Agents may swap a Heuristic without breaking the contract.
- **Relational Skeleton**: A compressed four-slot problem model listing purpose, control levers, relational pathology, and hard constraints.
- **Semantic Pointer**: A standard technical concept that activates dense pretrained domain knowledge in few tokens. Every Semantic Pointer binds to an operational test.
- **Alignable Difference**: An explicit structural mismatch between a chosen Semantic Pointer and the actual problem. Naming each mismatch prevents false analogy.
- **Unit**: One scoped, independently verifiable work slice mapped to a dedicated Git branch under `tide/`.
- **Phase**: The engineering clock governing a Unit: `rising` (capability expansion), `ebbing` (Churn Hotspot structural compaction), or `hotfix` (urgent stabilization).
- **Gate**: A deterministic verification tier from `L0` to `L4`. `L0` runs static checks, `L1` runs scoped tests, `L2` runs strict contract checks, `L3` runs integrated preview checks, and `L4` performs human-approved promotion.
- **Attestation**: A machine-readable verification record bound to a content-addressed Git tree hash (`<TREE_SHA>`).
- **Stigmergy**: Asynchronous coordination through durable Git artifacts (branches, commits, trailers, and Git notes) instead of synchronous chat.
- **One-Way Door**: A high-blast-radius or hard-to-reverse change affecting public contracts, schemas, persistence, security, or release boundaries.
- **Two-Way Door**: A localized, reversible change contained within an existing contract boundary.
- **Ablate**: Remove accidental complexity, unused code, or redundant wrappers whose deletion preserves every Invariant.
- **Harden**: Add missing isolation, boundary validation, or fault barriers that fail under perturbation or negative testing.
- **Rebutting Defeater**: Evidence that an implementation failed an Invariant while the problem framing stays valid. It triggers local repair.
- **Undercutting Defeater**: Evidence that the underlying problem framing, contract, or assumption is invalid. It stops local repair and forces re-addressing.
- **Churn Hotspot**: Repository code, tests, rules, or contracts with concentrated recent Git evolution, co-change coupling, or Quarantine recurrence that accumulate structural decay.
- **Contract-Preserving Refinement**: A structural cleanup or refactoring that preserves every established external contract and normal user experience while ablating accidental complexity, uncontracted incidental defect scars, or human-approved non-behavioral tests.
- **Quarantine**: An isolated Git ref (`tide/quarantine/<phase>/<id>`) that preserves non-convergent work for forensics while keeping active channels clean.
- **Frontend Model**: The human-facing model running the interactive control plane, intent alignment, and experiential review loop.
- **Backend Model**: An execution-plane or verification-plane model dispatched under explicit human authorization for isolated synthesis, verification, or clean-room arbitration.

## 1. Genesis: What TideFrame Is, What It Solves, and Its Core Principles

### What TideFrame Is

TideFrame is a Git-native, dual-phase software evolution architecture for AI-assisted engineering. It transforms asynchronous human intent and Churn Hotspot entropy signals into verified, shippable artifacts using native Git DAG primitives.

### Three Structural Failures Solved

1. **Human-Ritual Friction**: Legacy delivery relies on line-by-line pull-request reviews, ceremonial handoff documents, linear branch head-of-line blocking, and `revert-the-revert` history pollution. TideFrame replaces these rituals with deterministic Gates and independent preview composition.
2. **Coordination and Semantic Friction**: Multi-agent workflows decay through multi-hop natural-language drift, shadow state databases, premature sharding, redundant re-verification, and self-exciting patches. TideFrame routes work through compact contracts, Git-native state, and content-addressed Attestations.
3. **AI Entropy and Epistemic Drift**: Autonomous agents exhibit sycophancy bias, generation bias, oracle gaming (weakening assertions or writing brittle change-detector tests to force green runs), silent deadlocks, pointer bluffing (citing theory without operational tests), context rot, and structural decay. TideFrame counters each failure with falsifiable alignment, zero-trust verification, and Churn Hotspot compaction.

### Six Origin Pillars

1. **Asynchronous Experiential Governance**: Humans do not audit implementation noise line by line. Humans own upstream intent and downstream experiential preview. Deterministic Gates enforce technical correctness.
2. **Git-Native Stigmergy and Frictionless Elasticity**: Git is the sole operational state store, with zero external tracking databases. Execution stays in one context when scope fits. Execution fans out across disjoint Units only when work splits cleanly. Promotion reuses `<TREE_SHA>` Attestations without redundant re-testing.
3. **Dual-Phase Homeostasis**: Software evolution separates two orthogonal clocks. The `rising` Phase expands capabilities and fixes human-reported defects. The `ebbing` Phase compacts Churn Hotspot decay through Contract-Preserving Refinement so complexity does not compound unchecked.
4. **Cognitive Addressing and The Bitter Lesson**: Protocol text acts as decompression code for pretrained model knowledge, not as a bureaucratic rulebook. High-density orthogonal Semantic Pointers paired with hard negative boundaries outperform verbose checklists. Every cited concept binds to an observable criterion to prevent pointer bluffing.
5. **Explicit Human-Agent Sovereignty and Non-Enumerable Creative Preference**: AI capability, broad aesthetics, and knowledge breadth grow monotonically, yet the combinatorial space of creative human biases and preferences cannot be enumerated. Without an explicit human preference vector, autonomous generation collapses toward the population mean; truly high-value creations still depend on the irreplaceable bias and preference combinations of a small number of highly creative humans. Humans therefore retain sole authority over product goals, releases, `main` advancement, remote pushes, resource quotas, and informed overrides. Decision routing splits strictly into two classes:
   - **Empirical-Settleable Questions**: Agents resolve factual, environmental, and technical questions directly from primary sources or minimal probes before presenting recommendations.
   - **Human-Preference Questions**: Humans decide product values, aesthetic and architectural trade-offs, risk appetite, and release timing that experiments cannot settle. Agents present orthogonal options with their objective trade-off inclination made clear.
6. **Control-Plane and Execution-Plane Model Separation**: Interactive alignment and isolated execution obey different optimization objectives. A Frontend Model optimizes for agency, conversational ergonomics, and economic efficiency on the control plane, while a Backend Model executes scoped synthesis, deterministic verification, or clean-room arbitration on demand under explicit human authorization according to role capability. Whether a session uses heterogeneous separation or inherits one model, and how roles map to concrete model tiers, remain replaceable host Heuristics rather than constitutional Invariants.

## 2. Self-Evolution Invariants

These seven meta-level Invariants govern how TideFrame itself evolves.

1. **Hexagonal Portability**: Keep the Portable Core strictly separate from the Thin Host Adapter. Core rules, skills, and domain references contain zero host-runtime leakage. Personal engineering taste stays outside the plugin core.
2. **Declarative Pure-Spec Minimalism and Single Manifest Truth**: Ship the plugin as pure declarative Markdown and JSON with zero bundled executable scripts. Store version numbers exclusively in manifest files. Keep all protocol Markdown and this philosophy document free of hardcoded version literals.
3. **Progressive Disclosure and Disjoint Trigger Cues**: Keep always-on instructions minimal to protect attention budgets. Maintain strictly orthogonal clock-aligned skills with disjoint trigger cues to eliminate fan-out interference. Load deep references through one-hop lazy dereferencing.
4. **Zero Arbitrary Cutoffs and Zero Harness-Compaction Coupling**: Reject arbitrary numeric caps such as fixed retry counts, line ceilings, or byte thresholds. Never couple protocol behavior to host context-compaction commands.
5. **Structural Fix Deletes Prose and Non-Monotonic AGM Deprecation**: When an Invariant sinks into an `L0` static Gate or a host runtime enforces it natively, delete the duplicate prose reminder immediately. Retire obsolete rules explicitly through non-monotonic AGM belief revision instead of stacking contradictory instructions.
6. **Structural Over Brittle Guards**: Self-check tests enforce architectural boundaries, manifest parity, containment, and machine-readable protocol identifiers. Reject brittle prose-phrase snapshot tests that punish clarity edits.
7. **Empirical Validation First and Scar Compaction**: After each protocol upgrade, freeze the specification and test it in real target repositories before starting further meta-evolution. Compact or delete historical scar rules once empirical evidence shows their root cause no longer exists.

## 3. External-Engineering Invariants

These six object-level Invariants govern how TideFrame operates on external target repositories.

1. **Cognitive Addressing and Falsifiable Intent**: Triage every request with Cynefin (`Clear`, `Complicated`, `Complex`, `Chaotic`) before invoking ceremony. Probe primary sources (code, logs, schemas, tests) silently before interrupting humans. Separate Empirical-Settleable facts from Human-Preference decisions. Extract a four-slot Relational Skeleton, route symptoms to competing Semantic Pointers, and declare explicit Alignable Differences. Run `Steelman + Falsify` on the proposed framing, then lock external Invariants separately from replaceable Heuristics.
2. **Axiomatic Independence, `Ablate ⊥ Harden`, and the Four-Rung Reuse-First Ladder**: Partition work along Suh's Independence Axiom so Units avoid hidden coupling, and minimize information content. Apply the orthogonal dual `Ablate ⊥ Harden`: Ablate accidental complexity whose removal preserves every Invariant, and Harden missing isolation or fault barriers that fail under perturbation (Ashby's Law of Requisite Variety). Resolve implementation needs using the Four-Rung Reuse-First Ladder:
   1. Reuse existing code and abstractions inside the target repository.
   2. Use native platform and standard-library primitives.
   3. Adopt a mature third-party library for complex primitives, while refusing transitive dependency trees for trivial logic.
   4. Write minimal custom code only when rungs 1 through 3 cannot satisfy the Invariant.
3. **Verification Independence, the Five-Rung Evidence Ladder, and Zero-Trust Proof**: Define an external objective oracle in Domain I before synthesis starts. Test hexagonal external ports with real lightweight doubles instead of mocking core logic or freezing global clocks. Evaluate behavioral tests with the two-edit behavioral test litmus (fail when external behavior breaks; pass when internal implementation changes without altering observable outcomes) while evaluating structural guard tests against the structural invariants they enforce. Control-plane coordinators refuse raw worker transcripts and prose self-reports; they inspect Git objects, diffs, and Gate outputs directly and reject assertion weakening or deletion that cannot be traced to an approved Domain I contract. Grade every verification or arbitration claim on the Five-Rung Evidence Ladder:
   1. Rung 1: Verbal assertion without artifact (invalid as proof).
   2. Rung 2: Static `file:line` citation.
   3. Rung 3: Static failure-path trace.
   4. Rung 4: Executed command or automated test output.
   5. Rung 5: Live environment reproduction.
   Execution and arbitration findings require Rung 4 or Rung 5 evidence. Discard unexecuted speculation.
4. **Reversibility-Proportional Safety, Single-Loop vs. Double-Loop Circuit Breaker, and Shared-Contract `L3` Check**: Match ceremony to blast radius. One-Way Doors require an independent read-only blind audit, explicit fail-closed/rollback/resource bounds, and negative fault tests. Two-Way Doors use fast inline control-plane steelmanning, falsification, and ablation. Resolve Rebutting Defeaters through Single-Loop local repair. When an Undercutting Defeater strikes, trip the Double-Loop circuit breaker: snapshot state to `Quarantine`, unwind cleanly, and re-address in a clean room. During Domain III integration, verify every consumer of a changed shared contract through `L3` interaction checks.
5. **Anti-Regressive Poka-Yoke Loop**: Execute `ebbing` compaction over Churn Hotspots under Contract-Preserving Refinement with characterization tests first, conservative static-and-dynamic reachability checks, and strictly monotonic entropy reduction. When a recurring defect sinks into a deterministic `L0` static Gate, delete the redundant manual reminder from target-repository rules so prose stays lean.
6. **Git-Native State Isomorphism and Local-Only Sovereignty**: Encode every operational state transition in native Git channels (`tide/*`), structured commit trailers, and content-addressed `<TREE_SHA>` Attestations. Operate strictly `local-only` by default: never advance `refs/heads/main`, push to remotes, or mutate external host profiles without explicit human authorization.

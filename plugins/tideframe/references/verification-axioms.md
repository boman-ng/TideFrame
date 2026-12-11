# Verification Axioms & Cross-Domain Immune System

Cross-domain verification invariants shared by [rising](../skills/rising/SKILL.md), [ebbing](../skills/ebbing/SKILL.md), [promote](../skills/promote/SKILL.md), [cognitive-addressing.md](./cognitive-addressing.md), [synthesis-kernel.md](./synthesis-kernel.md), and [git-channels-and-gates.md](./git-channels-and-gates.md).

Use standard technical terms with hard negative boundaries. Reject vague prose checklists and hollow metaphors.

---

## Axis 1 — Epistemic & Specification Validity

1. **`Steelman + Falsify` (Anti-Sycophancy)**:
   - Treat every human prompt, design proposal, and prior assumption as a falsifiable hypothesis, never an infallible decree.
   - First steelman the intent (capture the strongest underlying goal), then attempt active falsification against repository primary sources, failure modes, and hard constraints before locking the contract.
   - **Human Known-Risk Override**: When an agent surfaces concrete falsification evidence and the human explicitly acknowledges the risk and chooses to proceed anyway, record the known-risk override in the contract and execute faithfully.
2. **Rigid External Invariants $\perp$ Replaceable Heuristics**:
   - Lock only externally verifiable behavior, wire/CLI/API contracts, UX acceptance predicates, and security/performance envelopes as **Invariants**.
   - Keep internal module layouts, helper signatures, and algorithm selections as replaceable **Heuristics** — swap any Heuristic whenever a simpler native design satisfies every Invariant.
   - **Hard Negative Boundary**: Never elevate an internal implementation preference into a rigid Invariant.

---

## Axis 2 — Axiomatic Independence, `Ablate ⊥ Harden` & Four-Rung Reuse-First Ladder

1. **Suh Independence & Information Axioms**:
   - **Independence Axiom**: Partition work units and module boundaries so each functional requirement maps to an independent control lever without hidden cross-unit coupling (design matrix diagonal or triangular, never coupled).
   - **Information Axiom**: Among designs that satisfy all Invariants, select the design with minimum information content (lowest accidental complexity, fewest moving parts, highest determinism).
2. **Orthogonal Dual: `Ablate ⊥ Harden`**:
   - **`Ablate` (Subtract Accidental Complexity)**: Delete code, wrappers, feature flags, config knobs, indirections, or prose rules whose removal breaks zero Invariants.
   - **`Harden` (Add Requisite Safety Variety)**: Add missing isolation boundaries, input parsing/validation, resource bounds, or fault barriers wherever perturbation breaks an Invariant (Ashby's Law of Requisite Variety; ISO 25010 Safety & Reliability).
   - **Hard Negative Boundary**: Never treat minimalism as skipping necessary error handling or isolation, and never treat hardening as adding speculative layers for invariants that do not exist.
3. **Four-Rung Reuse-First Synthesis Ladder**:
   Resolve every implementation need strictly from top to bottom:
   1. **Rung 1 — Target Repository SSOT**: Reuse or extend existing abstractions, utilities, and contracts already proven inside the repository.
   2. **Rung 2 — Platform & Standard-Library Native**: Use native runtime, OS, or language standard-library primitives directly.
   3. **Rung 3 — Mature Third-Party Library (Complex Primitives Only)**: Adopt a battle-tested dependency only for non-trivial domain primitives (cryptography, parsers, protocol codecs, numerical kernels); refuse transitive dependency trees for trivial helper logic.
   4. **Rung 4 — Minimal Custom Code**: Author minimal bespoke code only when Rungs 1–3 cannot satisfy the Invariant.

---

## Axis 3 — Verification Independence, Five-Rung Evidence Ladder & Zero-Trust Proof

1. **External Objective Oracle**:
   - Domain I MUST name an external objective oracle ("what, other than the author and reviewer, proves the result is right?") before synthesis starts.
   - **Hard Negative Boundary**: Self-reported prose summaries or unverified mental simulations never count as verification.
2. **Hexagonal Port Testing & Two-Edit Behavioral Test Litmus**:
   - Verify core domain logic against real lightweight doubles at external hexagonal ports (in-memory SQLite, temporary directories, loopback sockets, deterministic fake CLI binaries).
   - **Hard Negative Boundary (Mocking)**: Never mock core business logic, never patch internal symbols to manufacture passing tests, and never freeze global clocks or let assertions race wall-clock timing; synchronize on explicit events or an injectable clock port.
   - **Two-Edit Behavioral Test Litmus**: Every **behavioral test** MUST satisfy two conjunctive criteria:
     1. *Behavior-Break Sensitivity*: Breaking the external contract or observable behavior MUST cause the test to fail.
     2. *Internal-Refactor Invariance*: Refactoring internal implementation details while preserving every observable outcome MUST keep the test passing.
   - **Structural Guard Carve-Out**: Structural guard tests — file whitelists, manifest parity, zero-leakage and self-containment boundaries, machine-readable protocol identifiers, and AST or `import-linter` architecture guards — are evaluated against the **structural invariants** they enforce rather than mechanically subjected to Edit 2.
   - **Hard Negative Boundary (Lexical Proxies & Redundant Guards)**: A **lexical proxy** is a regex or literal string match used as a surrogate for prose semantics or subjective taste quality. Reject adding behavioral change-detector tests, prose lexical proxies, hardcoded current version literals, cross-layer duplicate guards already enforced by `L0` or strict CLI validators, and single-session tombstone regexes.
3. **Zero-Trust Control Plane & Anti-Oracle-Gaming**:
   - The Coordinator MUST NEVER inspect raw worker conversation transcripts or accept prose completion reports as proof.
   - Verify objective ground truth directly against Git refs, commit trailers, `git diff`, deterministic gate outputs, and artifact checksums.
   - **Hard Negative Boundary (Anti-Assertion-Weakening)**: Inspect test diffs directly; reject any assertion weakening, skipping, tolerance widening, or deletion that cannot be traced to an explicit entry in the human-approved Domain I contract. Exactly three contract-authorized test-edit boundaries are valid:
     1. *`rising` / `hotfix` Contract Updates*: Updating assertions to track an explicitly approved external contract change.
     2. *`ebbing` D5 Behavioral Test Purification*: Removing or reshaping non-behavioral, change-detector, or duplicate tests itemized individually in the human-approved One-Way Door contract and backed by Two-Edit Litmus failure or `L0`/`L2` coverage proof.
     3. *`ebbing` D6 Incidental Scar Removal*: Replacing assertions that lock in an uncontracted incidental defect scar with assertions verifying the refined legitimate contract.
4. **Five-Rung Evidence Ladder**:
   Grade every verification, audit, and clean-room arbitration claim explicitly by its highest achieved rung:
   1. **Rung 1 — Verbal Claim**: Uncited assertion without artifact — **invalid as proof; discard**.
   2. **Rung 2 — Static Location (`file:line`)**: Verified citation to concrete source lines.
   3. **Rung 3 — Static Failure-Path Trace**: Step-by-step causal trace across verified code paths showing how an Invariant breaks.
   4. **Rung 4 — Executed Command or Automated Test**: Reproducible local command, static gate, or test output demonstrating pass or failure.
   5. **Rung 5 — Live Environment Reproduction**: End-to-end execution against the live built artifact or runtime environment.
   - **Evidence Floor**: Pre-approval read-only audits require at least **Rung 2–3** (and Rung 4 when a read-only probe is runnable). Domain II execution, Domain III verification, and clean-room arbitration findings require **Rung 4–5** — discard unexecuted speculation.

---

## Axis 4 — Reversibility-Proportional Safety & Anti-Regressive Loop

1. **One-Way Door $\perp$ Two-Way Door Classification**:
   Match review ceremony strictly to blast radius and reversibility:
   - **One-Way Door** (persistence or schema migrations, public API/CLI/config contracts, security/secrets/trust boundaries, concurrency/async/process lifecycle changes, multi-unit or cross-layer structural refactors, release/manifest upgrades):
     - Mandatory **independent read-only pre-approval blind audit** verifying all four axes (no heuristic leaked into Invariants; orthogonal unit splits; `Ablate ⊥ Harden` and Reuse-First Ladder checked; external objective oracle and executable `L0`–`L3` gates bound).
     - Explicit fail-closed semantics, rollback or recovery path, and resource bounds.
     - Negative and fault-injection tests proving failure boundaries hold under perturbation (for `ebbing` D5 test ablation or reshaping, One-Way Door verification uses Two-Edit Behavioral Test Litmus evidence plus `L0`/`L2` coverage proof rather than mechanically requiring fault-injection tests for deleted tests).
   - **Two-Way Door** (small, localized, single-unit reversible change inside existing contracts):
     - Fast **inline control-plane check** (`Steelman + Falsify`, `Ablate ⊥ Harden`, Four-Rung Reuse-First check, and concrete `L0`–`L2` gate binding) — omit ceremonial blind-audit delegation.
2. **Three-Layer Failure Semantics Separation**:
   - **Security, Auth, & Durable Writes**: Strictly **Fail-Closed** (abort cleanly, preserve integrity, never silently fall back to permissive or partial writes).
   - **Isolated Workers & Subprocesses**: **Let It Crash** inside clean fault-isolation boundaries (external worktrees, bounded liveness watchdogs, lossless rewind + `tide/quarantine/*` forensics).
   - **Non-Critical Auxiliary Helpers**: **Explicit Observable Degradation** (never silently swallow errors; surface clear degraded status without breaking core Invariants).
3. **Anti-Regressive Poka-Yoke Loop (Structural Fix Deletes Prose)**:
   - Whenever a recurring defect class or quarantine forensic pattern sinks into a deterministic `L0` static guard (type constraint, architecture test, or static lint rule), **immediately delete the duplicate manual prose reminder** from repository rules and protocol docs.
   - Retire superseded rules explicitly rather than stacking contradictory instructions — every surviving prose line must carry non-redundant signal.

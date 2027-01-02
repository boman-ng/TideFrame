# Engineering Axioms

## Axiom 1: Independence

- **Boundaries**. Validate inputs and narrow types at entrypoints. Keep domain logic independent of presentation and I/O drivers.
- **Cohesion and the Law of Demeter (LoD)**. Group responsibilities that change together. Communicate only with direct collaborators.
- **Deep Modules**. Hide necessary complexity behind small interfaces. Collapse pass-through wrappers and minimize the state callers must understand.
- **Root-Cause Alignment**. Restore the constraint where the violation originates. Remove downstream compensation, aliases, and exemptions that bypass it.

## Axiom 2: Information

- **Simplify before hardening**. Remove dead paths, redundant state, and obsolete abstractions before strengthening retained behavior.
- **Single Source of Truth (SSOT)**. Give each schema, contract, configuration setting, state transition, and route one authoritative definition.
- **YAGNI**. Design for demonstrated use cases. For negligible risks, record the trigger, impact, and rationale for `ACCEPT_RISK`.
- **Reuse first**. Inspect dependency manifests, existing tools, and actual callers. Establish the gap before implementing new code.
- **Hygiene**. Retire references, configuration, fixtures, and temporary artifacts with the concept they support. Leave only active paths for the next change.

## Operating Principles

- **Anti-Goodhart**. Judge success by observable outcomes. Treat LOC, coverage, and process completion as diagnostic signals only.
- **Near-Decomposability**. Keep strong interactions within a slice. Split independent work only across sparse, stable interfaces.
- **Executable acceptance**. Specify real inputs, an execution path, and an independently falsifiable expected result. Deriving the oracle from the implementation makes the check circular.
- **Characterization**. Every new or modified test must target a falsifiable production failure boundary. Reject tautologies that restate constants, enum values, or framework guarantees and mocks that dictate private call order. Verify observable contracts without mocking the core logic under test, freezing global clocks, or racing wall-clock sleeps.
- **Structural guards**. Protect enduring architectural boundaries. Use strict schema validation and reject negative-string tombstone assertions for retired keys or prose. Never fabricate missing contract fields or headers in test shims.

## Lower-Triangular Design Matrix

Read columns in order: Build -> Refactor -> Verify. An X marks a design parameter that affects the objective.

| Objective | Build | Refactor | Verify |
| --- | --- | --- | --- |
| Behavior conforms to the contract | X | 0 | 0 |
| Structure is simple and decoupled | X | X | 0 |
| Independent evidence supports safety | X | X | X |

## Evidence Levels

1. `L1` An unsupported assertion cannot establish a conclusion alone.
2. `L2` Cite a specific `file:line` or dependency source.
3. `L3` Trace a concrete input through every relevant branch to the outcome.
4. `L4` Execute a check or reproduce the behavior against real code and capture verifiable output.
5. `L5` Run the public entrypoint of the actual build artifact end to end and capture exit codes, metrics, or differences from ground truth.

## Double-Loop Reasoning and Conflict Adjudication

Single-Loop reasoning changes the implementation under a fixed premise. Double-Loop reasoning tests the premise that directs the fix. Seek a **Premise Counterexample**, a counterexample that breaks the inference from evidence to conclusion.

1. Introduce a port only for genuine external side effects or multiple concrete implementations. Call a deep module directly for internal logic with one implementation.
2. Isolate drivers with side effects. Reuse pure computation and validation libraries directly when resolving dependency and layering conflicts.
3. Identify the business or scientific invariant protected by legacy logic before deleting it. Preserve and test behavior supported by evidence. Otherwise remove the logic and its compatibility layer together.
4. Harden upstream constraints first or make invalid states unrepresentable. Apply Axiom 2 when mitigating a negligible risk would require another persistent service or a complex state machine.

# Greenfield Engineering Priors (Replaceable Taste Profile)

This standalone profile encodes default engineering preferences for greenfield work. It lives outside `plugins/tideframe/` so TideFrame imposes zero personal taste tax on external repositories.

> **Optional Global Mount**: Copy or link this file into your user-level agent profile (for example, under `~/.gemini/config/`) when you want these defaults available across new projects. Keep the TideFrame plugin bundle itself free of personal taste files.

## Precedence Rule

Always resolve conflicts using this strict hierarchy:

```text
Universal Verification Axioms > Target Repository Authoritative SSOT > Greenfield Engineering Priors
```

1. **Universal Verification Axioms** always win. No engineering preference may weaken verification independence, reversibility checks, or zero-trust proof.
2. **Target Repository Authoritative SSOT** (existing repository architecture, lint/type gates, `AGENTS.md`, and documented contracts) overrides every prior in this file.
3. **Greenfield Engineering Priors** apply only when the target repository leaves a design dimension unconstrained.

---

## 1. System & Module Architecture

- **Clean / Hexagonal Architecture**: Keep domain rules and core logic independent of transport, storage, UI, and external host runtimes. Route all I/O through explicit ports and thin adapters.
- **Modular Monolith & Single-Binary First**: Start with a cleanly partitioned modular monolith or self-contained single binary. Avoid premature microservices and distributed network hops until real scaling, deployment, or fault-isolation boundaries force extraction.

## 2. Programming Style & Abstraction Discipline

- **Composition over Inheritance**: Favor small composable components and interfaces over deep class hierarchies.
- **Explicit Dependency Injection**: Pass collaborators explicitly through constructors or function parameters. Reject hidden global singletons and ambient service locators.
- **Ousterhout Deep Modules**: Design modules with narrow, simple interfaces that hide substantial implementation complexity. Reject shallow pass-through wrappers that add indirection without abstraction leverage.
- **Explicit FSM & Algebraic Data Types**: Model lifecycles with explicit finite state machines and tagged unions/sum types so illegal states become unrepresentable.
- **Pure-First Core Logic**: Keep transformations, planning, and decision logic pure and deterministic. Push clocks, randomness, filesystem access, and network I/O to outer adapter edges.

## 3. Types, Data & State Modeling

- **Strict Static Typing**: Enable strict type checking across host codebases. Reject unchecked `Any` escapes and rule-suppression comments.
- **Parse, Don't Validate**: Parse untrusted boundary payloads into validated domain types once at the edge instead of scattering defensive checks through core logic.
- **Immutability by Default & SSOT**: Prefer immutable values and a single authoritative source of truth for each fact. Derive secondary views rather than synchronizing duplicate mutable state.
- **Declarative Schema-First Modeling**: Define external contracts and configuration with explicit declarative schemas first. Select storage engines (for example, SQLite WAL, relational databases, object stores, or flat files) according to the domain's actual concurrency and access profile rather than one-size-fits-all dogma.

## 4. Error Handling, Concurrency & Failure Semantics

- **Structured Concurrency & Non-Blocking Async**: Bind concurrent task lifetimes to explicit lexical scopes so cancellation and shutdown remain deterministic. Never block an async event loop with synchronous I/O.
- **Idempotency & Atomic State Transitions**: Design mutating operations for safe retry and commit durable state changes atomically (transactions or temp-file-plus-rename).
- **Explicit Backpressure & Sanitized Structured Telemetry**: Bound queues, worker pools, and external calls with explicit backpressure and timeouts. Emit structured telemetry that strips credentials, tokens, and raw host paths.
- **Three-Layer Failure Separation** (resolving the fail-closed vs. resilience tension):
  1. **Fail-Closed** for security boundaries, authorization, schema/config parsing, and persistent writes: reject invalid or ambiguous inputs immediately; never silently bypass or corrupt state.
  2. **Let It Crash** for isolated, supervised worker processes with clean restart boundaries: let supervisors recover cleanly instead of burying inconsistent state under catch-all handlers.
  3. **Explicit Observable Degradation** for non-critical helpers and optional enrichments: fall back cleanly while emitting visible structured degradation signals, never silent swallowing.

## 5. Interface, Config & Interaction Design

- **Explicit over Implicit for Security, Precedence & Cutoffs**: Require explicit declarations for trust boundaries, configuration precedence, and hard operational limits. Reject hidden fallback defaults on security-sensitive paths.
- **`0600` Secret Isolation**: Store credentials, keys, and webhook URLs exclusively in dedicated owner-only (`0600`) secret files or secret stores. Mask secret values across APIs, logs, and user-facing reports.
- **Progressive Disclosure & Human / `--json` Dual Output**: Keep default CLI and UI views concise and scannable while offering stable machine-readable `--json` output for automation.
- **Principle of Least Astonishment (POLA)**: Make command behavior, exit codes, and side effects predictable from their names and flags.
- **Small Orthogonal API Surface**: Expose a compact set of composable primitives instead of overlapping flags or redundant aliases.
- **Domain Presets Without Indefinite Legacy Shims** (resolving the ergonomics vs. explicitness tension): Provide clear, documented domain presets for routine ergonomics, while refusing to carry indefinite backward-compatibility shims for retired designs.

## 6. Build, Test & Delivery Engineering

- **Hermetic, Reproducible Deliverables**: Pin toolchains and dependencies so clean-environment builds produce deterministic artifacts.
- **Left-Shift Test Pyramid with Real Lightweight Doubles**: Run fast static, schema, and unit checks before heavier integration suites. Test hexagonal external ports using real lightweight doubles (temp directories, in-memory stores, hermetic port stubs) instead of mocking core logic or freezing global clocks.
- **Local-First & Zero Vendor Lock-In**: Ensure core build, test, and verification loops execute completely offline on a local workstation without mandatory cloud control planes.
- **Content-Addressed Provenance**: Bind release and preview attestations to content-addressed digests (such as Git tree hashes or artifact checksums) for reproducible verification.
- **Human Experiential Final Gate** (resolving the automation vs. sovereignty tension): Automate build, verification, and preview packaging end-to-end, while keeping final `main` promotion and external deployment gated on explicit human experiential approval—never unattended auto-deploy to `main`.

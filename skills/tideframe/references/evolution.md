# Recursive Self-Improvement (RSI)

Evolve `tideframe` through human-triggered, harnessing-level recursion over real execution trajectories while keeping model weights fixed and always-on context minimal.
Never run RSI unprompted during ordinary delivery. Load and apply this protocol only when the human operator initiates retrospective review or skill evolution.

## 1. The Six Orthogonal Extremes

Evaluate every diagnosis and proposed change against six mutually independent state variables. A valid improvement advances at least one extreme without degrading any other.

1. **Extreme Ontological Minimalism** (*Target Artifact Structure*)
   Ablate before hardening. Prefer native runtime and dependency primitives over custom code. Enforce SSOT, deep modules with narrow interfaces, and code-as-fact without redundant commentary, dead paths, compensating patches, or tombstone guards. Require a [Net-Simplicity Proof](prompt_contracts.md#2-structural-reviewer).
2. **Extreme Empirical Falsifiability** (*Behavioral Truth and Closure Depth*)
   Process completion never implies outcome correctness. Falsify behavior through real outer entrypoints (`R4`/`R5`), reject low-likelihood speculative alarms that induce defensive bloat, and trip double-loop premise inspection when single-loop fixes fail to eliminate root causes permanently.
3. **Extreme Cognitive Precision** (*Inter-Agent Epistemic Signal*)
   Treat names as decompression pointers into pretrained model priors. Use canonical domain-standard English terminology, separate lifelong invariants from transient task state, supply zero-trust clean context stripped of author self-assessment, and forbid silent model fallback.
4. **Extreme Kinetic Convergence** (*Coordination Dynamics*)
   Route work to the lightest risk-proportional track, maintain Coordinator altitude, eliminate redundant gate reruns, and optimize for **Minimum-Round Root-Cause Convergence** over raw node counts, LOC volume, or multi-round single-loop whack-a-mole.
5. **Extreme Operational Hermeticity** (*Execution Sandbox Boundary*)
   Isolate and reclaim all execution side effects across Git worktrees and branches, private `0700 $RUN_DIR` directories, shared environments, OS process trees, transient cgroup scopes, and network ports. Leave live services and repositories untouched and residue-free.
6. **Extreme Humane Sovereignty** (*Human–System Coupling*)
   Serve both human counterparts coherently: deliver deference, single-locus clarity, sacred work protection, and psychophysical calm across human-facing surfaces (see [human_taste_axioms.md](../extensions/human_taste_axioms.md) when active), and give the human commander three-second causal legibility (`Voyage Log`), local reversible autonomy, and candid blind-spot disclosure that expands the Zone of Proximal Development (ZPD).

## 2. Four-Step Human-Driven Protocol

### Step 1 · Trajectory Forensics and the `KEEP_BASE` Gate

- Initialize a private `0700` `$RUN_DIR` before inspection.
- Inspect primary execution artifacts: `.agent/voyages/*.html`, `$RUN_DIR/*.md` reports, delegated subagent thread trajectories, and repository commit history.
- Delegate read-only metric extraction across multiple voyages to a `Scout` under the [Model Routing Matrix](../SKILL.md#model-routing-matrix). Consult the `Double-Loop Advisor` when recurring multi-round stalls suggest a flawed coordination premise.
- Isolate concrete **Divergence Points**: single-loop tails (`N > 2` rounds), escaped production defects, false-positive churn, redundant gate/token burn, or sandbox leaks.
- **Enforce `KEEP_BASE` / `NO_ENTRY`**. Adaptation unsupported by concrete trajectory contrast is a regression that taxes context for zero gain. If no transferable divergence exists, return `NO_ENTRY` and leave the skill unchanged.

### Step 2 · Six-Extreme Attribution and Goldilocks Generalization

- **Separate `INV` from `DOM`**. Route workspace, toolchain, or domain-specific facts (`DOM`) to repository documentation (`AGENTS.md`, `docs/`); admit only universal, stack-agnostic coordination mechanics (`INV`) into this skill.
- **Grade causal attribution honestly**. Classify observed interventions or candidate mechanisms as `helped`, `hurt`, `no observed effect`, or `confounded` (when concurrent edits or single unisolated runs prevent clean attribution). Never promote a rule resting solely on `confounded` evidence.
- **Shape each candidate at the Goldilocks transfer level** (`Cue -> Operation -> Evidence`):
  - **Cue**: structural shape of the situation that triggers the rule across unrelated repositories. Reject project-specific nouns, hostnames, and framework quirks (too narrow) and vacuous exhortations such as *"be thorough"* (too generic).
  - **Operation**: exact modification to a named skill component and its falsifiable behavioral effect.
  - **Evidence**: cited voyage node, thread trajectory, or failure interval, paired with the governed Extreme(s).

### Step 3 · Cheapest Effective Surface Routing

Prose added to always-on instructions is paid on every turn and degrades instruction adherence. Route each validated operation to the lowest-cost effective component surface:

| Divergence or Failure Shape | Target Component Surface |
| --- | --- |
| Deterministic mechanical parsing, filtering, integration, staging, or hygiene enforcement | `scripts/<name>.py` |
| Optional surface-specific or specialized capability agent and its evaluation axioms | `extensions/<name>.md` (loaded on demand) |
| Situational, phase-specific, or single-role multi-step procedure | `references/<name>.md` (loaded on demand) |
| Core role input/output schema, exit state, or evidence boundary | `references/prompt_contracts.md` |
| Track selection, phase topology, circuit breakers, or core model routing | `SKILL.md` (always-on; last resort) |

### Step 4 · Stateless Compaction, Human Approval, and Lightweight Verification

1. **Stateless Compiled Genome**. Write the structured upgrade proposal (`ID`, `Extreme`, `Cue`, `Proposed Operation & Surface`, `Evidence & Attribution`, `Net Entropy Delta`) to `$RUN_DIR/rsi-proposal.md` and present a concise summary table to the human commander. Pause for explicit approval before mutating existing workflow rules or scripts. Never maintain an append-only `LESSONS.md` or historical ledger inside `.agent/`; compile approved lessons directly into active components and delete or subsume superseded clauses.
2. **Gitignore-Aware Atomic Snapshot**. Resolve the skill root with `realpath` before snapshotting, since `.agent/skills/tideframe` may be a git-ignored symlink into the backing repository. Copy the resolved directory's contents to `$RUN_DIR/base-skill/` before applying approved edits in place.
3. **Lightweight Self-Check** (no ceremonial reviewer dispatch required):
   - Run static checks and CLI `--help` or smoke probes on modified `scripts/*.py` with `PYTHONDONTWRITEBYTECODE=1`.
   - From the resolved skill root, if `../../scripts/validate.py` exists in the backing TideFrame repository, run `python3 -B ../../scripts/validate.py` and `python3 -B -m unittest discover -s ../../tests -v`.
   - Scan `SKILL.md`, `references/*.md`, and `extensions/*.md` for domain or single-stack leaks, broken relative links, and internal contradictions against `$RUN_DIR/base-skill/`.
   - Remove any `__pycache__` or scratch residue from the resolved skill root and `.agent/` and report the verified net line and concept delta.

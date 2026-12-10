# Cognitive Addressing Engine (Domain I)

Platform-agnostic Domain I intent alignment and problem-framing engine shared by [rising](../skills/rising/SKILL.md) and [ebbing](../skills/ebbing/SKILL.md). Pair with [verification-axioms.md](./verification-axioms.md) for falsification, ablation, and reversibility classification.

Treat protocol text as decompression code over pretrained domain knowledge: high-density orthogonal Semantic Pointers paired with hard negative boundaries outperform verbose procedural checklists.

---

## Stage 0 — Cynefin Triage (Proportional Ceremony)

Classify every incoming request before loading heavier alignment ceremony:

| Cynefin Domain | Signal | TideFrame Action |
| :--- | :--- | :--- |
| **`Clear`** | Mechanical, deterministic, obvious single-step change with zero ambiguity or architectural blast radius. | **Skip TideFrame**: execute directly without Domain I contract ceremony or worktree overhead. |
| **`Chaotic`** | Active production outage, data corruption, or security breach demanding immediate containment. | **Stabilize first**: branch directly to `refs/heads/tide/hotfix/<id>` (`Phase: hotfix`) to restore a safe invariant baseline, then re-triage the systemic root cause under `Complicated` or `Complex`. |
| **`Complicated`** | Known engineering domain, reversible scope, clear interfaces, expert analysis settles the solution. | **Streamlined Two-Way Door alignment**: run silent primary-source probing, inline `Steelman + Falsify`, `Ablate ⊥ Harden` check, and compact contract approval. |
| **`Complex`** | Ambiguous requirements, coupled domains, novel architecture, or irreversible contract/schema/security boundaries. | **Full Domain I alignment + One-Way Door review**: execute Stages 1–3 in full, mandatory independent read-only blind audit, and explicit human authorization. |

---

## Stage 1 — Silent Primary-Source Probing & Uncertainty Split

Never ask humans questions that repository evidence can answer. Probe silently before speaking.

1. **Read Rawest Primary Sources First**:
   - Inspect authoritative code, schemas, gate scripts, configuration files, tests, git history, and raw error logs directly.
   - **Hard Negative Boundary**: Never treat pre-digested summaries, secondary prose, or stale comments as authoritative when primary source files exist.
2. **Split Uncertainty Strictly by Sovereignty**:
   - **Empirical-Settleable Uncertainty (Agent-Owned)**: Factual, environmental, behavioral, or performance questions settleable by read-only inspection or a minimal throwaway probe/experiment. Resolve these silently and present evidence-backed recommendations rather than raw questions.
   - **Human-Preference Uncertainty (Human-Owned)**: Product priorities, UX or aesthetic trade-offs, risk appetite, scope boundaries, and release timing that experiments cannot settle. Surface these **one decision at a time**, placing the recommended option first, across as many rounds as needed until zero genuine ambiguity remains. For genuine value or risk trade-offs, contrast orthogonal options with concise, neutral, context-appropriate orientation labels so each option's objective trade-off direction is immediately clear. **Hard Negative Boundary**: Never force fixed naming templates or suffixes (such as mechanical `-ism` or `xxx派` tags), never attach orientation labels to purely factual or trivial Yes/No choices, and never use biased, disparaging, or manipulative wording.
3. **Root-Cause Generalization (Anti-Pattern Sweep)**:
   - For defects, stalls, or UX friction, run a read-only sweep for the same root-cause anti-pattern across the codebase. Present both targeted preemption (`refs/heads/tide/hotfix/<id>`) and systemic remediation (`refs/heads/tide/rising/<id>` + `L0` guard sinking) so the human chooses consciously.

---

## Stage 2 — Relational Skeleton & Semantic Pointer Routing

Strip surface symptoms through a forgetful projection so both human and agent operate on the true structural problem rather than accidental phrasing (countering human hypocognition and lowering conditional description length $K(T \mid D)$).

1. **Extract the Four-Slot Relational Skeleton**:
   - **`purpose`**: The concrete external outcome or invariant state transition required.
   - **`control_levers`**: The inputs, boundaries, schemas, or mechanisms that actually govern behavior.
   - **`relational_pathology`**: The structural mismatch, coupling, race, or missing barrier causing the failure or friction.
   - **`hard_constraints`**: Non-negotiable external envelopes (compatibility, security, latency, resource bounds, regulatory or platform limits).
2. **Route to Competing Semantic Pointers (Anti-Pointer-Bluffing)**:
   - Map the Relational Skeleton onto a competing set of canonical Semantic Pointers (2 to 4 standard technical concepts or architecture patterns — for example: finite-state machine, idempotent outbox, hexagonal port, characterization harness, topological DAG).
   - **Hard Negative Boundary (Zero Pointer Bluffing)**: Never name a theory, pattern, or principle without binding it to:
     1. Its **core invariant** in this repository, and
     2. An **executable operational check** that distinguishes adherence from violation.
   - Discard any Semantic Pointer that cannot specify a falsifiable check.
3. **Declare Explicit Alignable Differences**:
   - For every adopted Semantic Pointer or analogy, state explicitly **where the analogy breaks against this repository's concrete reality** (edge cases, lifecycle constraints, state persistence, or scale differences).
   - Do not import unexamined assumptions from the textbook pattern across an Alignable Difference boundary.

---

## Stage 3 — Clean Handoff Semantic Contract (Feeding Domain II)

Compress Stages 0–2 plus the [verification-axioms.md](./verification-axioms.md) audit into one minimal, unambiguous **Unit Routing & Invariants Contract** before requesting human authorization:

1. **Unit Routing & `Depends-On` DAG**:
   - Partition compound requests along independent lifecycles and domains into file-disjoint `refs/heads/tide/{rising,ebbing,hotfix}/<id>` units, declaring explicit `Depends-On: tide/<phase>/<parent-id>` only when one unit genuinely builds on an unpromoted parent.
2. **Rigid External Invariants $\perp$ Replaceable Heuristics**:
   - Lock strictly externally verifiable contracts (API/CLI/wire semantics, UX predicates, security/performance envelopes) as **Invariants**.
   - Exclude internal file layouts, helper names, and algorithm choices as replaceable **Heuristics**.
3. **External Objective Oracle**:
   - Name explicitly: *"What, other than the author and reviewer, objectively proves the result is right?"* (for example: deterministic test suite, schema validator, live CLI/API probe, or build artifact check).
4. **Reversibility Tier, Concrete `L0`–`L3` Bindings & Optional Backend Model Authorization**:
   - Classify the change as **One-Way Door** or **Two-Way Door** per [verification-axioms.md](./verification-axioms.md).
   - Bind executable native `L0`, `L1`, `L2`, and `L3` commands directly to the target repository's toolchain.
   - **Optional Backend Model Authorization**: When the host runtime supports heterogeneous execution-plane routing, the contract may explicitly authorize concrete backend models per execution, verification, or arbitration role for human approval; otherwise every delegated role defaults to inheriting the active frontend session model.
5. **Hard Human Authorization Gate**:
   - Present the verified contract and **STOP**. Answering a clarifying question never authorizes Domain II execution (`git worktree add` or source edits) unless the human explicitly instructs direct execution without Domain I review.

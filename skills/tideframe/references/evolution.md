# Workflow Evolution

Use this protocol only when a human requests a retrospective or workflow change. Never run it unprompted during ordinary delivery.

## Six Evaluation Dimensions

Require evidence of improvement in at least one dimension without regression in the others.

1. **Structural Simplicity**. Apply the [engineering axioms](axioms.md) and require a [Net-Simplicity Proof](contracts.md#2-structural-reviewer).
2. **Empirical Falsifiability**. Test claimed outcomes against independent expectations under the [Public-Entrypoint Rule](contracts.md#4-runtime-verifier). Cite [L4 or L5 evidence](axioms.md#evidence-levels).
3. **Epistemic Precision**. Use standard names, separate enduring constraints from task state, and keep author judgments out of fresh reviews. Check for silent routing changes.
4. **Convergence Efficiency**. Compare rounds to root-cause closure, redundant gates, and unnecessary dispatches at comparable risk.
5. **Operational Hermeticity**. Check worktrees, branches, private directories, shared environments, process trees, scopes, and ports for leaks or effects on live services.
6. **Human Ergonomics and Control**. Check user-facing flows against [ux_guidelines.md](../extensions/ux_guidelines.md). Can the operator follow cause and effect in the Execution Trace at a glance, identify blind spots, and retain control of irreversible choices?

## Inspect Execution Records

Create a private `0700` `$RUN_DIR`. Compare Execution Trace nodes in `.agent/traces/*.html`, run reports, delegated threads, and commit history. For multiple runs, use a read-only [Scout](../SKILL.md#model-routing-matrix). Consult the [Premise Advisor](contracts.md#6-premise-advisor) for recurring stalls.

Locate a concrete divergence such as an escaped defect, repeated fixes, false alarms, redundant checks, or leaked processes. Keep the baseline (`KEEP_BASE`) and return `NO_ENTRY` if no transferable contrast exists.

## Transferable Rule Scope

Choose the narrowest effective home.

- `INV` covers universal coordination. Put design principles in [axioms.md](axioms.md), role procedures in [contracts.md](contracts.md), and routing and phase transitions in [SKILL.md](../SKILL.md).
- `MOD` calibrates one model in `references/models/<model>.md`.
- `DOM` keeps repository, toolchain, and domain facts in the target repository's `AGENTS.md`.

**Meta-Abstraction Gate**. Admit a `MOD` rule only for an enduring cognitive tendency across unrelated repositories and tasks. Exclude role names and patches tied to specific tools, flags, or incidents. Re-audit the profile whenever the routed model version changes.

Express each rule as `Cue -> Operation -> Evidence`.

- **Cue**. Identify a recognizable trigger across unrelated repositories.
- **Operation**. Name the component, exact change, and observable result that could disprove its value.
- **Evidence**. Cite a node, thread, or failure interval and affected dimensions. Grade attribution as `helped`, `hurt`, `no observed effect`, or `confounded`. Concurrent changes or an uncontrolled run alone cannot justify promotion.

Automate deterministic checks in scripts and put optional surface behavior in extensions.

## In-Place Rule Compaction

1. Write `$RUN_DIR/evolution-proposal.md` with ID, dimension, cue, proposed operation and location, evidence, attribution, and expected complexity change. Present a summary table and obtain explicit human approval before editing.
2. From the target repository, resolve `skill=$(realpath .agent/skills/tideframe)` to follow an ignored symlink. Snapshot the resolved contents with `mkdir "$RUN_DIR/base-skill" && cp -a "$skill/." "$RUN_DIR/base-skill/"` before changing the backing files.
3. Replace or remove superseded clauses in place. Never accumulate an append-only `LESSONS.md` or workflow ledger.
4. Smoke-test changed scripts with `python3 -B`. From the resolved skill root in the backing TideFrame repository, run the lightweight self-check below. Compare links, terminology, and portability with the snapshot. Remove generated caches and scratch files and report net line and concept changes.

```sh
cd "$skill/../.." &&
uv run ruff check &&
uv run ruff format --check &&
uv run pyright &&
uv run python3 -B scripts/validate.py &&
uv run python3 -B -m unittest discover -s tests -v
```

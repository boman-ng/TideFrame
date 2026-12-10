# Google Antigravity (AGY) Runtime Adapter

Thin hexagonal runtime adapter binding the portable `tideframe` core ([rising](../skills/rising/SKILL.md), [ebbing](../skills/ebbing/SKILL.md), [promote](../skills/promote/SKILL.md), [cognitive-addressing.md](./cognitive-addressing.md), [verification-axioms.md](./verification-axioms.md), [synthesis-kernel.md](./synthesis-kernel.md), and [git-channels-and-gates.md](./git-channels-and-gates.md)) onto official Google Antigravity (`agy`) CLI and runtime primitives (`swarm`, `invoke_subagent`, `run_workflow`, `schedule`, and `plugin`).

Context window compaction belongs strictly to the host harness or human.

---

## 1. Domain I Alignment, `run_workflow` Read-Only Fan-Out & CLI-Safe Bindings

- **Interactive Alignment (`/grill-me` + `ask_question`)**: Probe primary sources silently first to resolve empirical questions. Surface remaining human-preference decisions one at a time via `ask_question` (recommended option first prefixed with `(Recommended)`), applying [cognitive-addressing.md](./cognitive-addressing.md) Stage 1.2 orientation labels for genuine trade-offs and plain text for trivial yes/no or open-ended prompts.
- **High-Fan-Out Read-Only Discovery (`run_workflow`)**: For multi-file or multi-angle read-only sweeps (such as Ebbing hotspot inspection or Rising anti-pattern sweeps), prefer native `run_workflow` aggregating structured JSON via `schema`-validated `finish` (`flash` / `flash_lite` tiers permitted per official `run-workflow` spec). Enforce read-only prompt boundaries and restrict `trajectory()` strictly to the Coordinator's own conversation — never read any worker's `transcript.jsonl`.
- **Contract Artifact & Reversibility-Proportional Audit**: Write the normalized **Unit Routing & Invariants Contract** as a reviewable Markdown artifact (inspected via `/artifact`):
  - **One-Way Door**: Default to one independent read-only `invoke_subagent(..., TypeName="research")` (inheriting the session model without starting a `swarm`) returning a structured objective schema (`verdict` + Rung 2–4 `file:line`-cited findings) across all four verification axes of [verification-axioms.md](./verification-axioms.md). When the human explicitly names a cross-family audit model, spawn one fresh read-only `swarm{action: "add", model: ...}` worker (never `fork`) with the same objective schema. Converge every blocking finding before presenting the contract.
  - **Two-Way Door**: Perform the 4-axis steelmanning, falsification, `Ablate ⊥ Harden`, and reuse check inline in the Coordinator without spawning a blind-audit subagent.
- **Hard Human Authorization Gate**: Answering a clarifying `ask_question` never authorizes Domain II (`git worktree add` or source edits). Wait for explicit user approval of the Contract Artifact unless direct execution without Domain I review was explicitly requested.
- **Live Checklist (`update_steps`)**: Drive `update_steps` across multi-step synthesis, preview closure, and promotion runs (exact step count matching distinct phases; updated in parallel with tool calls; all steps marked `done` before the closing reply).
- **CLI-Safe Navigation & URI Guardrails**:
  - Recommend CLI slash shortcuts (`/grill-me`, `/artifact`, `/plugin`) rather than desktop-only UI controls.
  - Key Customizations UI links strictly on the install directory segment (`dir = (.path | split("/") | last)` from Language Server `GetAllPlugins` filtered via `jq` — never read `GetAllPlugins` unfiltered and never key on `plugin.json`'s `name`): `` `[<name>](customization://<dir>)` ``.
  - Never emit unhandled `plugin://` or `plugins://` links, never hand-edit `<configDir>/config.json`, and never call restricted state-mutation RPCs (`JetboxWriteState`, `DeletePlugin`, `InstallCustomization`) from `run_command`.

---

## 2. Strict Control-Plane Coordinator, Native `swarm` Delegation & Clean-Room Overlay

### Default Skill-Authorized `swarm`

This adapter **explicitly instructs** the agent to activate AGY `swarm` by default when entering delegated TideFrame execution (Domain II synthesis/compaction, delegated Domain III `L3` runs, user-named cross-family audits, or clean-room arbitration) — satisfying AGY's `swarm` rule (*"a skill you read explicitly instructs you to call it"*) with no manual `/swarm` needed.

- **Non-Swarm Fallback**: In environments without `swarm`, execute directly in an external `git worktree` (and use `run_workflow` `parallel` + `workspace="share"` anchored on `refs/heads/tide/shards/<phase>/<id>-shard-<k>`, or `invoke_subagent` with pre-created external worktrees — **never `workspace="branch"`**, whose isolated object store discards unpushed commits on exit).

### Strict Control-Plane Coordinator & Board Signal Contract

In interactive AGY sessions, the Coordinator operates strictly as the **control plane**:

- **Forbidden in Coordinator**:
  - **NEVER** edit repository source code, tests, or build configs directly.
  - **NEVER** run Domain III `L3` suites or artifact builds inline inside the Coordinator turn.
  - **NEVER** read any worker's raw `transcript.jsonl` or accept Rung 1 prose summaries as proof.
- **Owned by Coordinator**:
  - Human interaction, Domain I contract authoring, worker briefing, lightweight direct objective sensing (`git rev-parse`, `git cat-file -t`, `git log -1 --format=%B`, `git diff`, test-assertion diff inspection, reading `dist/preview-manifest.json`), and authorized atomic Git ref advances (`L4` `--ff-only`, `park`, `resume`, `discard`).
- **Board Signal Schema (`read_board`)**: Every worker brief defines the exact objective fields allowed on the public board (unit ID, branch ref, commit/tree SHA, gate status, artifact checksum, or log file path; Rung 2–4 or Rung 4–5 evidence for audits/arbitration). Full logs write to disk; never dump inline logs or narrative filler onto the board.

### Native `swarm` Delegation & Three Orthogonal TideFrame Overlays

Routine `swarm` communication hygiene, multi-worker coordination, and multi-worker `monitor`/`verifier` thresholds defer directly to the active AGY native `swarm` skill without restatement. TideFrame adds strictly three orthogonal overlays plus the Domain III persistence boundary:

1. **Single Cohesive Unit Roster & Worktree Topology**:
   - *Cohesive single unit* $\rightarrow$ `1` task worker in an external `tide/<phase>/<id>` worktree (omit `monitor` and separate `verifier`).
   - *Multiple orthogonal `tide/<phase>/<id>` units* $\rightarrow$ one worktree-anchored worker per orthogonal unit (`workspace: "share"` or pre-created external worktree on `<main_repo>`), each committing onto `refs/heads/tide/<phase>/<id>` before `kill`.
   - *Interface-first intra-unit shards* ($k \ge 2$ modules) $\rightarrow$ commit `L0`-verified `<interface_sha>` on `refs/heads/tide/<phase>/<id>`, dispatch one worker per disjoint shard on **`refs/heads/tide/shards/<phase>/<id>-shard-<k>`** with explicit file whitelists and isolated caches, merge back onto `refs/heads/tide/<phase>/<id>`, and idempotently delete all `refs/heads/tide/shards/<phase>/<id>-shard-*` refs on both convergence and quarantine rollback.
2. **Clean-Room Isolation Carve-Out**:
   - For blind auditors and Double-Loop clean-room arbitrators, **never** use `fork`, **never** pass a stuck worker's narrative board `#seq` or conversation history, and **never** warm-reuse a quarantined author. Supply strictly objective Rung 4–5 forensic artifacts (`tide/quarantine/<phase>/<id>` diff, raw gate log, and Domain I Invariants).
3. **Turn-1 Minimal Launch & Turn-2+ Silent Autonomous Closure**:
   - In Turn 1, launch the delegated swarm cleanly and emit the exact `open_board` line on its own line.
   - From Turn 2 onward, drive the Domain II $\rightarrow$ Domain III pipeline silently via `swarm_wait`, `update_steps`, and `swarm_pane` (load `swarm_pane` when present in `<skills>` and omit `narrator` unless explicitly requested; add `narrator` omitting `model` only when `swarm_pane` is absent and `swarm_narrator` is present) until the verified `Preview Artifact` and `<TREE_SHA>` attestation are ready.
4. **Delegated Domain III `L3` Runner Persistence Boundary**:
   - Delegate `preview` recomposition, shared-contract `L3` verification, `Preview Artifact` build, and `<TREE_SHA>` attestation to a dedicated external-worktree worker sharing `<main_repo>`'s Git object store (**NEVER `workspace: "branch"`**).
   - Persist `dist/preview-manifest.json` and `Preview Artifact` outside the ephemeral preview worktree, assert `test "$(git cat-file -t "${TREE_HASH}")" = "tree"`, write `refs/heads/preview` and `refs/notes/tideframe-attestations` **before** reclaiming the worktree and before `swarm{action: "kill"}`, and reclaim the preview worktree on both pass and fail.
   - Verify `preview`, `preview^{tree}`, `refs/notes/tideframe-attestations`, and `dist/preview-manifest.json` directly in the Coordinator, `kill` finished task workers, post one unaddressed `[done] <summary>` line (no `@`), and confirm zero leftover shard refs or worktrees before reporting.

---

## 3. Contract-Authorized Concrete Model Routing (Fail-Closed Default)

1. **Fail-Closed Inherit Default**: Unless concrete target models are explicitly approved in the out-of-repo Domain I contract or the user's prompt, omit `model` (`"inherit"`) across `swarm{action: "add"}` and `invoke_subagent` for every role — including routine synthesis, `L3` runners, blind audits, arbitrators, and `monitor` (`monitor` always omits `model`).
2. **Contract-Authorized Heterogeneous Routing**: When heterogeneous execution-plane or verification-plane routing is needed, query `swarm{action: "models"}` in Domain I and list the concrete target model per role in the out-of-repo Contract Artifact for explicit human approval (keeping repository files free of concrete model names). If an authorized model exhausts quota or capacity at runtime, fail closed back to inheriting the active session model.
3. **Strict `swarm{action: "model"}` Boundary & Clean-Room Arbitration**:
   - Reserve in-place `swarm{action: "model", name, model}` strictly for **quota/capacity exhaustion** or an **explicit user request** (preserving state and reporting the reason) — never use it to break reasoning deadlocks.
   - When a worker trips `refs/heads/tide/quarantine/<phase>/<id>`, spawn a **fresh clean-room arbitrator** (on the contract-authorized cross-family model when approved and available, otherwise fresh session-inherited) under the §2 Clean-Room Isolation Carve-Out.
4. **Delivery Sovereignty (`local-only`)**: Keep all Domain II/III Git mutations strictly `local-only`, terminating at the verified local `Preview Artifact` + `<TREE_SHA>` attestation; `L4` advancement of `refs/heads/main` and remote `push` occur solely post-`L3` via explicit `promote` authorization.

---

## 4. Mandatory Liveness Hygiene (Anti-Hang Watchdogs)

- **Command-Level Liveness**: Require every worker brief to set `NotificationTimeoutSeconds` on potentially blocking `run_command` calls (tests, builds, network probes) so silent OS deadlocks trigger diagnostic sampling (`ps`, log tail, teardown) rather than indefinite hangs.
- **Coordinator-Level Liveness**: Rely on `swarm_monitor` across multi-worker swarms; for single-worker or non-swarm async runs, arm a parent `schedule` timer to detect silent hangs and transition unrecoverable stalls to `tide/quarantine/<phase>/<id>`.

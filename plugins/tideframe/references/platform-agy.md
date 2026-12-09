# Google Antigravity (AGY) Runtime Adapter

Thin hexagonal runtime adapter binding the portable `tideframe` core ([rising](../skills/rising/SKILL.md), [ebbing](../skills/ebbing/SKILL.md), [promote](../skills/promote/SKILL.md), [cognitive-addressing.md](./cognitive-addressing.md), [verification-axioms.md](./verification-axioms.md), [synthesis-kernel.md](./synthesis-kernel.md), and [git-channels-and-gates.md](./git-channels-and-gates.md)) onto official Google Antigravity (`agy`) CLI and runtime primitives (`swarm`, `invoke_subagent`, `run_workflow`, `schedule`, `automation`, and `plugin`).

Context window compaction belongs strictly to the host harness or human.

---

## 1. Domain I Alignment, Reversibility-Proportional Audit & CLI-Safe Bindings

- **Interactive Alignment (`/grill-me` + `ask_question`)**: Probe primary sources silently first to resolve empirical questions. Surface remaining human-preference decisions one at a time via `ask_question` (recommended option first prefixed with `(Recommended)`), using plain text for trivial yes/no or open-ended prompts.
- **Contract Artifact & Reversibility-Proportional Audit**: Write the normalized **Unit Routing & Invariants Contract** as a reviewable Markdown artifact (inspected via `/artifact`):
  - **One-Way Door**: Invoke one independent read-only `research` subagent (`invoke_subagent(..., TypeName="research")`) with a structured objective schema (`verdict` + Rung 2–4 `file:line`-cited findings) to blind-audit all four verification axes of [verification-axioms.md](./verification-axioms.md); converge every blocking finding before presenting the contract.
  - **Two-Way Door**: Perform the 4-axis steelmanning, falsification, `Ablate ⊥ Harden`, and reuse check inline in the Coordinator without spawning a blind-audit subagent.
- **Hard Human Authorization Gate**: Answering a clarifying `ask_question` never authorizes Domain II (`git worktree add` or source edits). Wait for explicit user approval of the Contract Artifact unless direct execution without Domain I review was explicitly requested.
- **Live Checklist (`update_steps`)**: Drive `update_steps` across multi-step synthesis, preview closure, and promotion runs (exact step count matching distinct phases; updated in parallel with tool calls; all steps marked `done` before the closing reply).
- **CLI-Safe Navigation & URI Guardrails**:
  - Recommend CLI slash shortcuts (`/grill-me`, `/artifact`, `/plugin`, `/automation`) rather than desktop-only UI controls.
  - Key Customizations UI links strictly on the install directory segment (`dir = (.path | split("/") | last)` from Language Server `GetAllPlugins` filtered via `jq` — never read `GetAllPlugins` unfiltered and never key on `plugin.json`'s `name`): `` `[<name>](customization://<dir>)` ``.
  - Never emit unhandled `plugin://` or `plugins://` links, never hand-edit `<configDir>/config.json`, and never call restricted state-mutation RPCs (`JetboxWriteState`, `DeletePlugin`, `InstallCustomization`) from `run_command`.

---

## 2. Strict Control-Plane Coordinator, Default `swarm` & Signal Hygiene

### Default Skill-Authorized `swarm`

This adapter **explicitly instructs** the agent to activate AGY `swarm` by default when entering delegated TideFrame execution (Domain II synthesis/compaction, delegated Domain III `L3` runs, or clean-room arbitration) — satisfying AGY's `swarm` rule (*"a skill you read explicitly instructs you to call it"*) with no manual `/swarm` needed.

- **Single read-only probes / One-Way blind audits**: Use `invoke_subagent(..., TypeName="research")` without starting a swarm.
- **Headless / Non-Swarm Fallback**: Inside unattended sandboxes (`agy -p ... --sandbox`, `/automation` sidecars) or environments without `swarm`, execute directly in an external `git worktree` (and use `run_workflow` `parallel` + `workspace="share"` anchored on `refs/heads/tide/shards/<phase>/<id>-shard-<k>`, or `invoke_subagent` with pre-created external worktrees — **never `workspace="branch"`**, whose isolated object store discards unpushed commits on exit).

### Strict Control-Plane Coordinator & Board Signal Contract

In interactive AGY sessions, the Coordinator operates strictly as the **control plane**:

- **Forbidden in Coordinator**:
  - **NEVER** edit repository source code, tests, or build configs directly.
  - **NEVER** run Domain III `L3` suites or artifact builds inline inside the Coordinator turn.
  - **NEVER** read any worker's raw `transcript.jsonl` or accept Rung 1 prose summaries as proof.
- **Owned by Coordinator**:
  - Human interaction, Domain I contract authoring, worker briefing, lightweight direct objective sensing (`git rev-parse`, `git cat-file -t`, `git log -1 --format=%B`, `git diff`, test-assertion diff inspection, reading `dist/preview-manifest.json`), and authorized atomic Git ref advances (`L4` `--ff-only`, `park`, `resume`, `discard`).
- **Board Signal Schema (`read_board`)**: Every worker brief defines the exact objective fields allowed on the public board (unit ID, branch ref, commit/tree SHA, gate status, artifact checksum, or log file path; Rung 2–4 or Rung 4–5 evidence for audits/arbitration). Full logs write to disk; never dump inline logs or narrative filler onto the board.

### Swarm Roster, `swarm_pane`, `swarm_monitor` & Delegated `L3` Persistence

1. **Right-Sized Roster**:
   - *Cohesive single unit* $\rightarrow$ `1` task worker in an external `tide/<phase>/<id>` worktree (omit `monitor` and separate `verifier`).
   - *Multiple orthogonal `tide/<phase>/<id>` units* $\rightarrow$ one worktree-anchored worker per orthogonal unit (`workspace: "share"` or pre-created external worktree on `<main_repo>`), each committing onto `refs/heads/tide/<phase>/<id>` before `kill`.
   - *Interface-first intra-unit shards* ($k \ge 2$ modules) $\rightarrow$ commit `L0`-verified `<interface_sha>` on `refs/heads/tide/<phase>/<id>`, dispatch one worker per disjoint shard on **`refs/heads/tide/shards/<phase>/<id>-shard-<k>`** with explicit file whitelists and isolated caches, merge back onto `refs/heads/tide/<phase>/<id>`, and idempotently delete all `refs/heads/tide/shards/<phase>/<id>-shard-*` refs on both convergence and quarantine rollback.
2. **`swarm_pane` > `narrator` Mutual Exclusion**:
   - Load `swarm_pane` before adding workers when present in `<skills>`, maintain `<appData>/brain/<conv_id>/.system_generated/swarm/plan.json`, and omit `narrator` unless explicitly requested. Add `narrator` (omitting `model`) only when `swarm_pane` is absent and `swarm_narrator` is present.
3. **`monitor` & Zero Ceremonial Verifier**:
   - Add `monitor` when concurrent task workers ($k \ge 2$) run (or on user ask) and `swarm_monitor` is in `<skills>`. Never load `swarm_monitor` yourself, never reply to `@monitor`, and never `kill` `monitor` (wake `stopped` via `@<monitor_name> resume`; replace `killed` with `monitor-2`).
   - Omit a separate `verifier` worker by default; spawn a read-only full-contract `verifier` only when explicitly requested.
4. **Delegated Domain III `L3` Runner Persistence Boundary**:
   - Delegate `preview` recomposition, shared-contract `L3` verification, `Preview Artifact` build, and `<TREE_SHA>` attestation to a dedicated external-worktree worker sharing `<main_repo>`'s Git object store (**NEVER `workspace: "branch"`**).
   - Persist `dist/preview-manifest.json` and `Preview Artifact` outside the ephemeral preview worktree, assert `test "$(git cat-file -t "${TREE_HASH}")" = "tree"`, write `refs/heads/preview` and `refs/notes/tideframe-attestations` **before** reclaiming the worktree and before `swarm{action: "kill"}`, and reclaim the preview worktree on both pass and fail.
   - Verify `preview`, `preview^{tree}`, `refs/notes/tideframe-attestations`, and `dist/preview-manifest.json` directly in the Coordinator before reporting to the user.
5. **Swarm Closure**:
   - Print the exact `open_board` line on its own line at the end of the swarm-creation turn.
   - Land all verified commits onto `refs/heads/tide/<phase>/<id>` before `swarm{action: "kill"}`. At closure, `kill` finished task workers, post one unaddressed `[done] <summary>` line (no `@`), and confirm zero leftover shard refs or worktrees.

---

## 3. Native-First Dynamic Model Routing & Cross-Family Clean-Room Arbitration

1. **Routine Synthesis & Research**: Omit `model` (`"inherit"`) across `swarm{action: "add"}`, `invoke_subagent`, and `run_workflow` so workers inherit the active session model and CLI `--effort`.
2. **Mechanical / `L3` Roles**: Query `swarm{action: "models"}` and select the fastest available lightweight tier with remaining quota (native `flash` outside `swarm`), falling back to session inheritance when unavailable. Keep `monitor` on omitted `model` unless a lightweight override is verified compatible with `swarm_monitor`.
3. **Cross-Family Clean-Room Arbitration (Double-Loop Circuit Breaker)**:
   - Reserve in-place `swarm{action: "model", name, model}` strictly for **quota/capacity exhaustion** (preserving state and reporting the switch) — never use it to break reasoning deadlocks.
   - When a worker trips `refs/heads/tide/quarantine/<phase>/<id>`, query `swarm{action: "models"}` and spawn a **fresh clean-room arbitrator** on a **distinct available model family with remaining quota** (falling back to a fresh session-inherited worker if only one family has quota).
   - Pass **only objective Rung 4–5 forensic artifacts** (`tide/quarantine/<phase>/<id>` diff, raw gate log, and Domain I Invariants) — never the stuck worker's conversation history or `transcript.jsonl`.
4. **Delivery Sovereignty**: Keep all Git mutations `local-only`; advance `refs/heads/main` or push to `origin` only upon explicit user authorization.

---

## 4. Mandatory Liveness Hygiene (Anti-Hang Watchdogs)

- **Command-Level Liveness**: Require every worker brief to set `NotificationTimeoutSeconds` on potentially blocking `run_command` calls (tests, builds, network probes) so silent OS deadlocks trigger diagnostic sampling (`ps`, log tail, teardown) rather than indefinite hangs.
- **Coordinator-Level Liveness**: Rely on `swarm_monitor` across multi-worker swarms; for single-worker or non-swarm async runs, arm a parent `schedule` timer to detect silent hangs and transition unrecoverable stalls to `tide/quarantine/<phase>/<id>`.

---

## 5. Domain IV Ebbing Automation & Headless Sandbox Bindings

- **Scheduled Idle Ebbing (`automation` Skill SSOT)**:
  - Delegate interactive cron setup (`/automation`) to AGY's built-in `automation` skill, writing `<configDir>/sidecars/<sidecar-id>/sidecar.json` with `"builtin": "schedule"`, `"args": ["CRON_TZ=<IANA_ZONE> <cron>", "agentapi", "new-conversation", "--", "<self-contained-ebbing-prompt>"]`, and `"restart_policy": "always"`.
  - Populate `agent_permissions` (snake_case) with both `"workspace_uris": ["file:///<abs_repo_path>"]` and test-run-verified narrow `"access_grants"` (`command(git for-each-ref)`, `command(git worktree)`, `command(./scripts/gate)` — never wildcards like `command(*)`, `read_file(*)`, or `write_file(*)`).
  - Never edit `<configDir>/config.json` or `user_config.json` to self-enable `"enabled": true`. Offer a live test run via `ask_question` (`(Recommended)` first) and direct the user to enable `<display_name>` via `` `[Open Automations Dashboard](sidecar://dashboard)` ``.
- **Headless CLI Ebbing Execution**:
  - Provision an external worktree (`git -C <main_repo> worktree add -b tide/ebbing/<id> <wt_dir> main`) and run sandboxed compaction inside `<wt_dir>`:
    ```sh
    agy -p "<ebbing-compaction-prompt>" --sandbox --output-format json --json-schema '<schema>'
    ```
  - Reclaim `<wt_dir>` and delete `refs/heads/tide/ebbing/<id>` whenever zero monotonic compaction gain is produced.

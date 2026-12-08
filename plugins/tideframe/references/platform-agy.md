# Google Antigravity (AGY) Runtime Adapter

Thin hexagonal runtime adapter binding the portable `tideframe` core ([rising](../skills/rising/SKILL.md), [ebbing](../skills/ebbing/SKILL.md), [promote](../skills/promote/SKILL.md), [synthesis-kernel.md](./synthesis-kernel.md), and [git-channels-and-gates.md](./git-channels-and-gates.md)) onto official Google Antigravity (`agy`) CLI and runtime primitives (`swarm`, `invoke_subagent`, `run_workflow`, `schedule`, `automation`, and `plugin`).

Context window compaction is strictly owned by the host harness or human — TideFrame never prescribes or triggers compaction commands.

---

## 1. Domain I Alignment, Blind Audit & CLI-Safe Bindings

- **Interactive Intent Alignment (`/grill-me` + `ask_question`)**: Inspect repository SSOTs and run quick read-only probes first. Resolve remaining genuine intent ambiguity **one decision at a time** via `ask_question` (recommended option first prefixed with `(Recommended)`) across as many rounds as needed — never impose an arbitrary round cap. Use plain text for trivial yes/no confirmations or open-ended prompts.
- **Domain I Contract Artifact & Read-Only Blind Audit (`research` subagent)**: Before requesting Domain I execution approval, write the normalized **Unit Routing & Invariants Contract** (per-unit `Phase`, `refs/heads/tide/<phase>/<id>`, pure external Invariants, and concrete `L0`–`L3` native gate bindings) as a reviewable Markdown artifact (inspected via `/artifact`), and invoke one independent read-only `research` subagent (`invoke_subagent(..., TypeName="research")`) specifying the structured objective evidence schema (`verdict` + `file:line`-cited findings) to blind-audit the contract against all four Domain I predicates. Converge blocking findings before presenting the contract to the user.
- **Hard Human Authorization Gate**: Answering a clarifying `ask_question` NEVER implicitly authorizes Domain II (`git worktree add` or source edits). Wait for explicit user approval of the Domain I Contract Artifact unless the user explicitly instructed direct execution without Domain I review.
- **Live Checklist (`update_steps`)**: Drive `update_steps` across non-trivial multi-step synthesis, preview closure, and promotion runs (exact count matching distinct work phases — zero arbitrary step-count bounds; concise imperative titles, updated in parallel with tool calls, all steps marked `done` before the closing reply).
- **CLI-Safe Navigation & URI Guardrails**:
  - Recommend CLI slash shortcuts (`/grill-me`, `/artifact`, `/plugin`, `/automation`) rather than nonexistent desktop UI buttons.
  - Key Customizations UI links strictly on the plugin's install directory segment (`dir = (.path | split("/") | last)` from Language Server `GetAllPlugins` piped through `jq` — never read `GetAllPlugins` unfiltered, and never key on `plugin.json`'s `name`): `` `[<name>](customization://<dir>)` ``.
  - Never emit unhandled `plugin://` or `plugins://` links, never hand-edit `<configDir>/config.json`, and never invoke restricted state-mutation RPCs (`JetboxWriteState`, `DeletePlugin`, `InstallCustomization`) from `run_command`.

---

## 2. Strict Control-Plane Coordinator, Default `swarm` & Signal Hygiene

### Default Skill-Authorized `swarm`

This adapter **explicitly instructs** the agent to activate AGY `swarm` by default when entering delegated TideFrame execution (Domain II synthesis/compaction, delegated Domain III `L3` runs, or deadlock arbitration) — compliant with AGY's `swarm` tool rule (*"a skill you read explicitly instructs you to call it"*), requiring no manual `/swarm` invocation from the user.

- **Lightweight read-only probes**: Single quick Domain I lookups or blind audits may use `invoke_subagent(..., TypeName="research")` without spinning up a swarm.
- **Headless / Non-Swarm Fallback**: Inside unattended headless sandboxes (`agy -p ... --sandbox`, `/automation` sidecars) or environments where `swarm` is unavailable, execute directly inside an external `git worktree` (and use `run_workflow` `parallel` + `workspace="share"` anchored on `refs/heads/tide/shards/<phase>/<id>-shard-<k>`, or `invoke_subagent` with pre-created external worktrees — **never `workspace="branch"`**, whose isolated object store discards unpushed commits on exit).

### Strict Control-Plane Coordinator + Lightweight Direct Sensing

In interactive AGY sessions, the Coordinator acts strictly as the **control plane**:

- **Forbidden in Coordinator**:
  - **NEVER** edit or write repository source code, tests, or build configs directly.
  - **NEVER** execute Domain III `L3` test suites or artifact builds inline inside the Coordinator's conversation.
  - **NEVER** read any worker's raw conversation transcript (`transcript.jsonl`) or treat subjective prose summaries as verification proof.
- **Owned by Coordinator**:
  - Human interaction, Domain I contract authoring, worker briefing/monitoring, and cross-unit scheduling.
  - **Lightweight direct objective sensing**: run fast read-only checks directly (`git rev-parse`, `git cat-file -t`, `git log -1 --format=%B` trailers, `git diff --stat`, reading `dist/preview-manifest.json`, spot-checking audit-cited `file:line` spans) to verify worker signals with zero trust.
  - **Atomic Git ref advances**: execute fast atomic control-plane ref updates (`L4` `--ff-only` onto `main`, `park`, `resume`, `discard`) after objective verification and human authorization.

### Coordinator-Defined Board Signal Contract

Because the `swarm` message board is public and read via `read_board`, every worker brief MUST explicitly specify the **objective signals, evidence fields, or hook pointers** the Coordinator requires or permits (no arbitrary line or character caps — the Coordinator selects the schema appropriate for the unit). Require workers to:
- Post only the requested objective signal fields (such as unit ID, branch ref, commit/tree SHA, gate results, artifact path/checksum, or raw log file path) — never subjective prose essays, self-commentary, or inline raw logs.
- Write full gate/build logs to disk and pass only the log path pointer on the board.
- On read-only audits or clean-room arbitration, return strictly structured findings citing objective `file:line` or diff evidence.

### Swarm Roster, `swarm_pane`, `swarm_monitor` & Delegated `L3` Persistence

1. **Right-Sized Roster (Exact Structural Count, Zero Arbitrary Caps)**:
   - *Cohesive single unit* $\rightarrow$ `1` task worker in an external `tide/<phase>/<id>` worktree (omit `monitor` and separate `verifier`).
   - *Multiple orthogonal `tide/<phase>/<id>` units* $\rightarrow$ one worktree-anchored worker per orthogonal unit (`workspace: "share"` or pre-created external worktree on `<main_repo>`), each committing onto `refs/heads/tide/<phase>/<id>` before `kill`.
   - *Interface-first intra-unit shards* ($k \ge 2$ modules in one unit) $\rightarrow$ commit `L0`-verified `<interface_sha>` on `refs/heads/tide/<phase>/<id>`, then dispatch one worker per disjoint shard anchored on **`refs/heads/tide/shards/<phase>/<id>-shard-<k>`** with explicit owned/forbidden file lists and isolated build caches; merge verified shard commits back onto `refs/heads/tide/<phase>/<id>` and idempotently delete all `refs/heads/tide/shards/<phase>/<id>-shard-*` refs on both convergence and quarantine rollback.
2. **`swarm_pane` > `narrator` Mutual Exclusion**:
   - If `swarm_pane` is in `<skills>`, load `swarm_pane` before adding workers, maintain `<appData>/brain/<conv_id>/.system_generated/swarm/plan.json`, and **omit `narrator`** unless the user explicitly requests `narrator` by name.
   - Add `narrator` (omitting `model`) only when `swarm_pane` is absent and `swarm_narrator` is present.
3. **`monitor` & Zero Ceremonial Verifier Rule**:
   - Add `monitor` when concurrent task workers ($k \ge 2$) run (or on explicit user ask) and `swarm_monitor` is in `<skills>`. Never load `swarm_monitor` yourself, never reply to `@monitor`, and never `kill` `monitor` (wake `stopped` monitor via `@<monitor_name> resume`; replace `killed` with `monitor-2`).
   - Omit a separate `verifier` worker by default (`L0 -> L1 -> L2` + delegated Domain III `L3` own verification); spawn a read-only full-contract `verifier` only when explicitly requested.
4. **Delegated Domain III `L3` Runner Persistence Boundary**:
   - Delegate `preview` recomposition, `L3` regression execution, `Preview Artifact` packaging, and `<TREE_SHA>` attestation writing to a dedicated worktree worker operating against `<main_repo>`'s shared Git object store (via external preview worktree — **NEVER `workspace: "branch"`**).
   - Require the `L3` runner to write `dist/preview-manifest.json` and the `Preview Artifact` to persistent out-of-tree paths outside the ephemeral preview worktree, verify `test "$(git cat-file -t "${TREE_HASH}")" = "tree"`, persist `refs/heads/preview` and `refs/notes/tideframe-attestations` **before** reclaiming the preview worktree and before `swarm{action: "kill"}`, and reclaim the ephemeral preview worktree on both pass and fail.
   - Upon receiving the `L3` runner's completion signal, the Coordinator directly verifies `preview`, `preview^{tree}`, the `tideframe-attestations` note, and `dist/preview-manifest.json` before presenting results to the user.
5. **Swarm Lifecycle Closure**:
   - End the swarm-creation turn by printing the exact `open_board` value from the latest `add`/`status` result on its own line.
   - Land all verified commits onto their respective `refs/heads/tide/<phase>/<id>` refs **before** calling `swarm{action: "kill"}` (`kill` permanently deletes isolated workspaces).
   - At closure, `kill` finished task workers (and any orphan helpers), post one unaddressed `[done] <summary>` line (no `@`) to quiet the board/Overview/`monitor`, and confirm zero leftover temporary shard refs or worktrees.

---

## 3. Native-First Dynamic Model Routing & Clean-Room Cross-Family Arbitration

1. **Routine Synthesis & Research (Native Session Inheritance Default)**:
   - Omit `model` (`"inherit"`) for routine Domain II authors and Domain I researchers across `swarm{action: "add"}`, `invoke_subagent`, and `run_workflow` so workers inherit the user's active AGY session model and CLI `--effort`.
2. **Mechanical / Lightweight Roles (Dynamic Discovery with Quota Check)**:
   - For bounded mechanical tasks, structured extraction, or delegated `L3` test/build runners, query `swarm{action: "models"}` and pick the fastest available lightweight tier with remaining quota (using native `flash` when outside `swarm`), falling back to session inheritance if no lightweight tier has quota.
   - Keep `monitor` on omitted `model` (session inheritance) per `swarm_monitor` unless a lightweight tier override is verified compatible with `swarm_monitor` in the active runtime.
3. **Cross-Family Deadlock Arbitration ("Second Opinion" Clean-Room Pattern)**:
   - Reserve in-place `swarm{action: "model", name, model}` strictly for **quota/capacity exhaustion** (keeping conversation state to resume, and reporting transparently what exhausted and what replaced it) — **never** use in-place model switching to break a reasoning deadlock, as it carries the stuck worker's polluted assumptions into the new model.
   - When a worker hits a non-convergent diagnostic stall, oscillation, or architectural deadlock and transitions to `refs/heads/tide/quarantine/<phase>/<id>`, query `swarm{action: "models"}` and spawn a **fresh clean-room arbitrator** on a **distinct available model family with remaining quota** (falling back to a fresh clean-room session-inherited worker if only one model family has quota).
   - Feed the clean-room arbitrator **ONLY objective forensic artifacts** (`tide/quarantine/<phase>/<id>` diff, raw gate stderr/log file, and Domain I Invariants) — never the stuck worker's conversation history or `transcript.jsonl` — and require structured, objectively verifiable root-cause & convergence proposals.
4. **Delivery Sovereignty**:
   - Keep all Git mutations `local-only`; advance `refs/heads/main` or push to `origin` **only** upon explicit user authorization.

---

## 4. Mandatory Liveness Hygiene (Anti-Hang Watchdogs)

- **Command-Level Liveness**: Every worker brief MUST require setting `NotificationTimeoutSeconds` on potentially blocking `run_command` calls (test suites, builds, network probes) so silent OS deadlocks wake the worker for process diagnostics (`ps`, log tail, teardown) instead of hanging indefinitely.
- **Coordinator-Level Liveness**: Rely on `swarm_monitor` across multi-worker swarms; when running a single worker or non-swarm async delegation without `swarm_monitor`, arm a parent `schedule` liveness timer to check worker liveness and inspect stuck child processes if silent past expected bounds, transitioning unrecoverable hangs cleanly to `tide/quarantine/<phase>/<id>`.

---

## 5. Domain IV Ebbing Automation & Headless Sandbox Bindings

- **Scheduled Idle Ebbing (`automation` Skill SSOT)**:
  - Delegate interactive cron creation (`/automation`) to AGY's built-in `automation` skill, writing `<configDir>/sidecars/<sidecar-id>/sidecar.json` with `"builtin": "schedule"`, `"args": ["CRON_TZ=<IANA_ZONE> <cron>", "agentapi", "new-conversation", "--", "<self-contained-ebbing-prompt>"]`, and `"restart_policy": "always"`.
  - **Mandatory `agent_permissions`**: Populate `agent_permissions` (snake_case fields) with **both**:
    1. `"workspace_uris": ["file:///<abs_repo_path>"]` (plus external worktree parent URI when needed), and
    2. Test-run-verified narrow `"access_grants"` (such as `command(git for-each-ref)`, `command(git worktree)`, `command(./scripts/gate)` — never wildcards like `command(*)`, `read_file(*)`, or `write_file(*)`).
  - **Human Enablement Gate**: Never edit `<configDir>/config.json` or `user_config.json` to self-enable `"enabled": true`. Offer a live test run via `ask_question` (`(Recommended)` first) to verify permissions and direct the user to enable `<display_name>` via `` `[Open Automations Dashboard](sidecar://dashboard)` ``.
- **Headless CLI Ebbing Execution**:
  - Provision an external worktree first (`git -C <main_repo> worktree add -b tide/ebbing/<id> <wt_dir> main`) and run headless sandbox compaction inside `<wt_dir>`:
    ```sh
    agy -p "<ebbing-compaction-prompt>" --sandbox --output-format json --json-schema '<schema>'
    ```
  - Reclaim `<wt_dir>` and delete `refs/heads/tide/ebbing/<id>` whenever zero monotonic compaction gain is produced.

# Google Antigravity (AGY) Runtime Adapter

Thin hexagonal runtime adapter binding the portable `tideframe` core ([SKILL.md](../SKILL.md), [git-channels-and-gates.md](./git-channels-and-gates.md), [ebbing-compaction.md](./ebbing-compaction.md)) onto official Google Antigravity (`agy`) CLI and runtime primitives (`run_workflow`, `invoke_subagent`, `native_swarm_coordination`, `automation`, and `plugin`).

---

## 1. Domain I & Interactive CLI/UI Bindings

- **Single-Decision Clarification (`ask_question`)**: After inspecting repository SSOTs and empirical read-only probes, resolve remaining high-leverage trade-offs **one decision at a time** via `ask_question` with the `(Recommended)` option placed first. Use plain text for trivial yes/no confirmations or open-ended prompts.
- **Live Checklist (`update_steps`)**: Drive `update_steps` across multi-step (`3–8` step) synthesis, preview composition, and promotion runs (concise imperative titles, updated in parallel with tool calls, all steps marked `done` before the closing reply).
- **CLI-Safe Navigation & URI Guardrails**:
  - Recommend CLI slash shortcuts (`/artifact`, `/plugin`, `/automation`, `/compact`) rather than nonexistent desktop UI buttons.
  - Key Customizations UI links strictly on the plugin's install directory segment (`dir = (.path | split("/") | last)` from Language Server `GetAllPlugins` piped through `jq` — never read `GetAllPlugins` unfiltered, and never key on `plugin.json`'s `name`): `` `[<name>](customization://<dir>)` ``.
  - Never emit unhandled `plugin://` or `plugins://` links, never hand-edit `<configDir>/config.json`, and never invoke restricted state-mutation RPCs (`JetboxWriteState`, `DeletePlugin`, `InstallCustomization`) from `run_command`.

---

## 2. Domain II Autonomous Dual-Track Concurrency

### Track A — Cohesive Single-Unit Default

Execute cohesive units directly in the active session context inside a single external `git worktree` (`<wt_dir>` outside `<main_repo>`, with isolated `.venv` / build-cache directories) following [SKILL.md](../SKILL.md) branch re-entry (`<pre_run_sha>`), inline `L0 -> L1 -> L2` hot-context repair, and `quarantine/<id>` rewind closure at zero multi-agent coordination cost.

### Track B — Standard CLI Session Autonomous Sharding (No `/swarm` Active)

**Hard Rule**: Never call `swarm` (`add`, `status`, `models`, `title`) unprompted when `/swarm` was not invoked by the user.

When Domain I splits an acyclic multi-module unit across $k \ge 2$ disjoint shards:

1. **Commit & `L0`-Verify Shared Interfaces First**: In the external `topic/<id>` worktree, commit shared cross-module interfaces/types, verify `./scripts/gate l0`, and record `<interface_sha>` (`git rev-parse HEAD`).
2. **Fan Out via `run_workflow` (`parallel` + `workspace="share"`)** (or `invoke_subagent(..., Workspace="share")` for two simple shards):
   - Orchestrate concurrent shards with `parallel(shards, lambda s: agent(prompt=..., schema=SHARD_SCHEMA, role=..., workspace="share"))`, omitting `model` so session inheritance applies.
   - Pass `<interface_sha>`, exact owned file paths, forbidden shared paths, and isolated build-cache paths in every shard prompt.
   - Require each `workspace="share"` shard agent's **first shell action** to anchor a dedicated named branch at `<interface_sha>`:
     ```bash
     git checkout -B topic/<id>-shard-<k> <interface_sha>
     ```
   - Require each shard to pass scoped `L0`–`L1`, **`git commit` all owned edits onto `refs/heads/topic/<id>-shard-<k>` BEFORE calling `finish`**, and return `{ "shard": "<k>", "branch": "topic/<id>-shard-<k>", "commit_sha": "<40-char-sha>" }` matching the required `finish` JSON `schema` (preventing ephemeral worktree teardown or `parallel()` sibling cancellation from losing uncommitted edits).
3. **Fallback When `workspace="share"` Is Unavailable (Never `workspace="branch"`)**:
   - Do **not** use `workspace="branch"` (isolated clone object stores discard unpushed commits when the workflow agent terminates).
   - Instead, pre-create disjoint external worktrees from `<main_repo>`:
     ```bash
     git -C <main_repo> worktree add -b topic/<id>-shard-<k> <wt_dir>/<k> <interface_sha>
     ```
     and run child agents with `workspace="inherit"` inside `<wt_dir>/<k>`.
4. **Converge & Idempotent Cleanup**:
   - Merge verified `<commit_sha>` commits onto `refs/heads/topic/<id>`, run unit-level `L0 -> L1 -> L2`, emit standardized Commit Trailers, and idempotently remove **all** `refs/heads/topic/<id>-shard-*` refs and `<wt_dir>/*` shard worktrees on both successful integration and `quarantine/<id>` rollback (including `parallel()` fail-fast error cleanup).

### Track C — Explicit `/swarm` Session (User Invoked `/swarm`)

When the user explicitly invokes `/swarm`, coordinate strictly through `swarm`, `post_message`, `read_board`, and `swarm_wait` per `native_swarm_coordination` (board tools attach on Turn 2 after Turn-1 `swarm{action: "add"}`):

1. **Right-Sized Roster**:
   - *Cohesive / coupled unit* $\rightarrow$ `1` task worker (`workspace: "inherit"` inside the external `topic/<id>` worktree), omitting read-only explorers, `monitor`, and a separate `verifier`.
   - *Multi-module orthogonal shards* $\rightarrow$ `2–5` vertical slice workers (`workspace: "share"` when running overlapping locked builds/git; `workspace: "inherit"` on unlocked disjoint files with separate build dirs) wired incrementally after the shared-interface `[checkpoint]`.
2. **`swarm_pane` > `narrator` Mutual Exclusion**:
   - If `swarm_pane` is in `<skills>`, load `swarm_pane` before adding workers, maintain `<appData>/brain/<conv_id>/.system_generated/swarm/plan.json`, and **omit `narrator`** unless the user explicitly asks for `narrator` by name.
   - Add `narrator` (omitting `model`) **only** when `swarm_pane` is absent from `<skills>` and `swarm_narrator` is present in `<skills>`.
3. **`monitor` & `verifier` Thresholds**:
   - Add `monitor` (omitting `model`) **only** on `2+` task workers (or explicit user ask) when `swarm_monitor` is in `<skills>`. Never load `swarm_monitor` yourself, never reply to `@monitor`, and never `kill` `monitor` (wake `stopped` monitor via `@<monitor_name> resume`; replace `killed` with `monitor-2`).
   - Add a read-only full-contract `verifier` on `3+` task workers (or explicit user ask); on `2`-worker swarms run direct cross-slice `L0 -> L1 -> L2` verification upon landing.
4. **Workspace Landing & Closure**:
   - End the swarm-creation turn by printing the exact `open_board` value from the latest `add`/`status` result on its own line.
   - Land all verified commits from `share`/`branch` workspaces onto `refs/heads/topic/<id>` **before** calling `swarm{action: "kill"}` (`kill` permanently deletes isolated workspaces).
   - At completion, `kill` finished task workers (and any orphan helpers), post one unaddressed `[done] <summary>` line (no `@`) to quiet the board/Overview/`monitor`, and prune temporary shard refs/worktrees.

---

## 3. Model, Quota & Delivery Sovereignty

- **Session Inheritance Default**: Omit `model` (`"inherit"`) by default across `run_workflow` `agent(...)`, `invoke_subagent(...)`, and `swarm{action: "add"}` so execution inherits the user's active session model and CLI `--effort` (`low|medium|high|xhigh|max`).
- **Explicit Overrides & In-Place Quota Switching**: Use abstract tiers (`flash_lite`, `flash`, `pro`) or specific `agy models` / `swarm{action: "models"}` IDs **only** when explicitly requested by the user. Switch a member in-place via `swarm{action: "model", name, model}` (never `kill` + re-`add`) only on explicit user request or quota/capacity exhaustion, reporting transparently what exhausted and what replaced it.
- **Delivery Sovereignty**: Keep all Git mutations `local-only`; push to remote `origin` or promote `refs/heads/main` **only** when explicitly requested by the user.

---

## 4. Domain IV Ebbing Automation & Headless Sandbox Bindings

- **Scheduled Idle Ebbing (`automation` Skill SSOT)**:
  - Delegate interactive cron creation (`/automation`) to AGY's built-in `automation` skill, writing `<configDir>/sidecars/<sidecar-id>/sidecar.json` with `"builtin": "schedule"`, `"args": ["CRON_TZ=<IANA_ZONE> <cron>", "agentapi", "new-conversation", "--", "<self-contained-ebbing-prompt>"]`, and `"restart_policy": "always"`.
  - **Mandatory `agent_permissions`**: Unattended runs auto-deny unapproved workspace writes and commands. Always populate `agent_permissions` (snake_case fields) with **both**:
    1. `"workspace_uris": ["file:///<abs_repo_path>"]` (plus external worktree parent URI when needed), and
    2. Test-run-verified narrow `"access_grants"` (such as `command(git for-each-ref)`, `command(git worktree)`, `command(./scripts/gate)` — never wildcards like `command(*)`, `read_file(*)`, or `write_file(*)`).
  - **Human Enablement Gate**: Never edit `<configDir>/config.json` or `user_config.json` to self-enable `"enabled": true`. Offer a live test run via `ask_question` (`(Recommended)` first) to verify permissions and direct the user to enable `<display_name>` via `` `[Open Automations Dashboard](sidecar://dashboard)` ``.
- **Headless CLI Ebbing Execution**:
  - Provision an external worktree first (`git -C <main_repo> worktree add -b topic/ebbing-<id> <wt_dir> main`) and run headless sandbox compaction inside `<wt_dir>`:
    ```bash
    agy -p "<ebbing-compaction-prompt>" --sandbox --output-format json --json-schema '<schema>'
    ```
  - Reclaim `<wt_dir>` and delete `refs/heads/topic/ebbing-<id>` whenever zero monotonic compaction gain is produced.

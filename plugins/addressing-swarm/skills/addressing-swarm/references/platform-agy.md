# Google Antigravity (AGY) Platform Adapter

Thin host binding mapping the portable `addressing-swarm` core ([SKILL.md](../SKILL.md), [axiomatic-auditor-rubric.md](./axiomatic-auditor-rubric.md), [swarm-core-protocol.md](./swarm-core-protocol.md)) onto official Google AGY primitives (`native_swarm`, `swarm_pane`, `swarm_monitor`, and `agy-customizations`) with zero conflicts.

---

## 1. Stage 1–3 Tool Bindings

- **Stage 1 (`/grill-me`)**: Resolve open decisions one at a time via `ask_question` (`(Recommended)` first).
- **Stage 2 (Blind Plan Auditor)**:
  - If `axiomatic-auditor` is already in `<subagents>`, invoke it via `invoke_subagent`; otherwise call `define_subagent(Name="axiomatic-auditor", EnableWriteTools=false, EnableMCPTools=false, EnableSubagentTools=false, SystemPrompt=...)` once, then `invoke_subagent(TypeName="axiomatic-auditor", Role="Independent Axiomatic & Reuse-First Auditor", Model="inherit", Prompt=<Blind Packet>)`.
  - **Tool Boundary**: `EnableWriteTools=false` exposes `read_file` & `search_web` only (no shell/`ls`/`grep`); pass explicit absolute paths to the draft plan, all SSOT/config files, and a mechanically listed read-only **Repository Context Manifest**. Send re-checks via `send_message` to the same conversation ID.
- **Stage 3 (Human Approval Gate)**:
  - Write draft plans with `ArtifactMetadata: {UserFacing: false, RequestFeedback: false}` during audit; flip to `UserFacing: true, RequestFeedback: true` once converged.
  - Explicitly state `delivery_mode` (`local-only` default; remote `git push` runs ONLY when the user explicitly authorizes `auto-push` per `native_swarm`: *"Push to a remote only when the user asks."*).
  - In CLI environments, direct the user to `/artifact` or reply (never mention desktop UI buttons), and prompt `/swarm Implement the plan.` for multi-slice work.

---

## 2. Stage 4 Turn-1 Bootstrap (`native_swarm`, `swarm_pane`, `swarm_monitor`)

Execute Turn 1 in this exact order (`post_message`, `read_board`, `swarm_wait` attach on Turn 2):

1. **Load `swarm_pane` (if in `<skills>`)**: Read `swarm_pane` before adding workers. Do **not** add `narrator` when `swarm_pane` is present unless the user explicitly asks for it by name.
2. **Pre-Flight `models` & `status`**: Call `swarm{action: "models"}` (resolve exact live model IDs) and `swarm{action: "status"}` (check prior `killed` member names and `monitor` state).
3. **Name the Swarm**: `swarm{action: "title", title: "<concise title>"}`.
4. **Optional Channels**: When multiple independent work areas create board noise and `swarm{action: "channel"}` exists, follow `native_swarm` channels while keeping `main` for `[enqueue]`/`[landed]`/`[escalate]`.
5. **Spawn Core & Wave-Ready Workers**: Spawn `integrator` + Wave-ready Builders (`workspace: "share"` when primary workspace root is the target repo). Do **not** pre-spawn per-slice reviewers, `navigator-1`, or `release-verifier`.
6. **Attach / Reuse `monitor` LAST (if `swarm_monitor` is in `<skills>`)**:
   - **Never** load `swarm_monitor` yourself, **never** reply to `@monitor` on the board, and **never** `kill` `monitor`.
   - 4-state idempotent handling from `swarm{action: "status"}`:
     - `absent` → `swarm{action: "add", name: "monitor", brief: "You are this swarm's stall monitor. Load the swarm_monitor skill and follow it. Post only to break a stall."}` (omit `model`).
     - `waiting` → no action needed (new worker briefs auto-wake dormant `monitor`).
     - `stopped` → post `@<monitor_name> resume` once messaging attaches.
     - `killed` → add `monitor-2` (or `-N`) last, omitting `model`.
7. **Write `plan.json` (`swarm_pane` Exemption)**: Write `<appData>/brain/<coordinator_conv_id>/.system_generated/swarm/plan.json`. Rewrite `plan.json` ONLY when adding workers (`Wave-N`, `navigator-1`, `<slice>-builder-2`, `release-verifier`), moving work, or changing goals (not on pure `kill` reclamation). Attach `navigator-N` to the relevant business outcome thread (never an agent-role `"Navigator"` thread).
8. **End Turn 1**: Print `open_board` verbatim on its own line and end the turn.

---

## 3. Model Routing (AGY Frequency-Tiered Policy)

- **Official `native_swarm` Alignment**: Omit `model` by default to inherit the session model unless frequency-tiered routing is enabled (explicit user overrides always win).
- **Frequency-Tiered Mapping** (resolve live IDs via `swarm{action: "models"}`; omit `model` if a family label is absent; **never** use `Carbon` or `Orchestrator` models):
  - **High-Frequency Regular / Mechanical** (`Neon (High)` & `Hydrogen (High)`):
    - `Fast/Mechanical` (`integrator`, mechanical Builders) → **`Hydrogen (High)`**
    - `Standard` (regular Builders) → **`Neon (High)`**
  - **Low-Frequency High-Cognition** (`Frontier Reasoning` — `navigator-N`, `release-verifier` only): **`Opus (High)`** (never for Builders/`integrator`).
  - **Coordinator & `monitor`**: Always omit `model` (inherit session model).
- **Human Quota Sovereignty**: Never monitor, inspect, or auto-switch models for quota—quota belongs solely to the user. Report quota/capacity errors transparently; switch a worker via `swarm{action: "model", name, model}` (in-place when `waiting` — never `kill` and re-`add`) ONLY upon explicit user instruction.

---

## 4. Worktree, Isolation, Naming & Closure Bindings

- **Worktree Isolation**:
  - Primary: `workspace: "share"` for Builders (`workspace: "branch"` for a fully isolated git clone).
  - Fallback (nested sub-repo in non-git workspace): `workspace: "inherit"` with `git worktree add -b swarm/<slice> <wt_dir>/<slice> <target_branch>` (replacement Builders add suffix `<slice>-2`). Enforce **Worktree Runtime Isolation** (never symlink main-repo venvs or let editable installs shadow `<main_repo>`).
- **No Orphan Helpers**: Non-Coordinator members are strictly **forbidden** from calling `swarm{action: "add"}` (`kill` does not cascade and breaks `monitor` dormancy).
- **Exact Numbered Naming & Reuse**: Name sequential/replacement members `navigator-1`, `navigator-2`, `<slice>-builder-2`. Always `kill` the old member before calling `add`, and address exact numbered names (`@navigator-2`, never `@navigator`). Reuse the live `@release-verifier` on fix re-runs (spawn lazily only when absent).
- **Read-Only Grading & Dual-Path Backstop**:
  - `release-verifier` and `navigator-N` run on `workspace: "inherit"` with prompt-enforced repo-code read-only discipline (`navigator-N` always starts fresh — never `fork`). Hard `<main_repo>` backstop (`git -C <main_repo> status --porcelain == ""` and `git -C <main_repo> rev-parse HEAD == <head_sha>`): checked by `Coordinator` (one read-only check) on default `local-only` direct close (Fail-Closed to `integrator` Quarantine if violated), and by `integrator` on `auto-push`/untracked-deliverable Final Release.
  - Out-of-repo reports (`evidence-report.md` by `release-verifier`, `quarantine-report.md` by `integrator`) MUST be written in the writer's **own** `<appData>/brain/<own_conv_id>/` folder and reported by absolute path in `[done]`.
- **Stall Triage & Closure**:
  - On `@coordinator [stall]`: never reply to `monitor`; triage via `swarm{action: "status"}`, `read_board` on cited `#seq`s, and optional quick read-only workspace checks (`git -C <ws> status --short` or declared test logs) — never probe undocumented internal agent logs.
  - On final closure: kill `release-verifier` and `integrator` (never `monitor`), post an unaddressed `[done] <summary>` to quiet `monitor`, report the `evidence-report.md` path & rollback baseline, and recommend `/compact`.

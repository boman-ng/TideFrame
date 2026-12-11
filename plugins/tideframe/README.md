# TideFrame (`tideframe`)

Dual-clock **AI-Native Software Evolution** plugin for Google Antigravity (`agy`), built around a simple split: **prose gives cues; code enforces procedure.**

## Layout

- [plugin.json](./plugin.json) — Manifest SSOT (name, version, suggested prompts).
- [rules/AGENTS.md](./rules/AGENTS.md) — Always-on clock router and four global invariants.
- [skills/rising/SKILL.md](./skills/rising/SKILL.md) — Forward-delivery clock (features, defects, behavior changes, restructurings, guards, hotfixes).
- [skills/ebbing/SKILL.md](./skills/ebbing/SKILL.md) — Subtraction clock (strictly behavior-preserving compaction with computed `net <= 0` + inventory decrease).
- [references/workflow.md](./references/workflow.md) — Shared verification, convergence breaker, isolated worktree, and promotion workflow.
- [references/platform-agy.md](./references/platform-agy.md) — Thin AGY runtime adapter (single builder + cross-family promotion judge by default, no default-on `swarm`).
- [scripts/tide](./scripts/tide) — Zero-dependency Python stdlib CLI enforcing deterministic Git workflow invariants:
  - `tide gate` — executes native repository gate commands on a clean tree/worktree and writes JSON attestations onto `HEAD^{tree}` under `refs/notes/tideframe-attestations`.
  - `tide compose` — replays 1+ `tide/*` branches linearly onto `main` into `preview` (zero merge commits; conflicts return to the builder).
  - `tide promote` — verifies tree attestation + required tier, prints all executed gate commands, and advances local `main` via `--ff-only` (local-only; never pushes).
  - `tide delta` — computed `ebbing` acceptance oracle (`net <= 0` including tests + strictly decreasing pre-registered inventories, or `net < 0` for pure deletions; blocks rename/binary/glob evasions and stale-branch credit).
  - `tide stats` — Git-only outcome oracle (per-phase units & net LOC, `ebbing` net-negative rate, `hotfix` share, attested promotions).

## Local Validation

```bash
agy plugin validate plugins/tideframe --strict --json
python3 scripts/validate.py --require-agy
python3 -m unittest discover -s tests -v
```

# TideFrame Shared Workflow

Executable tool: [scripts/tide](../scripts/tide) (zero-dependency Python stdlib CLI; invoke via `python3 <plugin_dir>/scripts/tide`).

## Evidence & Verification

- **Evidence floor**: executed command/test output for execution claims; `file:line` for static claims. Never sign or rely on prose attestations or raw worker transcripts.
- **Behavioral tests**: test observable behavior from outside rather than internal implementation details. Never weaken, skip, or delete an assertion covering an unchanged external contract without explicit contract approval.
- **Structural guards**: legitimate only when the structure they lock is a contract consumed by an external tool or party (e.g., layer dependency rules, manifest integrity, link/leakage boundaries), not internal file counts or prose substrings.
- **Enforce over remind**: whenever a recurring defect class can be caught mechanically, add an automated check and delete the prose reminder.

## Reversibility & Convergence

- **True irreversibility boundary**: unpromoted local branches cost one `git branch -D` to undo. Reserve heavy scrutiny for irreversible boundaries: promotion to `main` or a release, live data migrations, external consumer contracts, secret exposure, or destroying unpushed work.
- **Convergence circuit breaker**: keep repairing in place only while the failing diagnostic set narrows monotonically. If diagnostics stall, oscillate, or expose a broken premise, stop — rename the failed branch aside (`tide/quarantine/<id>`) for study and restart clean from `main`.

## Isolated Branches, Composition & Promotion

1. **Isolate work**: create an external `git worktree` on `tide/<id>` off `main` (never edit `main` directly). End every unit commit with `Unit-ID: <id>` and `Phase: rising|ebbing|hotfix` trailers (never type self-signed attestation trailers).
2. **Compose linearly (2+ units only)**: run `scripts/tide compose <ref1> <ref2> ... --onto main --into preview` to replay commits linearly with zero merge commits. Any conflicting unit returns to its builder for rebase; unit-level checks do not carry across a rebase.
3. **Attest `HEAD^{tree}`**: run the target repository's native verification commands via `scripts/tide gate --tier release --cmd "<cmd1>" --cmd "<cmd2>" ...` (pass `--ref preview` when composed). Never hand-write notes under `refs/notes/tideframe-attestations`.
4. **Independent promotion judge**: before asking to promote, run a fresh read-only judge on the actual diff and executed gate outputs (see [platform-agy.md](./platform-agy.md)). Address blocking findings and re-run `scripts/tide gate` until approved or the human explicitly accepts the residual risk.
5. **Human promotion gate**: run `scripts/tide promote <ref> --dry-run` and present an outcome-first brief — what changed for the user, how to try it, the exact executed gate commands and tier, and the judge's verdict (plus any caveats, known-risk overrides, or degraded independence). After explicit human approval, remove the unit worktree (`git worktree remove <path>`) and advance local `main` via `scripts/tide promote <ref> --cleanup` (adding `--cleanup-ref tide/<id>` for each composed unit when promoting `preview`). Never push to a remote unless explicitly authorized.

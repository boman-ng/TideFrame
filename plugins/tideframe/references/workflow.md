# TideFrame Shared Workflow

Executable tool: [scripts/tide](../scripts/tide) (zero-dependency Python stdlib CLI; invoke via `python3 <plugin_dir>/scripts/tide`).

## Design Judgment

- **Independent parts, fewest moving parts**: satisfy each stated requirement through its own lever so changing one forces no change in another, and split units the same way. Among designs meeting every invariant, choose the one with the fewest parts, states, and knobs.
- **Remove what bears no load; reinforce what does**: delete anything whose removal breaks no invariant; add validation, isolation, or bounds only where a probe or test shows a realistic perturbation (bad input, partial failure, concurrency, exhaustion) breaks one. Minimalism never excuses dropping needed error handling; hardening never justifies layers for invariants nobody stated.

## Evidence & Verification

- **Evidence floor**: executed command/test output for execution claims; `file:line` for static claims. Never sign or rely on prose attestations or raw worker transcripts.
- **Behavioral tests**: a behavioral test fails when observable behavior breaks and keeps passing under any internal refactor that preserves it; a test that stays green when that behavior breaks, or goes red under such a refactor, is not behavioral. Never mock the logic under test, patch internal symbols, freeze global clocks, or race wall-clock sleeps — inject time, randomness, and I/O at the boundary and wait on explicit events. Never weaken, skip, or delete an assertion covering an unchanged external contract without explicit contract approval.
- **Structural guards**: legitimate only when the structure they lock is a contract consumed by an external tool or party (e.g., layer dependency rules, manifest integrity, link/leakage boundaries), not internal file counts or prose substrings.
- **Enforce over remind**: whenever a recurring defect class can be caught mechanically, add an automated check and delete the prose reminder.

## Reversibility & Convergence

- **True irreversibility boundary**: unpromoted local branches cost one `git branch -D` to undo. Reserve heavy scrutiny for irreversible boundaries: promotion to `main` or a release, live data migrations, external consumer contracts, secret exposure, or destroying unpushed work. A change crossing a product boundary (data, contract, secrets) ships with a rollback or recovery path, fail-closed handling of partial failure (no silent fallback to permissive or half-written state), explicit bounds where unbounded input or load can break it, and a negative or fault-injection test proving each safeguard holds.
- **Convergence circuit breaker**: keep repairing in place only while the failing diagnostic set narrows monotonically. If diagnostics stall, oscillate, or expose a broken premise, stop — rename the failed branch aside (`tide/quarantine/<id>`) for study and restart clean from `main` in a fresh context given only the quarantined diff, the failing output, and the stated invariants — never the stuck conversation — and re-frame the problem before rebuilding.

## Isolated Branches, Composition & Promotion

1. **Isolate work**: create an external `git worktree` on `tide/<id>` off `main` (never edit `main` directly). End every unit commit with `Unit-ID: <id>` and `Phase: rising|ebbing|hotfix` trailers (never type self-signed attestation trailers).
2. **Compose linearly (2+ units only)**: run `scripts/tide compose <ref1> <ref2> ... --onto main --into preview` to replay commits linearly with zero merge commits. Any conflicting unit returns to its builder for rebase; unit-level checks do not carry across a rebase.
3. **Attest `HEAD^{tree}`**: run the target repository's native verification commands via `scripts/tide gate --tier release --cmd "<cmd1>" --cmd "<cmd2>" ...` (pass `--ref preview` when composed). Never hand-write notes under `refs/notes/tideframe-attestations`.
4. **Independent promotion judge**: before asking to promote, run a fresh read-only judge on the actual diff and executed gate outputs (see [platform-agy.md](./platform-agy.md)). The judge checks the diff against Design Judgment and Evidence & Verification: unrequested coupling or parts, hardening without a demonstrated perturbation, missing safeguards at a crossed product boundary, non-behavioral tests or tests that game the oracle, and un-itemized `ebbing` test deletions; every finding cites `file:line` or executed output. Address blocking findings and re-run `scripts/tide gate` until approved or the human explicitly accepts the residual risk.
5. **Human promotion gate**: run `scripts/tide promote <ref> --dry-run` and present an outcome-first brief — what changed for the user, how to try it, the exact executed gate commands and tier, and the judge's verdict (plus any caveats, known-risk overrides, or degraded independence). After explicit human approval, remove the unit worktree (`git worktree remove <path>`) and advance local `main` via `scripts/tide promote <ref> --cleanup` (adding `--cleanup-ref tide/<id>` for each composed unit when promoting `preview`). Never push to a remote unless explicitly authorized.

# Isomorphic Synthesis Micro-Kernel (Domain II)

Platform-agnostic Domain II synthesis, convergence, and circuit-breaker contract shared by [rising](../skills/rising/SKILL.md) and [ebbing](../skills/ebbing/SKILL.md). Pair with [cognitive-addressing.md](./cognitive-addressing.md) for clean-room re-addressing, [verification-axioms.md](./verification-axioms.md) for zero-trust verification and the Five-Rung Evidence Ladder, and [git-channels-and-gates.md](./git-channels-and-gates.md) for Git channels, trailers, and `L0`–`L4` gate commands.

---

## 1. Execution Topology Selection

Select execution topology cleanly at two distinct levels without imposing arbitrary empirical worker or shard limits:

- **Across independent `tide/<phase>/<id>` units**: Execute file-disjoint orthogonal units concurrently in separate external worktrees anchored at `main` via the active host adapter; serialize only topologically dependent units (recording explicit `Depends-On:` trailers when one unit builds upon another).
- **Within one `tide/<phase>/<id>` unit**: Default to cohesive single-context execution ($O(1)$ zero communication loss) for one subsystem or coupled call chain unless the host runtime adapter enforces coordinator-worker delegation; escalate to interface-first orthogonal sharding (Section 4) only across $k \ge 2$ acyclic, file-disjoint modules inside that unit.

---

## 2. Coordinator-Defined Objective Signal Contract & Zero-Trust Verification

Whenever work is delegated to workers or subagents across any domain:

1. **Coordinator-Owned Objective Signal Schema (Zero Arbitrary Budgets)**:
   - In each delegation brief, the Coordinator explicitly defines the **objective evidence, structured signals, or hooks** the worker is required or permitted to return (for example: Git branch ref, commit SHA, tree SHA, gate pass/fail status, artifact path and checksum, raw log file path, or evidence-cited `file:line` audit records for read-only reviews).
   - Never hardcode arbitrary line-count or character-count budgets into the protocol; the Coordinator selects the exact objective schema suited to each task.
   - Prohibit unsolicited subjective narration, conversational filler, or inline raw log dumps — write detailed diagnostic or test logs to a file path and return only the path pointer.
2. **Zero-Trust Objective Verification & Anti-Oracle-Gaming**:
   - The Coordinator MUST NEVER read a worker's raw conversation transcript or accept subjective prose claims (Rung 1) as proof of correctness.
   - Treat every worker signal strictly as an **untrusted wake-up hook or pointer**. Before accepting, integrating, or promoting any output, the Coordinator independently verifies objective ground truth directly against the repository and deterministic gate artifacts (`git rev-parse`, Commit Trailers, `git diff --stat`, gate exit status/manifests, artifact checksums, or cited `file:line` locations).
   - **Anti-Oracle-Gaming Diff Inspection**: During direct Coordinator diff review, explicitly check test changes to verify:
     1. Hexagonal external ports are exercised with real lightweight doubles (not mocked core business logic or frozen global system clocks),
     2. Zero assertion weakening, skipping, tolerance widening, or deletion untraceable to an explicit entry in the human-approved Domain I contract was introduced (valid only across the three contract-authorized boundaries in [verification-axioms.md](./verification-axioms.md): approved `rising`/`hotfix` external contract updates, itemized One-Way Door `ebbing` D5 test purification backed by Two-Edit Litmus or `L0`/`L2` coverage proof, and `ebbing` D6 replacement of scar-locking assertions with assertions for the refined legitimate contract), and
     3. Zero newly introduced behavioral change-detector tests violating the Two-Edit Behavioral Test Litmus, prose lexical proxies (regex/literal surrogates for prose semantics or taste), or cross-layer duplicate guards already enforced by `L0` or strict CLI validators (while preserving legitimate structural guard tests per [verification-axioms.md](./verification-axioms.md)).

---

## 3. External Worktree Isolation, Single-Loop vs. Double-Loop Convergence & Quarantine

1. **External Worktree & Runtime Isolation**:
   - Provision `<wt_dir>` **strictly outside `<main_repo>`** (sibling directory or system temp directory) so `<main_repo>` remains clean and free of nested-worktree scan pollution.
   - Configure isolated virtual environments and build/test caches inside `<wt_dir>` so imports and build artifacts never shadow `<main_repo>`.
2. **Idempotent Prune & Branch Re-Entry**:
   - Run `git -C <main_repo> worktree prune`, then check `git -C <main_repo> show-ref --verify --quiet "refs/heads/tide/<phase>/<id>"`:
     - **Existing `refs/heads/tide/<phase>/<id>`** (in-flight refinement or crash re-entry): record `<pre_run_sha>` (`git -C <main_repo> rev-parse "refs/heads/tide/<phase>/<id>"`) and check out `git -C <main_repo> worktree add "<wt_dir>" "tide/<phase>/<id>"`.
     - **Brand-new `refs/heads/tide/<phase>/<id>`**: record `<pre_run_sha>=""` and create from `main` via `git -C <main_repo> worktree add -b "tide/<phase>/<id>" "<wt_dir>" main`.
3. **Single-Loop (`Rebutting Defeater`) Repair $\perp$ Double-Loop (`Undercutting Defeater`) Circuit Breaker**:
   - Run `./scripts/gate l0` $\rightarrow$ `./scripts/gate l1 --base main` $\rightarrow$ `./scripts/gate l2 --phase <rising|ebbing|hotfix>` sequentially inside `<wt_dir>` (using native toolchain fallback discovery from [git-channels-and-gates.md](./git-channels-and-gates.md) if `./scripts/gate` is absent). Format modified files with the repository's native formatter before `L0` to eliminate avoidable formatting round-trips.
   - Classify every failure cleanly by defeater class rather than counting arbitrary fixed retries:
     - **Single-Loop Repair (`Rebutting Defeater`)**: The implementation failed an Invariant while the Domain I framing and contract remain valid, and the failing diagnostic set **monotonically narrows** after each repair step. Continue repairing in place inside `<wt_dir>` until `L0 -> L1 -> L2` pass.
     - **Double-Loop Circuit Breaker (`Undercutting Defeater`)**: The failing diagnostic signature stalls (identical or wider failure set), oscillates across repairs, contradicts a Domain I assumption or external contract, or reveals an unresolvable design/dependency conflict. Immediately halt local repair and trip Quarantine Closure (Step 4) — never burn tokens patching around a broken premise.
   - **Liveness Guard (Anti-Hang Protection)**: Bounded liveness timeouts and watchdogs are NOT arbitrary retry cutoffs. Every potentially blocking test, build, or network command MUST run with a liveness notification or watchdog so silent OS/process hangs (deadlocks with zero output and no exit) trigger diagnostic sampling (`ps`, log tail, process teardown) and recovery or quarantine rather than indefinite silent waiting.
4. **Fail-Closed Quarantine, Lossless Rewind & Clean-Room Re-Addressing**:
   - When the Double-Loop circuit breaker trips (diagnostic stall, oscillation, unrecoverable liveness deadlock, or Undercutting Defeater):
     - Commit or snapshot the dirty diagnostic state onto `refs/heads/tide/quarantine/<phase>/<id>` (preserving `<phase>` for lossless forensics).
     - **Prevent Domain III leakage**: rewind `refs/heads/tide/<phase>/<id>` to `<pre_run_sha>` (`git -C <main_repo> update-ref "refs/heads/tide/<phase>/<id>" "<pre_run_sha>"`), or delete `refs/heads/tide/<phase>/<id>` (`git -C <main_repo> update-ref -d "refs/heads/tide/<phase>/<id>"`) if brand-new (`<pre_run_sha>` empty).
     - Remove `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`) and emit the blocked signal containing `refs/heads/tide/quarantine/<phase>/<id>`, the failing gate, and the diagnostic log path.
   - **Clean-Room Re-Addressing**: Drop the stuck worker's polluted context completely. Escalate **only objective Rung 4–5 forensic artifacts** (`refs/heads/tide/quarantine/<phase>/<id>` diff, raw executed gate stderr/log, and Domain I Invariants) to a clean-room arbitrator or back into [cognitive-addressing.md](./cognitive-addressing.md) to re-extract the Relational Skeleton and re-frame the contract. Discard any arbitration hypothesis lacking executed Rung 4–5 evidence.

---

## 4. Interface-First Orthogonal Sharding (Within One Multi-Module Unit)

When a single `refs/heads/tide/<phase>/<id>` unit spans $k \ge 2$ acyclic, file-disjoint modules:

1. **Commit & `L0`-Verify Shared Interfaces First**: Author shared cross-module interfaces/types in `<wt_dir>` on `refs/heads/tide/<phase>/<id>`, pass `./scripts/gate l0`, commit the contract anchor, and record `<interface_sha>`.
2. **Isolate Shards in Non-Composed Namespace**: Dispatch disjoint module shards via the host adapter in isolated external worktrees anchored at `<interface_sha>`, naming each temporary shard branch **`refs/heads/tide/shards/<phase>/<id>-shard-<k>`** (isolated outside composable `tide/{rising,ebbing,hotfix}/` prefixes so partial or crashed shards never leak into Domain III preview composition, while keeping flat `-shard-<k>` naming to prevent Git ref directory/file collisions). Enforce explicit per-shard owned-file whitelists, forbidden shared files, and isolated build caches.
3. **Scoped Verification & Commit Before Signal**: Require each shard to pass scoped `L0`–`L1`, commit all owned edits onto `refs/heads/tide/shards/<phase>/<id>-shard-<k>`, and emit the Coordinator-defined completion signal (`shard`, `branch`, `commit_sha`).
4. **Converge & Idempotent Cleanup**: Merge verified shard commits onto `refs/heads/tide/<phase>/<id>`, run unit-level `L0 -> L1 -> L2`, and idempotently delete **all** temporary `refs/heads/tide/shards/<phase>/<id>-shard-*` refs and shard worktrees on both convergence and `tide/quarantine/<phase>/<id>` rollback.

---

## 5. Clean Unit Emission

1. Strip temporary debug probes, dead exploratory branches, and redundant explanatory comments.
2. Emit an atomic commit (or clean logical commit chain) on `refs/heads/tide/<phase>/<id>` ending with standardized Commit Trailers ([git-channels-and-gates.md](./git-channels-and-gates.md)):
   - `Unit-ID: <id>`
   - `Phase: rising | ebbing | hotfix`
   - `Local-Attestation: L0=ok L1=ok L2=ok`
   - Optional `Depends-On: tide/<phase>/<id>` (when topologically stacked on another unpromoted unit)
3. Reclaim `<wt_dir>` (`git -C <main_repo> worktree remove --force "<wt_dir>"`) and emit the Coordinator-defined completion signal.

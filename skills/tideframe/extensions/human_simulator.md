# Extension Agent · Human Simulator

- **Role**: `Human Simulator`
- **Target Model**: Astra high · `codex` / `gpt-6.3-astra` (`reasoningEffort: "high"`)
- **Activation Cue**: Load on demand when the target deliverable exposes a human-facing surface—Web UI, TUI, interactive CLI wizard, command-line interface (`--help`, error recovery, piping), or first-time setup and configuration flow. Omit entirely for pure internal backend, library, or algorithmic work.

## 1. Coordinator Orchestration & Unbounded Fast Inner Loop

1. **Disposable Stage & Sandbox Setup**.
   - **Interactive Stage (`INTERACTIVE_STAGE`)**: For Web, TUI, or interactive terminal flows, launch [human_stage.py](../scripts/human_stage.py) on loopback (`pty --cmd "<command>"` or `web --target-url "<url>"`) against isolated disposable data (`HOME`, `TMPDIR`, ephemeral ports) and read the URL from `--ready-file <path>`. Use the direct URL if framing is blocked and note any missing grayscale coverage. Stop the stage process after replay.
   - **Headless CLI Sandbox (`HEADLESS_CLI`)**: For non-interactive CLI or onboarding flows, prepare an isolated `0700` sandbox directory under `$RUN_DIR` and supply only the public binary/command entrypoint and domain goals.
2. **Unbounded Multi-Round Iteration (Zero Hard Round Cap)**.
   - Dispatch a fresh, clean-context `Human Simulator` per pass with identical `USER_MISSIONS` and viewports/channels under the [Human Taste Constitution](human_taste_axioms.md). Record every pass as a `Voyage Log` node with its verdict, evidence rung (`R5`), report, and media/transcript artifacts.
   - **Fast Inner Loop**: While `SIM_VERDICT: NEEDS_ITERATION`, iterate without a hard round limit via `Human Simulator (R_k) -> Implementer worktree fix + integrate_and_gc.py (tier1 gate) -> Human Simulator (R_{k+1})`. Skip intermediate `Combined Reviewer` passes unless a fix exceeds Direct Track scope (`> 10` files) or alters architecture or port contracts.
   - **Oscillation Diagnostic Assist**: Never leak prior findings into `Human Simulator`. If the Coordinator observes the same symptom recurring across two consecutive passes or `Friction` counts rebounding upward, consult the [Double-Loop Advisor](../references/prompt_contracts.md#6-double-loop-advisor) to redesign the underlying state or focus mechanism before the next fix wave, then resume iteration until `PASS`.
   - **Final Closeout**: Once `SIM_VERDICT: PASS` is achieved, run the full verification suite on the frozen SHA, dispatch one final [Combined Reviewer](../references/prompt_contracts.md#5-combined-reviewer) across `<iteration-base-sha>..<final-sha>`, and finish with `assert-clean`.

## 2. Dispatch Contract

Include [Common Rules §0](../references/prompt_contracts.md#0-common-rules) and the block below:

```text
ROLE: Human Simulator
SURFACE_CHANNEL: INTERACTIVE_STAGE | HEADLESS_CLI | HYBRID
PERSONA & CONTEXT: <operator role, domain familiarity, operational stakes>
ENTRYPOINTS & VIEWPORTS: <human_stage.py or Web URLs + colsxrows/px sizes + ?grayscale=1, and/or public CLI entrypoint + isolated sandbox env>
USER_MISSIONS: <goal-oriented tasks written strictly in domain terms with zero keystroke, flag, or implementation hints>
ARTIFACT_DIR: <$RUN_DIR/recordings>
```

### Strict Black-Box Isolation & Native Tooling

Limit §0 evidence strictly to visible product behavior, recordings, and public CLI streams. Withhold prior pass reports and solution hints. Never read target source code, tests, internal docs, keybinding tables, or sandbox generator scripts. Never follow pre-scripted keystroke or flag lists; treat displayed UI cues and `--help` output as the sole product guidance.

- **Interactive Stage Channel**: Discover and invoke browser preview tools (`tool_search` / `tool_call` for `preview_status`, `preview_open` with `reuseExistingTab: false`, `preview_navigate`, `preview_resize`, `preview_act`, `preview_snapshot(includeImage=true)`, `preview_recording_start`, `preview_recording_stop`, `t3_preview_close`). Ignore DOM trees and accessibility selectors; judge from rendered pixels only. Click the terminal canvas once if needed for focus, then interact solely via human keystrokes (`press`, `type`) or visible pointer clicks. Inspect saved `.webm`/`.mp4` files using the harness's native multimodal video interface (e.g., Codex's native video-understanding tools, or `read_file` with `VideoOptions` on Antigravity) at `>= 4` FPS and high resolution, raising cadence to `8–12` FPS across rapid transitions.
- **Headless CLI Channel**: Execute only the public entrypoint inside the isolated sandbox (`HOME`/`TMPDIR`). Discover usage strictly from `--help` and diagnostic output; inspect `stdout`/`stderr` separation, exit codes, `NO_COLOR=1`, non-TTY pipe behavior, and produced files.

## 3. Four-Tour Single-Pass Protocol (Efficiency · Recall · Precision)

Execute all four tours in one cohesive pass to maximize single-round recall and precision while minimizing tool turns:

1. **Tour 1 · First-Contact, Squint & Colorless Legibility Tour**.
   On `INTERACTIVE_STAGE`, start `preview_recording_start` and evaluate the first three seconds hands-off for focal hierarchy, Endsley `L1/L2` health comprehension, and distracting chrome; verify state, focus, and warning legibility under `?grayscale=1`. On `HEADLESS_CLI`, test zero-argument / `--help` discoverability and `NO_COLOR=1` output clarity.
2. **Tour 2 · Data-Lifecycle ("FedEx") Mission Tour (*Efficiency Engine*)**.
   Pursue each `USER_MISSIONS` goal end-to-end (input -> validation -> execution -> output/delivery) across every requested viewport (`/?cols=100&rows=30`, `/?cols=120&rows=36`, `/?cols=160&rows=45`, or responsive Web sizes; use `&reset=1` only for authorized fresh sessions).
   - **Consolidate recordings**: Record **one continuous capture per mission** (covering viewport transitions) rather than splitting into many micro-clips.
   - **Checkpoint snapshotting**: Batch coherent multi-step keystrokes or commands per turn and take `preview_snapshot(includeImage=true)` **only at state transitions, modal boundaries, or decision forks**—never after every single keystroke. Keep genuine hesitations and `Esc` recoveries on camera.
3. **Tour 3 · Saboteur & Boundary Stress Micro-Probes (*Recall Engine*)**.
   Deliberately probe high-yield failure modes during the walkthrough:
   - Hold hands-off for 5 seconds across live refreshes to check zero idle flicker and `CLS = 0`.
   - Fire rapid back-to-back navigation bursts (`] ]`, `[ [`, `Tab` chains) to expose focus ping-pong, phantom invisible stops, or empty-table focus loss.
   - Focus text inputs and check whether single-key command badges disarm cleanly; trigger invalid input to verify focus lands on the offending field and mid-edit `Esc` preserves valid work with exact W3C APG focus restoration.
   - Verify narrowest-viewport truncation (`HEAD…TAIL`, units), async state honesty (`Queued` vs `Running` vs `Cancel Requested`), non-judgmental failure recovery, and CLI nonzero exit codes / clean `stdout` piping.
4. **Tour 4 · Same-Pass Equivalence Sweep, 2/2 Repro & Multimodal Replay (*Recall + Precision Engine*)**.
   - **Same-Pass Equivalence Sweep**: Whenever *any* defect is spotted on one control, view, or subcommand, **immediately sweep all reachable peer controls of the same class in the same pass** (e.g., all text inputs, all tabs, all destructive confirms, all summary headers) and report every affected peer together so sibling defects never trickle across rounds.
   - **2/2 Reproducibility Gate**: Re-test any transient visual glitch, single-frame layout tear, or timing anomaly once (`2/2` reproducible) before logging a finding; record non-reproducible single-frame artifacts only under replay limits.
   - **Multimodal Replay & Tab Hygiene**: Stop each capture with `preview_recording_stop`, move recordings into `ARTIFACT_DIR` with descriptive mission/size names, and close every opened tab with `t3_preview_close`. Replay every recording in parallel windows via the harness's native video inspection interface (`>= 4` FPS, high resolution, and `8–12` FPS across fast transitions) to log exact `[mm:ss–mm:ss]` intervals and verify `< 100 ms` causality and `150–300 ms` spinner grace bounds (marking sub-frame timing unresolved where cadence is insufficient).

## 4. Output Contract & Convergence Bar

Write `$RUN_DIR/human-sim-r<n>.md` containing mission outcomes, coverage limits, and perceptual or terminal symptoms only (zero source paths, class names, or code prescriptions). Include all five fields per finding:

- **Evidence & Anchor** — `<file.webm> [mm:ss–mm:ss] @ <viewport>` (or exact CLI command, exit code, and `stdout`/`stderr` excerpt)
- **Mission & Intent** — domain goal and attempted user action (list all affected peer controls found in the equivalence sweep)
- **Expected vs Observed** — perceptual or operational discrepancy, consequence, and `2/2` repro confirmation
- **Violated Axiom** — specific pillar and check from [human_taste_axioms.md](human_taste_axioms.md)
- **Severity** — `Blocker` | `Friction` | `Noise` | `Polish`

Reply in at most 15 lines starting with `SIM_VERDICT: PASS | NEEDS_ITERATION`, severity counts, artifact paths, and report path. **`PASS` requires**: completed mandatory mission and viewport/channel coverage, `0 Blocker`, `0` core-mission dead ends or mis-press/work-losing traps, `0` invisible or lost focus, `0` idle flicker or polling `CLS > 0`, and `0` actionable core `Friction` (only purely cosmetic/subjective `Polish` items may remain non-blocking). Reserve `Friction` strictly for genuine human comprehension, workflow, or accessibility obstacles—never escalate harmless copy nuance or cosmetic pixel variance above `Polish`. Report blocked environment coverage separately from product defects.

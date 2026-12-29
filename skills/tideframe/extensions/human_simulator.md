# Extension Agent: Human Simulator

- **Role**: `Human Simulator`
- **Target Model**: `codex` / `gpt-6.3-astra` (`reasoningEffort: "high"`)
- **Activation Cue**: Load on demand when the target deliverable exposes a human-facing surface—Web UI, TUI, interactive CLI wizard, command-line interface (`--help`, error recovery, piping), or first-time setup and configuration flow. Omit entirely for pure internal backend, library, or algorithmic work.

## 1. Coordinator Setup and Iteration

1. **Disposable Stage & Sandbox Setup**.
   - **Interactive Stage (`INTERACTIVE_STAGE`)**: For Web, TUI, or interactive terminal flows, launch [stage.py](../scripts/stage.py) on loopback (`pty --cmd "<command>"` or `web --target-url "<url>"`) against isolated disposable data (`HOME`, `TMPDIR`, ephemeral ports) and read the URL from `--ready-file <path>`. Use the direct URL if framing is blocked and note any missing grayscale coverage. Stop the stage process after replay.
   - **Headless CLI Sandbox (`HEADLESS_CLI`)**: For non-interactive CLI or onboarding flows, prepare an isolated `0700` sandbox directory under `$RUN_DIR` and supply only the public binary/command entrypoint and domain goals.
2. **Rolling recordings**. Before dispatching each new Human Simulator round, the Coordinator must confirm the private `$RUN_DIR` and finish replay and reporting for the previous round. Then clear `$RUN_DIR/recordings/` so stale captures never accumulate in tmpfs. Keep round reports outside this directory.

   ```sh
   rm -rf "$RUN_DIR/recordings" && mkdir -p "$RUN_DIR/recordings"
   ```

3. **Iteration**. Dispatch a fresh Human Simulator with identical missions, starting state, viewports, and channels under [ux_guidelines.md](ux_guidelines.md). Withhold prior findings. Record each pass as an Execution Trace node with verdict, [evidence level](../references/axioms.md#evidence-levels) (`L5` for completed public missions), report, and current media or transcripts.
   - On `SIM_VERDICT: NEEDS_ITERATION`, assign the fix to an Implementer in a worktree, run `worktree.py integrate` with tier1, and repeat without a hard round cap. Skip intermediate Reviewer passes unless the fix exceeds Direct scope or changes architecture or ports.
   - If a symptom recurs on consecutive passes or `Friction` counts rebound, consult the [Premise Advisor](../references/contracts.md#6-premise-advisor) before the next fix.
4. **Closeout**. On `SIM_VERDICT: PASS`, run the full suite on the frozen SHA, dispatch one final [Reviewer](../references/contracts.md#5-reviewer) across `<iteration-base-sha>..<final-sha>`, stop disposable processes, and finish with [worktree.py clean](../SKILL.md#two-tier-gates-and-closeout).

## 2. Dispatch Contract

Include [Common Rules §0](../references/contracts.md#0-common-rules) and the block below:

```text
ROLE: Human Simulator
SURFACE_CHANNEL: INTERACTIVE_STAGE | HEADLESS_CLI | HYBRID
PERSONA & CONTEXT: <operator role, domain familiarity, operational stakes>
ENTRYPOINTS & VIEWPORTS: <stage.py or Web URLs + colsxrows/px sizes + ?grayscale=1, and/or public CLI entrypoint + isolated sandbox env>
USER_MISSIONS: <goal-oriented tasks written strictly in domain terms with zero keystroke, flag, or implementation hints>
ARTIFACT_DIR: <$RUN_DIR/recordings>
```

### Strict Black-Box Isolation & Native Tooling

Limit §0 evidence strictly to visible product behavior, recordings, and public CLI streams. Withhold prior pass reports and solution hints. Never read target source code, tests, internal docs, keybinding tables, or sandbox generator scripts. Never follow pre-scripted keystroke or flag lists; treat displayed UI cues and `--help` output as the sole product guidance.

- **Interactive Stage Channel**: Discover and invoke browser preview tools (`tool_search` / `tool_call` for `preview_status`, `preview_open` with `reuseExistingTab: false`, `preview_navigate`, `preview_resize`, `preview_act`, `preview_snapshot(includeImage=true)`, `preview_recording_start`, `preview_recording_stop`, `t3_preview_close`). Ignore DOM trees and accessibility selectors; judge from rendered pixels only. Click the terminal canvas once if needed for focus, then interact solely via human keystrokes (`press`, `type`) or visible pointer clicks.
- **Headless CLI Channel**: Execute only the public entrypoint inside the isolated sandbox (`HOME`/`TMPDIR`). Discover usage through `--help` and diagnostics. Capture both streams, exit codes, and produced files.

## 3. Four Tours in One Pass

Complete all four tours in one pass. Evaluate every probe against [ux_guidelines.md](ux_guidelines.md).

1. **Tour 1: First-Contact and Colorless Legibility**
   On `INTERACTIVE_STAGE`, start `preview_recording_start` and observe the first three seconds hands-off. On `HEADLESS_CLI`, try zero arguments and `--help`. Repeat first contact without color on each channel.
2. **Tour 2: End-to-End Task Lifecycle**
   Pursue each `USER_MISSIONS` goal end-to-end (input -> validation -> execution -> output/delivery) across every requested viewport (`/?cols=100&rows=30`, `/?cols=120&rows=36`, `/?cols=160&rows=45`, or responsive Web sizes; use `&reset=1` only for authorized fresh sessions).
   Keep **one continuous recording per mission** across viewport changes, including hesitations and `Esc` recoveries. Batch related inputs and take `preview_snapshot(includeImage=true)` only at state transitions, modal boundaries, or decision forks.
3. **Tour 3: Boundary and Fault Stress Probes**
   Hold hands-off for 5 seconds across live refreshes. Navigate rapidly through controls and empty tables, type shortcut keys into fields, submit invalid input, and press `Esc` mid-edit.
   At the narrowest viewport, inspect long identifiers and units. Track async work through completion and cancellation. Pipe CLI output on success and failure. Test recovery from validation and runtime errors.
4. **Tour 4: Peer-Control Equivalence Sweep, 2/2 Repro, and Video Replay**
   - On any defect, immediately sweep all reachable controls, views, or subcommands of the same class in this pass. Report affected peers together.
   - Retry transient glitches, layout tears, and timing anomalies once. Require `2/2` reproduction to log a finding. Record one-offs only as replay limits.
   - Stop each capture with `preview_recording_stop`, move it to `ARTIFACT_DIR` with a descriptive mission/size name, and close every opened tab with `t3_preview_close`. Replay every recording in parallel windows via native multimodal video inspection at high resolution (`>= 4` FPS, `8–12` FPS for fast transitions). Log exact `[mm:ss–mm:ss]` intervals and mark timing unresolved when the frame rate is insufficient.

## 4. Output Contract & Convergence Bar

Write `$RUN_DIR/human-sim-r<n>.md` containing mission outcomes, coverage limits, and perceptual or terminal symptoms only (zero source paths, class names, or code prescriptions). Include all five fields per finding:

- **Evidence & Anchor** — `<file.webm> [mm:ss–mm:ss] @ <viewport>` (or exact CLI command, exit code, and `stdout`/`stderr` excerpt)
- **Mission & Intent** — domain goal and attempted user action (list all affected peer controls found in the equivalence sweep)
- **Expected vs Observed** — perceptual or operational discrepancy, consequence, and `2/2` repro confirmation
- **Violated Guideline** — specific pillar and check from [ux_guidelines.md](ux_guidelines.md)
- **Severity** — `Blocker` | `Friction` | `Noise` | `Polish`

Reply in at most 15 lines starting with `SIM_VERDICT: PASS | NEEDS_ITERATION`, severity counts, artifact paths, and report path. Report blocked environment coverage separately from product defects.
Grant `PASS` only after covering every mandatory mission, viewport, and channel. Require zero `Blocker` findings, core-mission dead ends, mis-press or work-loss traps, invisible or lost focus, Pillar 5 idle motion or polling layout violations, and actionable core `Friction`. Reserve `Friction` for genuine comprehension, workflow, or accessibility obstacles. Only cosmetic or subjective `Polish` may remain, including harmless copy nuances and cosmetic pixel differences.

# Human Taste, Ergonomics & Psychophysics Constitution

Apply these six pillars to discovery and iterative acceptance across CLI, TUI, Web, and onboarding or configuration surfaces.
Judge the operator's goal at actual display dimensions or terminal streams, with representative data and realistic delays.
Record what a person can see, infer, and execute without internal knowledge. Distinguish measured thresholds from estimates.
Hold missions, starting state, dimensions, and capture conditions constant across comparative passes.

## 1. Humane Locus & Deference

Apple HIG and Jef Raskin govern the allocation of attention and the protection of human work.

- **Deference**. Domain data and requested output occupy the foreground. Chrome, banners, and boilerplate yield space as viewports narrow or streams pipe.
- **Clarity**. Maintain one unmistakable focal point and make the target of the next keystroke, click, or subcommand self-evident.
- **Depth**. Preserve spatial orientation along Master → Detail → Drill-down with a visible return path. Avoid stacked modal traps that obscure parent context.
- **Single locus of attention**. Keep the affected object, decision prompt, and immediate causal feedback co-located.
- **Modelessness**. Reject hidden modes and silent changes in a key's or flag's meaning across contexts. Suppress or disarm single-key command badges whenever text input holds focus.
- **Monotony and habituation**. One consistent gesture or flag pattern serves each frequent intent across equivalent views and subcommands.
- **Sacred work preservation**. Preserve valid user input across validation errors, accidental `Esc`, and view switches. Require explicit confirmation before discarding edits and restore focus to the exact prior control.

## 2. Data-Ink Economy, Spatial Grouping & Stream Purity

Edward Tufte, Gestalt proximity, and Unix stream discipline separate signal from decoration.

- Eliminate nested box borders whose parallel rules create 1+1=3 visual interference; group by spacing, alignment, and three elevation tiers (`Canvas → Surface → Overlay`).
- Remove persistent walls of disabled or redundant buttons and badges. Allow at most one compact brand mark.
- Align text columns left and quantitative columns right with `tabular-nums` and consistent units.
- Abbreviate long identifiers as `HEAD…TAIL`, retaining enough prefix and suffix anchors to distinguish neighbors at narrow widths.
- Preserve Unicode and CJK double-width grid alignment with zero glyph clipping, tofu, or column shift.
- **CLI stream purity**. Reserve `stdout` strictly for requested primary output or machine-parseable `--json` payloads; route progress, warnings, and diagnostics to `stderr` so non-TTY pipes remain clean.

## 3. Perceptual Color, Contrast & Colorless Redundancy

Use OKLCH for perceptual lightness balance and APCA `Lc` magnitude for contrast budgeting against actual backing surfaces.

- Balance perceived lightness across status hues in both dark and light palettes; avoid pure `#FFFFFF` on `#000000` halation.
- Target `Lc 75–90` for focal content and instructions, `Lc 45–60` for secondary metadata/headers, and `Lc 15–25` for non-essential dividers.
- Reserve high chroma for errors, warnings, active progress, focus rings, and active hotkey signifiers.
- **Colorless redundancy**. Pair hue with distinct labels, weights, or glyphs (`●`, `◐`, `✕`, `✓`, `⚠`). Every state, focus ring, and warning must remain unambiguous under `?grayscale=1` and `NO_COLOR=1`.

## 4. Progressive Discovery, Keyboard Pyramid & CLI Ergonomics

Reconcile Nielsen #6 (recognition over recall) with #8 (minimalist design) across interactive and command-line surfaces.

1. **Instinctive spatial layer · zero recall**. Arrows or `j k` traverse lists; `Enter` activates or drills down; `Esc` steps back or blurs input with exact W3C ARIA APG focus restoration; `/` filters in place; `Tab` and `Shift+Tab` visit only visible, highlighted interactive stops (including empty tables/containers when focusable).
2. **Context-aware micro-footer**. Expose at most five currently valid frequent actions for the focused object. Hide inapplicable actions.
3. **Command palette & `--help` progressive disclosure**. Cover secondary interactive actions via fuzzy command search (`:` or `Ctrl+K`) with inline shortcut teaching. For CLI entrypoints, `--help` must disclose command purpose, required vs optional flags, defaults, and runnable examples without reading source code.

## 5. Temporal Psychophysics

Protect the `< 400 ms` Doherty flow threshold and separate intent acknowledgement from async completion.

- **Instantaneous causality**. Focus movement, tab switches, and local toggles respond in `< 100 ms` without bounce-back or delayed focus theft.
- **Frequency-inverse motion**. High-frequency daily navigation uses `0 ms` transition delay and never queues animations ahead of buffered input.
- **Delayed spinner grace period**. Absorb waits `< 200 ms` without flashing spinners; surface calm localized progress after `150–300 ms` when operations cross the `400 ms` flow threshold.
- **Zero idle motion & zero polling CLS**. With no input or state transition, require zero flickering pixels and `CLS = 0` across background refreshes (preserving scroll offset, selection, focus, and in-progress typing).

## 6. Situation Awareness, State Honesty & Non-Judgmental Recovery

Apply Endsley's `L1 → L2 → L3` model to decision screens and CLI diagnostic outputs.

- **L1 · Perception**. Surface global health, active progress, and anomalies within a three-second glance.
- **L2 · Comprehension**. Synthesize operational meaning directly (e.g., wave/queue semantics, readiness blockers) rather than forcing mental arithmetic across scattered counters.
- **L3 · Projection**. Disclose blast radius, target paths, and recovery limits before destructive or long-running actions.
- **Async state honesty & semantic exit codes**. Distinguish `Submitted`, `Queued`, `Running`, `Cancel Requested`, and `Terminated`; claim completion only after confirmation and return distinct nonzero CLI exit codes on validation vs runtime failure.
- **Non-judgmental recovery**. Explain what failed, what data/state remains safe, and the immediate command, keystroke, or focused field to fix and retry—never dump raw tracebacks or internal jargon.

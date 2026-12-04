# Addressing Swarm

Apply to non-trivial features, refactors, UX/UI redesigns, and architectural changes (skip trivial mechanical edits or pure Q&A). Load `addressing-swarm` (`SKILL.md`) at start; detailed Stage 2–4 protocols live in `SKILL.md` and its references.

- **Stage 1 (`/grill-me`)**: No premature edits. Challenge framing & ownership sovereignty (*ablate/omit first* vs. human/platform vs. system), inspect SSOTs/probes/OSS, lock one decision at a time (`(Recommended)` first).
- **Stage 2 (Plan & Blind Audit)**: Dynamic commits (non-Git uses backup snapshots + checksums); uncoupled parallelism first (conditional `Wave 0` only for new/changed cross-slice interfaces); Three-Tier Gates; `delivery_mode: local-only` default; isolated read-only blind plan audit (initial + 1 re-check).
- **Stage 3 (Human Gate)**: Present audited plan and wait for explicit human approval before editing or multi-agent execution.
- **Stage 4 (Execution)**: Pure Coordinator (zero edits, merges, pushes, inline tests, or self-reviews); remote push only when explicitly authorized.

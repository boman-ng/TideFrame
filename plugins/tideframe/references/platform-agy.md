# Antigravity (AGY) Runtime Adapter

Binds TideFrame onto Google Antigravity (`agy`) primitives without overriding user sovereignty or single-context preference.

- **Default execution topology**: **one clean builder context** operating in an external `git worktree`, plus **one independent promotion judge** in a fresh read-only context. Keep verbose test/build logs out of the human alignment conversation (capture to file or concise summary). Start judge and clean-restart contexts fresh (never forked from the builder).
- **Cross-family promotion judge**: when AGY exposes a model family different from the builder's, run the promotion judge on a different model family (never hardcode model names into target repositories). If a different family is unavailable, run a fresh same-family read-only context and state plainly in the promotion brief that cross-family independence was degraded.
- **No default-on `swarm`**: do not spawn multi-agent `swarm` orchestration for routine single-unit work. Use `swarm` only when needed for cross-family judging, genuinely concurrent orthogonal units (2+), or when the user explicitly invokes `/swarm`.
- **Fail-closed model inheritance**: keep routine building and subagent work on the inherited model unless the user explicitly asks to switch; never silently escalate cost tiers.
- **Liveness**: rely on host command timeouts and `NotificationTimeoutSeconds` rather than prose retry counts; surface stalled work promptly instead of waiting indefinitely.
- **Language & interaction**: match the user's conversation language in briefs, contracts, and clarifying questions; batch small independent preferences rather than forcing unnecessary turns, while isolating high-impact coupled trade-offs.

# TideFrame

Apply to non-trivial software evolution (`rising` capability synthesis and iterations, `ebbing` structural compaction, `hotfix` preemption, `preview` composition, and `main` promotion); skip trivial mechanical single-line edits or pure Q&A. Load `tideframe` (`SKILL.md`) at start and enforce four orthogonal invariants:

- **Teleological Separation**: Separate rigid **Invariants** (external behavior, UX acceptance, security/performance envelopes) from replaceable **Heuristics** (internal module layout, algorithms); replace non-binding priors whenever a simpler native design satisfies all invariants.
- **Experiential Governance**: Focus human attention on upstream intent boundaries and downstream `Preview Artifact` judgment; enforce code and regression correctness via deterministic `L0`–`L4` machine gates.
- **Git-Native State Isomorphism**: Maintain zero external coordination databases; map all state onto standard Git refs (`main`, `preview`, `topic/*`, `parked/*`, `quarantine/*`), `tree` hashes, Commit Trailers, and content-addressed tree attestations.
- **Compute-Proportional Elasticity**: Default to $O(1)$ single-context synthesis inside an external isolated worktree; shard concurrently only across acyclic orthogonal modules after committing `L0`-verified shared interfaces.
- **Local-Only Boundary**: Default to `local-only`; never push to a remote or promote `refs/heads/main` without explicit human authorization.

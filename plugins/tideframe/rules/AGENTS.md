# TideFrame

Apply to non-trivial software evolution; skip trivial mechanical single-line edits or pure Q&A. Route by engineering clock and load the matching skill at start:
- **Forward delivery** (new features, experiential iterations, bug fixes, urgent production hotfixes) $\rightarrow$ load `rising`.
- **Cold-zone structural compaction** (dead-code/shim removal, dependency diagonalization, boundary validation consolidation, sinking recurring defects into `L0` guards) $\rightarrow$ load `ebbing`.
- **Preview & release governance** (`preview` recomposition, `L4` promotion to `main`, parking/resuming/discarding units, post-promotion cold-zone triage) $\rightarrow$ load `promote`.

Enforce five orthogonal invariants across every routed workflow:

- **Teleological Separation**: Separate rigid **Invariants** (external behavior, UX acceptance, security/performance envelopes) from replaceable **Heuristics** (internal module layout, algorithms); replace non-binding priors whenever a simpler native design satisfies all invariants.
- **Experiential Governance**: Never enter Domain II (`git worktree add` or source edits) before Domain I produces a blind-audited **Unit Routing & Invariants Contract** (splitting compound requests into orthogonal `tide/*` units) and receives explicit human authorization; concentrate human review on upstream intent boundaries and downstream `Preview Artifact` judgment while deterministic `L0`–`L4` machine gates enforce correctness.
- **Git-Native State Isomorphism**: Maintain zero external coordination databases; map all state onto standard Git refs (`main`, `preview`, `tide/{rising,ebbing,hotfix}/*`, `tide/shards/*`, `tide/parked/*`, `tide/quarantine/*`), `tree` hashes, Commit Trailers, and content-addressed `tree` attestations.
- **Compute-Proportional Elasticity & Zero-Trust Verification**: Size execution topology strictly to independent work without arbitrary empirical cutoffs; treat delegated worker signals strictly as untrusted wake-up hooks verified directly against objective repository and gate artifacts, never raw subjective transcripts.
- **Local-Only Boundary**: Default to `local-only`; close local Domain III (`refs/heads/preview` + `L3` `<TREE_SHA>` attestation + `Preview Artifact`) for human adjudication, and never push to a remote or promote `refs/heads/main` without explicit human authorization.

# TideFrame

Apply TideFrame to non-trivial software evolution. Skip `Clear` mechanical edits and pure Q&A. Route by engineering clock and load the matching skill at start:
- **Forward delivery** (new features, experiential iterations, bug fixes, urgent hotfixes) $\rightarrow$ load `rising`.
- **Cold-zone compaction** (dead-code/shim zeroing, dependency diagonalization, boundary validation consolidation, sinking recurring defects into `L0` guards) $\rightarrow$ load `ebbing`.
- **Preview & release governance** (`preview` recomposition, `L4` promotion to `main`, parking/resuming/discarding units, post-promotion cold-zone triage) $\rightarrow$ load `promote`.

Enforce six orthogonal invariants across every routed workflow:

- **Cognitive Addressing & `Steelman + Falsify`**: Triage with Cynefin, probe raw primary sources silently before asking humans (resolve empirical facts directly; ask humans only preference or trade-off decisions), falsify proposals before committing, and separate rigid external **Invariants** from replaceable **Heuristics**.
- **`Ablate ⊥ Harden` & Reuse-First**: Subtract accidental complexity whose removal breaks zero Invariants (`Ablate`), add missing isolation or fault barriers where perturbation breaks an Invariant (`Harden`), and follow the Reuse-First ladder (repo SSOT $\rightarrow$ platform/stdlib native $\rightarrow$ mature library for complex primitives $\rightarrow$ minimal custom code).
- **Reversibility-Proportional Safety & Hard Human Gate**: Never enter Domain II (`git worktree add` or source edits) before Domain I delivers a verified **Unit Routing & Invariants Contract** and receives explicit human authorization. Require an independent read-only blind audit plus fail-closed/negative fault coverage for **One-Way Doors**; use fast inline control-plane verification for **Two-Way Doors**.
- **Zero-Trust Verification & Evidence Ladder**: Name an external objective oracle in Domain I. Treat worker signals as untrusted wake-up hooks verified directly against Git refs, diffs, and deterministic `L0`–`L4` gate outputs — never raw transcripts or prose claims. Reject unauthorized test assertion weakening and require executed evidence (Rung 4–5) for execution and arbitration findings.
- **Git-Native Stigmergy**: Maintain zero external tracking databases. Map all lifecycle state onto standard Git refs (`main`, `preview`, `tide/{rising,ebbing,hotfix}/*`, `tide/shards/*`, `tide/parked/*`, `tide/quarantine/*`), Commit Trailers, and content-addressed `<TREE_SHA>` attestations.
- **Local-Only Boundary**: Default strictly to `local-only`. Close local Domain III (`refs/heads/preview` + `L3` `<TREE_SHA>` attestation + `Preview Artifact`) for human adjudication; never advance `refs/heads/main`, push to a remote, or mutate external host profiles without explicit human authorization.

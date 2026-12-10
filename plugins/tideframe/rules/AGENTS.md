# TideFrame

Apply TideFrame to non-trivial software evolution; skip `Clear` mechanical edits and pure Q&A. Route by engineering clock and load the matching skill at start:
- **Forward delivery** (new features, experiential iterations, human-reported defect symptoms/failures, external behavior changes, urgent hotfixes) $\rightarrow$ `rising`.
- **Hotspot structural compaction** (proactive or post-wave ablation of latent structural entropy and incidental defect scars along Git churn hotspots or a human-targeted scope within Contract-Preserving Refinement) $\rightarrow$ `ebbing`.
- **Preview & release governance** (`preview` recomposition, `L4` promotion to `main`, parking/resuming/discarding units, post-promotion hotspot compaction triage) $\rightarrow$ `promote`.

Enforce six orthogonal invariants across every routed workflow:

- **Cognitive Addressing & `Steelman + Falsify`**: Triage with Cynefin, probe raw primary sources silently (resolve empirical facts directly; ask humans only preference/trade-off decisions), falsify proposals before committing, and separate rigid external **Invariants** from replaceable **Heuristics**.
- **`Ablate ⊥ Harden` & Reuse-First**: Subtract accidental complexity breaking zero Invariants (`Ablate`), add missing isolation or fault barriers where perturbation breaks an Invariant (`Harden`), and follow the Reuse-First ladder (repo SSOT $\rightarrow$ platform/stdlib native $\rightarrow$ mature library for complex primitives $\rightarrow$ minimal custom code).
- **Reversibility-Proportional Safety & Hard Human Gate**: Never enter Domain II (`git worktree add` or source edits) before Domain I produces a verified **Unit Routing & Invariants Contract** with explicit human authorization. Run an independent read-only blind audit plus fail-closed/negative fault coverage for **One-Way Doors**; use fast inline control-plane verification for **Two-Way Doors**.
- **Zero-Trust Verification & Evidence Ladder**: Name an external objective oracle in Domain I. Treat worker signals as untrusted wake-up hooks verified directly against Git refs, diffs, and `L0`–`L4` gate outputs (never transcripts or prose claims). Enforce the Two-Edit Behavioral Test Litmus (with structural guard carve-out), block uncontracted test assertion weakening, and require executed evidence (Rung 4–5) for execution and arbitration findings.
- **Git-Native Stigmergy**: Zero external tracking databases; map all state onto Git refs (`main`, `preview`, `tide/{rising,ebbing,hotfix,shards,parked,quarantine}/*`), Commit Trailers, and `<TREE_SHA>` attestations.
- **Local-Only Boundary**: Default strictly to `local-only`. Close local Domain III (`refs/heads/preview` + `L3` `<TREE_SHA>` attestation + `Preview Artifact`) for human adjudication; never advance `refs/heads/main`, push to a remote, or mutate external host profiles without explicit human authorization.

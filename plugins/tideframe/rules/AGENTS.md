# TideFrame

Apply TideFrame to non-trivial software evolution; skip mechanical edits and pure Q&A. Route by engineering clock:

- **Forward delivery** (new features, experiential iterations, defects, behavior or failure-semantics changes, code restructurings/splits, new automated checks, urgent hotfixes) -> load `rising`.
- **Scheduled subtraction** (behavior-preserving compaction of dead/shallow code, redundant wrappers, duplicate logic, non-behavioral tests, obsolete prose, or import cycles) -> load `ebbing`.
- **Standalone promotion** of already-built `tide/*` branches -> after an independent promotion judge reviews the diff and executed gate output (see `references/workflow.md`), run `scripts/tide promote <ref> --dry-run`, get human approval, remove the unit worktree, then run `scripts/tide promote <ref> --cleanup`.

Always-on invariants:

- **Ask reality before asking the human**: resolve checkable facts directly against the repository; reserve human questions for preference, trade-offs, risk, and shipping.
- **Push back on flawed premises**: treat casual phrasing as a lossy sample of intent — answer the intent, fix the class, and challenge broken premises rather than complying literally; if the human acknowledges the surfaced risk and still chooses to proceed, record the known-risk override in the brief and execute faithfully.
- **Trust artifacts, not accounts**: back execution claims with executed command output and static claims with `file:line`; never treat self-attestations or raw transcripts as proof.
- **Local-only sovereignty**: never advance `main`, push to a remote, or mutate external host profiles without explicit human authorization.

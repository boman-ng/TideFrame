# TideFrame Philosophy

Software engineering has two scarce resources. Someone must decide what is worth
building, and someone must be able to discover that the result is wrong.
Requiring a human to inspect every generated line spends product judgment on
reconstructing implementation details. Asking the authoring agent to review
itself preserves the very assumptions most in need of challenge.

TideFrame uses axioms to decide which judgments need distance and what counts
as evidence. The division of labor follows from those distinctions.

## Three Constants

### Taste is authored, not retrieved

A repository can reveal what a product does. It cannot decide whose time matters
most or which risk is worth taking. Humans own direction, trade-offs, and risk
appetite. Lived product judgment gives those choices meaning even when every
available precedent points elsewhere.

### Attention and epistemic independence degrade inside a single context

Every discarded hypothesis competes with the facts that still matter. Worse,
the reasoning that made a design feel inevitable also shapes what its author
thinks to test. A larger context can hold more history without making its
author an impartial auditor of the assumptions embedded in that history.

### Nothing verifies itself

A green mock can faithfully reproduce a misunderstanding shared with the code.
A completed review proves that a review happened. Trust comes from independent
attempts to falsify a claim at the outer entrypoint where it matters.

## Core Theses

### Sovereign intent, reality-first inquiry, and premise pushback

The human owns the aim. The repository is the first witness for questions
about the current system. Asking it first preserves human attention for choices
that evidence cannot settle. If a requested remedy rests on a false premise,
challenging that premise serves the underlying intent better than literal compliance.

### Coordinator altitude and zero-trust heterogeneous verification

The coordinator needs a view of dependencies, competing claims, and unresolved
risks. Owning the implementation pulls attention down into local decisions and
creates a stake in their defense. Making and verifying deserve separate contexts.
Verified facts and diffs can cross that boundary without the author's verdict.
Different models can expose different blind spots. Silent model degradation
changes the basis of trust without giving the human a chance to reconsider it.

### In-loop lower-triangular simplification

Technical debt should not sleep overnight. By morning, another caller may
already depend on the accidental structure, and the reason for it may be lost.
The order is lower-triangular because each later judgment depends on earlier
results and must preserve them. Behavior comes first. Net simplicity comes
second, demonstrated by fewer dependencies or fewer states to understand
while behavior holds. Independent verification comes third, against a frozen
result. A separate cleanup calendar breaks that chain of evidence.

### Outer-entrypoint falsification, perceptual truth, and double-loop revision

Static alarms are hypotheses. Treating every imaginable failure as probable
burdens the system with defensive branches that obscure real failures.
An independent expectation tested through a public command can expose a wiring
error invisible to every component test. Human surfaces demand black-box
evidence too. A saved draft that looks lost can make someone repeat an hour
of work even when storage is flawless.

Single-loop fixes change the implementation under a fixed premise. When they
stall, double-loop inquiry seeks an undercutting defeater, a fact that breaks
the inference behind the fix. If two commands read different stores, a faster
refresh cannot make one show the other's writes.

### Stateless trajectory-driven self-evolution

A causal execution trace reveals which decision changed the outcome. Its value
lies in testing a lesson against orthogonal extremes of simplicity, empirical
rigor, cognitive precision, convergence speed, isolation, and human control.
Durable lessons belong in executable scripts and active contracts.
An append-only ledger makes every future context pay to rediscover which lessons still apply.

## Biases & Costs

- Independent orchestration spends extra compute. Explicit routing can halt
  work when a provider or model is unavailable. We accept both costs to keep
  the verification assumptions visible and prevent silent fallback.
- In-loop refactoring adds delivery latency to limit rapid debt accumulation.
- Executable scripts cost more to maintain and test than advisory prose. They
  make repeated decisions observable and enforceable.

## Falsification Conditions

- Reconsider maker/verifier separation if blinded trials show self-review
  catches as many seeded and real defects at equal cost across risk levels.
- Relax heterogeneous routing if fresh contexts on one model consistently
  match mixed models on correlated misses, severity, and cost.
- Defer refactoring if comparable projects doing scheduled cleanup sustain
  lower total change time without higher coupling, rework, or escaped defects.

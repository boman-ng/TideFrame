# TideFrame Philosophy

Software engineering has two scarce resources. Someone must decide what is worth
building, and someone must be able to discover that the result is wrong.
Requiring a human to inspect every generated line spends product judgment on
reconstructing implementation details. Asking the authoring agent to review
itself preserves the very assumptions most in need of challenge.

## Three Constants

### Humans author taste

A repository can reveal what a product does. It cannot decide whose time matters
most or which risk is worth taking. Humans own direction, trade-offs, and risk
appetite, even when every available precedent points elsewhere.

### Attention and independence degrade in a single context

Every discarded hypothesis competes with the facts that still matter. The
reasoning that made a design feel inevitable also shapes what its author
thinks to test. A larger context can hold more history without making its
author an impartial auditor of that history.

### Nothing verifies itself

A green mock can faithfully reproduce a misunderstanding shared with the code.
A completed review proves that a review happened. Trust comes from independent
attempts to falsify a claim where it matters.

## Core Theses

### Intent and independent judgment

The human owns the aim. The repository is the first witness for questions
about the current system. Checking facts first preserves human attention for
choices that evidence cannot settle and gives the Coordinator grounds to
challenge a remedy that rests on a false premise.

The Coordinator weighs dependencies and risks. Fresh reviewers inherit verified
facts and diffs while forming their own judgments.

### Asymmetric model complementarity

Model families differ in strengths, failure tendencies, and quota budgets.
Independent structural review catches bloat that high-throughput coding and
multimodal execution can miss. Fast read-only scouting preserves
scarce deep-reasoning capacity for deadlocks over premises.

### Simplification while the evidence is fresh

Technical debt should not sleep overnight. By morning, another caller may
already depend on the accidental structure. Build, Refactor, and Verify form
a lower-triangular design. Each judgment depends on earlier results and must
preserve them. Establish behavior, reduce the states and dependencies needed
to explain it, then test the frozen result independently.

### Public behavior and premise revision

Static alarms are hypotheses. A public command can expose a wiring error
invisible to every component test. Perception matters too. A saved draft that
looks lost can make someone repeat an hour of work even when storage is flawless.

Single-Loop fixes change the implementation under a fixed premise. When they
stall, Double-Loop inquiry seeks a Premise Counterexample. If two commands read
different stores, a faster refresh cannot make one show the other's writes.

### Operational hermeticity

Engineering rigor includes the host machine. An isolated worktree protects
source files while a private runtime directory keeps test data separate.
Bounded process trees keep probes from outliving the run. Reclaiming ports
and disposable artifacts protects live services and leaves the next run a
clean starting point.

### Learning from delivery

An Execution Trace lets us ask which decision changed an outcome. A lesson
that survives comparison belongs in the active contract or script. An
append-only ledger makes every future reader rediscover which lessons apply.

## Biases and Costs

- Independent review spends compute. Explicit routing can halt work when a
  provider is unavailable. Silent substitution would hide a change in trust.
- Immediate refactoring adds latency to limit debt accumulation.
- Executable checks cost more to maintain than advice but expose repeatable decisions.

## Falsification Conditions

- Reconsider independent review if blinded trials show self-review catches
  as many seeded and real defects at equal cost across risk levels.
- Relax heterogeneous routing if fresh contexts on one model consistently
  match mixed models on correlated misses, severity, and cost.
- Defer refactoring if scheduled cleanup sustains lower total change time
  without higher coupling, rework, or escaped defects.

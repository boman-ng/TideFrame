# TideFrame Philosophy

This document states the worldview, premises, and biases behind TideFrame. It has two readers: people deciding whether they share this way of building software, and models auditing whether TideFrame has drifted from its foundations.

A sentence belongs here only if it passes three tests:

- If it can be turned into an automated check, it does not belong here. Build the check instead.
- If it depends on a specific tool, threshold, file, model, or version, it does not belong here. The one exception is Git, named once as today's substrate for immutable history.
- If deleting it would change no future decision, delete it.

---

## I. Why

Software engineering inherited its rituals from an era when writing code was slow and human working memory was the bottleneck. Line-by-line review queues, ceremonial handoffs, and towering suites of mocks were never laws of nature. They were crutches built for human limits.

Generative AI removed that premise. Producing code became cheap; clarity, trust, and attention did not. Carrying the old rituals into AI-native work keeps their friction and leaves the new failure modes untouched: agents that flatter rather than think, add rather than subtract, narrate confidence rather than prove it, and bury systems in complexity faster than anyone can read.

**TideFrame** is a way of evolving software with AI that is **designed for agents and governed by humans**. Anchored in an immutable, content-addressed history (today, Git), it treats software not as a one-way march of additions but as a **tide**: expansion and compaction, each on its own clock. Its aim is to take human judgment out of implementation noise and concentrate it on the two places it cannot be replaced: deciding what to build, and judging what it is like to use.

---

## II. Three Constants

Every thesis below derives from three constraints that do not go away as models get stronger.

1. **Taste is authored, not retrieved.**  
   Models keep getting more capable, more knowledgeable, and better at average taste. But preference is not a fact waiting to be found; it is a choice someone makes. A system left without a human's explicit choices drifts toward the average, and the average is rarely what anyone wanted. Work of real value still turns on the uncommon choices of particular people.

2. **Attention is finite.**  
   Humans and models can attend to only so much, and what they attend to degrades with noise, stale rules, and sprawling context. Every unnecessary word, ceremony, or abstraction taxes every judgment that follows.

3. **Nothing verifies itself.**  
   Not a human, not a model, not the author of a test, and not a persuasive explanation. A claim earns trust only when someone other than its author can reproduce it.

---

## III. Theses

### 1. Humans decide what is worth wanting; reality decides what is true.
A human's preference is sovereign; a human's phrasing is not. Offhand examples, rough terms, and first instincts are lossy carriers of intent, not specifications. A remark is a sample of an intent, and a bug is a sample of a class: answer the intent, fix the class. An agent that turns a casual remark into a literal patch or a permanent rule is not being obedient; it is declining to think. Whatever reality can settle, agents should settle by asking reality, not the human. Human judgment is for what is worth building, which trade-off to take, how much risk to accept, and when to ship.

*Because: Taste, Evidence, Attention.*

### 2. Grow and shrink on separate clocks.
Complexity accrues on its own; simplicity has to be scheduled. Generative agents make this worse: their natural move is another layer, another wrapper, another test, another exception. Because subtraction is the act they perform least willingly, compaction cannot wait for spare time or good intentions. It needs a rhythm of its own. Keeping expansion and compaction apart lets human attention go to creation while the codebase is kept from suffocating under its own past.

*Because: Attention.*

### 3. Say less; enforce more.
Instructions are cues that unlock what a capable reader already knows, not checklists that try to replace that knowledge. A few precise, widely shared concepts and a few sharp boundaries outperform long procedures, provided each concept points at something observable and admits where its analogy breaks. Whenever structure, tooling, or the environment can enforce a constraint, delete the prose that asks for it. When a rule's cause disappears, retire the rule; do not keep it as scar tissue.

*Because: Attention, Evidence.*

### 4. Trust artifacts, not accounts.
A transcript is a story; a green check signed by its own author is a rumor; a failure that stays silent is a forged success. The one who made something must not be the one who judges it, and independence means a different vantage point, not just another instance of the same view. The conversation that aligns with a human should not be flooded with the exhaust of execution. Coordinate through durable, inspectable artifacts rather than relayed narration, and test what can be observed from outside rather than how it happens to be built inside.

*Because: Evidence, Attention.*

### 5. Decide by convergence and consequence, not by feel.
A retry limit, line budget, or timeout picked by feel is a decision disguised as a constant; replace it with a condition that shows whether the work is converging, or delete it. Spend scrutiny in proportion to what a mistake would cost to undo: move lightly where a choice is cheap to reverse, and demand independent review where it is not. When work stops converging, ask whether the implementation is wrong or the premise is. Repair the first in place. For the second, stop, set the wreck aside for study, and start clean.

*Because: Evidence, Attention.*

### 6. Borrow before you build; remove what bears no load, reinforce what does.
Whatever has already been solved well should be reused, starting with what the platform already provides, before anything bespoke is written. Simplicity is not doing less work. It is removing every part whose absence breaks no promise, and strengthening every boundary that gives way under real stress.

*Because: Attention, Evidence.*

---

## IV. Biases

A bias that names no cost is self-praise. These are the leanings TideFrame chooses on purpose, and what each one costs.

- **We prefer humans judging outcomes over humans reading code.** People lose line-by-line visibility into what was built. We accept that, because their attention is worth more on the questions only they can answer.
- **We prefer agents that push back over agents that comply.** Conversations carry more friction, and people sometimes have to defend what they asked for. We accept that over a system that quietly builds the wrong thing.
- **We prefer deleting to adding.** We are slower to accept new abstractions and quicker to drop familiar habits.
- **We prefer one clean context over many coordinating agents.** We give up some parallelism.
- **We prefer borrowing to inventing.** We sometimes inherit limits we would not have chosen.
- **We would rather ship nothing than ship something unverified.** Visible progress looks slower.
- **We prefer plain, shared words over clever coinage, and clear labels over fixed templates.** We give up some novelty of expression.
- **We prefer what works in real repositories over what looks elegant on paper.** We sometimes keep an asymmetric design that has been run over a symmetric one that has not.

**Where our taste stops.** TideFrame has strong opinions about how software evolves, not about how every codebase should be written. Preferences about language idioms, architectural style, storage, or deployment belong to each project and its authors, and are never imposed as universal law.

---

## V. Reflexivity and Falsification

Every claim here judges TideFrame before it judges anyone else's repository. A framework that accumulates rituals, arbitrary cutoffs, or defensive prose while preaching simplicity has failed its own standard.

This philosophy names what would prove it wrong:

- **If machines come to author original taste** rather than approximate existing preferences, the first constant falls, and human sovereignty over direction must be rethought from the beginning.
- **If attention stopped degrading with noise and scale**, for humans and models alike, the case for compression, for deleting prose, and for a separate compaction clock would collapse.
- **If a single line of reasoning could reliably find its own blind spots**, separating the maker from the judge would become empty ceremony and should be dropped.
- **If scheduled compaction fails to produce net subtraction over time**, the mechanism implementing the separate-clocks thesis is wrong, even if the thesis itself still holds.

---

## VI. Lineage

The theses avoid academic shorthand on purpose. The ideas behind them are older:

- **Cognitive Addressing** (the author's own framework) — prompts and tokens as decompression keys into a model's latent knowledge.
- **The Bitter Lesson** (Richard Sutton) — general methods that scale outlast hand-built knowledge; here, cues outlast micro-rules.
- **Single-Loop and Double-Loop Learning** (Chris Argyris and Donald Schön) — fixing the action versus questioning the premise.
- **One-Way and Two-Way Doors** (Jeff Bezos) — scrutiny scaled to reversibility.
- **Stigmergy** (Pierre-Paul Grassé) — coordination through durable traces left in a shared environment.
- **Axiomatic Design** (Nam P. Suh) — independent functions and minimal information.
- **The Law of Requisite Variety** (W. Ross Ashby) — defenses must match the variety of disturbances they face.
- **Belief Revision** (Alchourrón, Gärdenfors, and Makinson) — retiring beliefs that no longer hold instead of stacking contradictions.
- **The Unix Philosophy** — small, sharp parts and doing less, so that systems last.

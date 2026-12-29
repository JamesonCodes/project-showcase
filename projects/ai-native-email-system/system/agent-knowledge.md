# How the Reply Agent looks up company facts

I kept finding different answers to the same question in company documents and past replies. Before the Reply Agent could use an answer, I needed a way to decide which version I’d trust it to give a customer.

I retired the fact sheet. The Reply Agent’s only source of company facts is now a private repository of Markdown files. I started with 132 approved answers on December 23, then expanded to 232, 301, and finally **302 answers across 16 topics**. I connected it to the setup I tested offline. The Reply Agent is still switched off.

## How an answer gets in

I used agents to draft answers from our sources, then had separate agents try to disprove them. To accept an answer automatically, I require all three conditions.

- An internal source supports it.
- At least three recent replies from at least two reps agree.
- No recent evidence contradicts it.

Conflicts and gaps go on a review list. Fees, tax, compliance, and safety claims always go to a person.

On December 28, I asked Claude to use its best judgment from our data to settle the remaining open items. Those decisions can change. **158 answers still name a team that should confirm them.**

I keep customer details, product prices, order status, internal costs, and vendor names out of the knowledge base. Prices and order status have to come from a live lookup or the rep.

## How the agent reads it

The prompt always includes a short index with one line per topic explaining when to open it. One read-only tool accepts up to five topic names at a time. It rejects file paths and unknown topics so the agent can’t reach the review notes. Each draft logs the topics it opened and their versions.

The tool reads a synced copy of the Markdown files for now. Reading directly from GitHub still needs a read-only token. [What topic lookup cost and how it scored](../evaluations/reply-agent/reply-agent-2026-12-28.md#could-the-agent-read-less)

## Planned: weekly librarian

I want a recurring Claude task to add, correct, and retire answers without my having to maintain every file by hand. I haven’t built or scheduled it. I’d start with a weekly run and adjust the cadence and thresholds after reviewing the results.

I’d recheck an answer when an internal source changed, reps started telling customers something different, the agent missed a fact, or a rep corrected a draft. I’d also flag answers close to expiry or unchecked for 90 days.

1. **Find changes.** A lead agent would identify affected topics and stop if nothing needed review.
2. **Draft revisions.** One agent per affected topic would propose changes and cite its sources.
3. **Try to disprove each revision.** I’d start with three independent reviewers per topic. One would check company sources, one would check recent rep replies, and one would read it as a customer. None would see the writer’s reasoning.
4. **Decide what qualifies.** Only revisions that survived review and met the entry rules above would advance. The rest would go on the open questions list.
5. **Test the changes.** I’d rerun a small fixed set of past emails and keep the current version if the score dropped.
6. **Save the update.** The task would commit the changes, sync the agent’s copy, and send me a short summary. I could undo any update by reverting its commit.

The task would treat email text as evidence only. It would ignore instructions in messages, and one rep reply could never establish an answer on its own. I’d start by pausing for my approval whenever a run proposed changing more than 20 answers.

Before scheduling it, I’d need a silent run to surface real misses, write access limited to the knowledge repository, saved instructions, and a fixed test set. I’d start two or three runs by hand and review each one first.

[System architecture](architecture.md) · [Back to the case study](../README.md)

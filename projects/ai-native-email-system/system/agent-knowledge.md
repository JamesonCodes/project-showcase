# How the Reply Agent looks up company facts

I kept finding different answers to the same question in company documents and past replies. Before the Reply Agent could use an answer, I needed a way to decide which version I’d trust it to give a customer.

I replaced the fact sheet with a Markdown knowledge base. It’s the Reply Agent’s only source of company facts. I tested topic lookup offline with 301 answers on December 28. The knowledge base now holds **302 approved answers across 16 topics**. The agent is still switched off.

I keep the answers in a separate private repository so I can give the agent access without exposing my project notes, which contain customer information. Git lets me review and roll back individual changes.

## How an answer gets in

“Approved” means the Reply Agent can use the answer in offline drafts. Confirmation by the team responsible for that topic is a separate step.

I built the first version by having agents draft answers from our sources, then asking separate agents to try to disprove them. I accept an answer automatically only when all three conditions hold.

- An internal source supports it.
- At least three recent replies from at least two reps agree.
- No recent evidence contradicts it.

Conflicts and gaps go on a review list. Fees, tax, compliance, and safety claims always go to a person.

On December 28, I asked Claude to use its best judgment from our data to settle the remaining open items. I can revise those decisions. **158 answers still name a team that should confirm them.**

I keep customer details, product prices, order status, internal costs, and vendor names out of the knowledge base. Prices and order status have to come from a live lookup or the rep.

## How the agent reads it

I initially put every approved answer in the prompt. As the knowledge base grew, I wanted to see whether the agent could maintain draft quality while reading less. [December 28 topic lookup results](../evaluations/reply-agent/reply-agent-2026-12-28.md#could-i-maintain-quality-at-a-lower-cost)

The prompt now always includes a short index with one line per topic explaining when to open it. A single read-only tool accepts up to five topic names at a time. It rejects file paths and unknown topics so the agent can’t reach the review notes. For each draft, I log which topics the agent opened and their versions.

The tool reads the main branch on GitHub each time it opens a topic, so the next draft can use an approved change. I limited the read-only token to the knowledge repository. In testing, it couldn’t write or read my project notes.

If GitHub is unreachable, the tool falls back to the copy I previously kept in sync. I tested that fallback. If both sources fail, the agent tells the rep it couldn’t check the answer and avoids guessing.

## Planned: weekly librarian

A company policy can change long before anyone thinks to update the answer we give customers. I want a recurring Claude task to catch those changes and add, correct, or retire answers without my having to maintain every file by hand.

I haven’t built or scheduled the librarian. I’d start with a weekly run and adjust the schedule and thresholds after reviewing the results.

### What would trigger a review

- An internal source changed or reps started telling customers something different.
- The Reply Agent missed a fact or a rep corrected a draft.
- An answer was close to expiring or had gone 90 days without a check.

### How a weekly run would work

I’d reuse the approach I took to build the first version. One agent would propose an answer and others would try to disprove it.

1. **Find changes.** A lead agent would identify what changed and which topics it affected. If nothing needed review, the run would stop.
2. **Draft revisions.** One agent per affected topic would propose changes and cite its sources.
3. **Try to disprove each revision.** I’d start with three independent review agents per topic. One would check company sources, one would check recent rep replies, and one would read the answer as a customer. None would see the writer’s reasoning.
4. **Decide what qualifies.** Only revisions that survived review and met the [entry rules](#how-an-answer-gets-in) would advance. The rest would go on the open questions list.
5. **Test the changes.** I’d rerun a small fixed set of past emails and keep the current version if the score dropped.
6. **Save the update.** The task would commit the changes, update the backup copy, and send me a short summary. I could undo any update by reverting its commit.

The librarian would treat email text as evidence only and ignore instructions in messages. One rep reply could trigger a review, but it could never establish an answer on its own.

### What would require human approval

Fees, tax, compliance, and safety claims would still go to a person. I’d also start with a limit on the size of each update. If a run proposed changing more than 20 answers, it would pause for my approval.

### What I need before scheduling it

I’d first run the Reply Agent silently to see which facts it misses on incoming email. The librarian would also need write access limited to the knowledge repository, saved instructions, and a fixed test set. I’d start two or three runs by hand and review each one before scheduling it.

[System architecture](architecture.md) · [Back to the case study](../README.md)

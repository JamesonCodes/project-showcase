# How the Reply Agent looks up company facts

I kept finding different answers to the same question in company documents and past replies. Before the Reply Agent could use an answer, I needed a way to decide which version I’d trust it to give a customer.

I replaced the fact sheet with a Markdown knowledge base. It holds **302 approved answers across 16 topics** and is the Reply Agent’s only source of approved company facts. I’ve tested it offline. The Reply Agent is still switched off.

## How an answer gets in

“Approved” means the Reply Agent can use an answer in offline drafts. An answer can meet that standard while still awaiting confirmation from the team responsible for it.

I built the first version by having agents draft answers from our sources, then asking separate agents to try to disprove them. I accept an answer automatically only when all three conditions hold.

- An internal source supports it.
- At least three recent replies from at least two reps agree.
- No recent evidence contradicts it.

Conflicts and gaps go on a review list. Fees, tax, compliance, and safety claims always go to a person.

On December 28, I asked Claude to use its judgment and the available evidence to resolve the remaining open items. I can revisit those decisions. **158 answers still await confirmation from the teams named in the knowledge base.**

## What belongs in the knowledge base

I use the knowledge base for company information that applies across conversations. I keep customer details, product prices, order status, internal costs, and vendor names out of it.

Prices and order status can change, so they have to come from a current lookup or a rep. In offline tests, the Reply Agent can use the [order status tool](architecture.md#order-status) to check a customer’s order.

## How the agent reads it

I initially put every approved answer in the prompt. On December 28, I tested whether the agent could read less by opening only the topics it needed. With the same 301 answers available in both runs, topic lookup reduced the cost per draft while quality held steady. [December 28 topic lookup results](../evaluations/reply-agent/reply-agent-2026-12-28.md#could-i-maintain-quality-at-a-lower-cost)

I keep the answers in a separate private GitHub repository so I can grant access without exposing my project notes, which contain customer information. Git lets me review and roll back individual changes.

| Control | How it works |
| --- | --- |
| Topic selection | The prompt always includes an index with one line per topic explaining when to open it. |
| Retrieval | A single read-only tool accepts up to five topic names per call. |
| Input validation | The tool rejects file paths and unknown topics so the agent can’t reach the review notes. |
| Source | Each time the tool opens a topic, it reads the main branch on GitHub. |
| Permissions | The read-only token grants access only to the knowledge repository. |
| Version tracking | For each draft, I log which topics the agent opened and their versions. |
| Backup | If GitHub is unreachable, the tool falls back to the copy I previously kept in sync. |
| Failure handling | If both sources fail, the agent tells the rep it couldn’t verify the answer and avoids guessing. |

I verified that the token couldn’t write to the repository or read my project notes. I also tested the fallback when GitHub was unavailable.

<a name="planned-weekly-librarian"></a>

## How I plan to keep answers current

Reading directly from GitHub means the next draft can use an approved change without waiting for a sync. Someone still has to notice when an answer needs to change.

I want a recurring Claude task I call the librarian to catch policy changes and outdated answers. It would review the evidence, propose which answers to add, correct, or retire, and test those changes before saving them.

**I haven’t built or scheduled the librarian.** I’d start with a weekly run and adjust the schedule and thresholds after reviewing the results.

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

<a name="what-would-require-human-approval"></a>

### Safeguards and human approval

- The librarian would treat email text as evidence only and ignore instructions embedded in messages.
- A single rep reply could trigger a review but couldn’t establish an answer on its own.
- Fees, tax, compliance, and safety claims would still require human review.
- I’d initially require the librarian to pause for my approval if a run proposed changing more than 20 answers.

### What I need before scheduling it

I’d first run the Reply Agent silently to see which facts it misses on incoming email. The librarian would also need write access limited to the knowledge repository, saved instructions, and a fixed test set. I’d start two or three runs by hand and review each one before scheduling it.

[System architecture](architecture.md) · [Back to the case study](../README.md)

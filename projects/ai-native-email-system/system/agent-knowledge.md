# How the Reply Agent looks up company facts

I kept finding different answers to the same question in company documents and past replies. Before the Reply Agent could use an answer, I needed a way to decide which version I’d trust it to give a customer.

I replaced the fact sheet with a Markdown knowledge base. As of December 30, it holds **300 answers across 16 topics**.

| Answer status | Count |
| --- | ---: |
| Fully approved | 180 |
| Awaiting team confirmation | 114 |
| Awaiting a link check | 6 |

I still use answers awaiting confirmation or a link check in offline tests. Another 62 questions have no answer yet. The Reply Agent is still switched off.

## What belongs in the knowledge base

I use the knowledge base for company information that applies across conversations. Each answer names the product it covers so the agent won’t apply guidance about socks to another product. I keep customer details, product prices, order status, internal costs, and vendor names out of it.

Prices and order status can change, so they have to come from a current lookup or a rep. In offline tests, the Reply Agent can use the [order status tool](architecture.md#order-status) to check a customer’s order.

## How an answer gets in

I initially had agents draft answers from company sources and separate agents try to disprove them. On December 28, I asked Claude to use its judgment to settle open questions. I can revisit those decisions.

I kept finding outdated internal documents, so I tightened the evidence requirements for **new and revised answers**. I haven’t rechecked existing answers under these rules.

| Evidence | Decision |
| --- | --- |
| The team responsible for the topic stated it in a public Slack channel within the last 12 months and nothing newer disagrees. | Approve. |
| At least 20 recent orders show it. | Approve. |
| A person edited the internal document within the last 12 months, at least three threads from two or more reps agree, and nothing contradicts it. | Approve. |
| Only one kind of weaker evidence is available, or sources disagree. | Wait for the responsible team to confirm. |
| No evidence turns up. | Keep the question open. The agent doesn’t guess. |

A person always decides on tax, customs, compliance, and safety. Fees no longer require separate human review when the responsible team’s written statement meets the rule above.

## How the agent reads it

On December 28, I compared two ways of giving the agent access to the 301 answers available at the time. In the first run, I put every answer in the prompt. In the second, the agent opened only the topics it needed. Draft quality held steady while the cost per draft fell. [December 28 topic lookup results](../evaluations/reply-agent/reply-agent-2026-12-28.md#could-i-maintain-quality-at-a-lower-cost)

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

1. **Find changes.** A lead agent would identify what changed and which topics it affected. If nothing needed review, the run would stop.
2. **Draft revisions.** One agent per affected topic would propose changes and cite its sources.
3. **Try to disprove each revision.** I’d start with three independent review agents per topic. One would check company sources, one would check recent rep replies, and one would read the answer as a customer. None would see the writer’s reasoning.
4. **Decide what qualifies.** Only revisions that survived review and met the [entry rules](#how-an-answer-gets-in) would advance. The rest would go on the open questions list.
5. **Test the changes.** I’d rerun a small fixed set of past emails and keep the current version if the score dropped.
6. **Save the update.** The task would commit the changes, update the backup copy, and send me a short summary. I could undo any update by reverting its commit.

### When our sources don’t have an answer

If neither the agent nor our sources could answer a question, the librarian would ask it in the Slack channel where that topic usually comes up. It would leave out all customer details.

The librarian would save the thread as the source. The responsible team’s reply would become an approved answer only if it met the evidence rules and received any required human approval. I’d try this process by hand after the first week of silent testing.

<a name="what-would-require-human-approval"></a>

### Safeguards and human approval

- The librarian would treat email text as evidence only and ignore instructions embedded in messages.
- A single rep reply could trigger a review but couldn’t establish an answer on its own.
- Tax, customs, compliance, and safety claims would still require human review. The same evidence rules for fees would apply.
- I’d initially require the librarian to pause for my approval if a run proposed changing more than 20 answers.

### What I need before scheduling it

I’d first run the Reply Agent silently to see which facts it misses on incoming email. The librarian would also need write access limited to the knowledge repository, saved instructions, and a fixed test set. I’d start two or three runs by hand and review each one before scheduling it.

[System architecture](architecture.md) · [Back to the case study](../README.md)

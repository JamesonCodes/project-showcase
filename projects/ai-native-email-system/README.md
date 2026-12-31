# AI-Native Sales Email System

I’m building a system to help Sock Club’s sales team manage incoming email and get the work behind each message done.

![A customer asks for updated artwork and a quote for 200 pairs. The Reply Agent looks up project details in Portal+ via MCP, submits a design brief, and calls Quote Agent. A rep sends the draft unchanged, including a price break at 250 pairs. The customer orders 250. The ledger compares similar quotes with and without a price break to guide the next recommendation.](diagrams/sales-email-quote-loop-v4.gif)

*Synthetic example of the system I’m building toward. Routing is live for selected accounts and rep-triggered quotes are live for all of sales. I’ve tested the Reply Agent offline and left it switched off. The learning loop is still a proposal.*

## Why I’m building it

A customer emails us for updated artwork and pricing. The rep has to get the design revised and prepare a quote. They’re working from one conversation in Front, but those two jobs can take different tools or different people. I think of emails as containers for jobs.

That matters at Sock Club, where we handle a high volume of transactions. My Sales Capacity Planner estimated that email accounted for the largest share of the team’s workload. I want to see whether helping with those repeatable jobs can make accounts easier to serve and give reps more time to grow them. I haven’t measured those effects yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status as of December 30, 2026 | In active development. The Reply Agent cleared my offline threshold on everyday emails and order status questions. I’ve built and tested job tagging and draft scoring. The agent is still off, and the silent run hasn’t started. |

## My contribution

I came up with the idea for this project and have led its design, implementation, and testing so far. I designed the architecture, chose the tools, and built the pipeline that gathers email context and routes messages. I also reviewed the job catalog, set the evaluation criteria, and used the results to make rollout decisions.

I used Claude to help with implementation, review routing decisions, and build, label, and check evaluations. I spot-checked the judge’s calls before deciding what to change.

## From email topics to jobs-to-be-done

I started by grouping incoming emails by topic. That helped me sort the inbox. It still left me with a question. What did the rep actually have to do?

I paired customer emails with rep replies and checked warehouse records for work that happened outside the thread. That gave me a catalog of 195 jobs and a way to decide which ones need a person and which tools to build first. [How I built the job catalog](system/job-catalog.md)

I initially planned a multi-agent architecture where the router would choose among specialized agents. Anthropic’s article on when to fold subagents into a single agent loop helped me rethink that design. When one email asks for updated artwork and pricing, both jobs share the same customer and conversation context. I designed the Reply Agent as the main agent loop. It keeps the conversation context together, identifies the jobs in the email, and calls the tools it needs to prepare one draft for a rep to review. [Anthropic’s guide to folding subagents into the main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)

Moving to a single agent loop simplified routing. I dropped primary and secondary intent labels, leaving the router with two questions. Does the email need action? Does it need a person?

## How it works

1. **Route incoming email.** The pipeline adds thread and customer context when a message arrives in Front. For inbound email from selected accounts, the router uses a decision model from OpenAI’s Decisions API to check whether the email needs action, reports a problem, is urgent, or needs a person. Today it applies an advisory “Can wait” tag in Front and logs its recommendation about who should handle the email. [System architecture](system/architecture.md) · [Production routing results](evaluations/router/router-production-2026-12-26.md)
2. **Prepare a quote when a rep asks.** If a customer asks for updated artwork and pricing, the rep decides how to handle the artwork and can @mention Quote Agent in Front to prepare a priced quote. The rep reviews it in Portal+ and sends it. [Quote Agent case study](../quote-agent/README.md) · [Expanded rollout check](../quote-agent/README.md#what-reps-changed-after-rollout)
3. **Draft a reply when the jobs qualify.** The router would trigger the Reply Agent to prepare one draft. The draft would appear in Front for the rep to review and send only if every job in the email qualifies for live drafting. [Job catalog and rollout](system/job-catalog.md#how-a-job-qualifies-for-live-drafting)

### What a routing replay changed

**Sanitized historical replay.** A customer said the design tool kept changing their logo color. They didn’t explicitly ask for help, so an early router replay marked the message as needing no action despite detecting a problem. In the original conversation, the rep offered to submit the revisions and asked which color to use. I changed the rule to send reported problems like this to a person for review. Three later versions routed that same email to a person. I still need to test whether the rule catches similar issues in fresh mail. [Full routing replay](evaluations/router/router-historical-replay.md)

## Progress and evidence

### Why I kept working on the harder replies

I tested the Reply Agent on past emails and used a separate AI model to judge the drafts. To pass, a draft had to do the job, need at most light edits, and make no unsupported claims.

I thought showing the agent how a rep answered a similar email would help. It made no measurable difference, so I switched off past-reply search. A company fact sheet helped on the emails I tuned it on, but only about half the drafts passed on unseen emails.

On December 23, I tried a larger set of approved answers. I still couldn’t measure an improvement. Then I split the results by what the customer needed. Simple replies like follow-ups and sample offers passed **87%** of the time. When the customer needed a company fact, only about a third passed. [December 23 evaluation](evaluations/reply-agent/reply-agent-2026-12-23.md)

I considered starting a silent run with just the easy replies. But one email can contain both kinds of work, and a rep needs one draft that covers the whole thing. I decided to keep working on the answers first.

On December 28, I tested the expanded knowledge base against the original fact sheet on the same emails. For replies that needed a company fact, the pass rate went from **27% to 47%**. Fewer drafts made unsupported claims, too.

In a separate test with more answers and a new prompt, **67% of drafts passed**, meeting my threshold for a silent run. I then let the agent open only the topics it needed. Quality held steady while the cost per draft dropped by **about 60%**. [December 28 evaluation](evaluations/reply-agent/reply-agent-2026-12-28.md)

### What the order status tests caught

An approved answer can explain how shipping works. It can’t tell a customer where their order is. For that, I built a read-only tool that lets the Reply Agent look up orders, shipments, and tracking.

On December 29, my first test on order emails fell short. Reviewing the misses exposed problems with how I replayed old orders, what the judge could see, and how the agent identified the customer.

The agent assumed the contact on a Front conversation was the person who wrote in. When I checked 150 recent emails, the two differed **11% of the time**. Most mismatches involved colleagues at the same company. I changed the lookup to verify the sender before returning order details.

After reviewing the misses in the final offline test, I found that the judge couldn’t see the customer’s email address or tell that the lookup had already verified the sender. With that context, **80% of the same drafts passed**.

Because I changed the judge’s context after seeing the results, I also checked a more conservative calculation. Adding only the clear corrections Claude identified to the original passes gave me **73%**, still above my threshold for a silent run. [December 29 evaluation](evaluations/reply-agent/reply-agent-2026-12-29.md)

<a name="can-i-trust-the-judge"></a>

### Can I trust how I measure the work?

Rescoring the order emails left me with another question. If I’m going to use these evaluations to decide which jobs the agent can handle, how much can I trust the judge?

On December 30, I compared the revised judge’s calls with Claude’s independent assessment. The two models agreed on **46 of 50 drafts**. That sounded encouraging until I realized a judge that passed everything would have agreed on 44.

The judge also raised false alarms about made-up facts and missed a real case. I decided to review every flag before acting on it. [December 30 evaluation](evaluations/reply-agent/reply-agent-2026-12-30.md)

I also needed to know which jobs the agent handled well enough to draft for a rep. I built a separate step that tags each job after drafting, so I can measure performance by job without changing how the agent writes the reply.

## What I learned

### Designing the workflow

- **Keep the router focused on the handoff.** The router needs to know when to involve a person. I designed the Reply Agent to work out the individual jobs from the full thread.
- **Use decision models like smart if statements.** I moved routing and classification to OpenAI’s Decisions API with System 1 models. The models interpret messy emails and give me consistent decisions I can use to drive the workflow.
- **Use replies to understand the work.** I use what reps did, including work outside the thread, to decide what tools to build.

### Testing what works

- **Start evaluating early.** I start with a small review and record what the sample can tell me before expanding it.
- **Judge whether the draft did the job.** A rep’s reply helps explain what the customer needed and how the conversation ended. A different draft can still solve the customer’s problem.
- **Test a tool before keeping it in drafting.** Past replies can help with tone, but I keep company facts separate because prices and policies can change.
- **Break down the score before adding more facts.** The overall score hid how often the agent struggled with company facts.
- **Test with the information available at the time.** I can now replay order history as of the day a rep replied. Approvals still lack timestamps, and quote lookups still return today’s data. I also added a cutoff to keep future replies out of historical searches.
- **Verify the sender in code.** I don’t let the model decide whose orders it can access. Code reads the newest email’s From address and checks whether the sender can see the order.
- **Check what AI removes.** I found that the cleanup step sometimes stripped out an entire customer message. An address, ZIP code, or phone number might be everything a rep needs to move the conversation forward.

### Keeping information current

- **Look up quote facts on every run.** In one test, Quote Agent built a quote from chat memory without fresh lookups. Each run now looks up the customer and bundles, Portal+ calculates prices, and code blocks quotes that the current lookups don’t support.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Next steps

I’m aiming to start a silent run the week of January 4, 2027. I still have [one setup step left](evaluations/reply-agent/reply-agent-2026-12-30.md#before-the-silent-run) before I decide whether to switch it on. Neither reps nor customers will see the drafts.

I’ll start the scoring workflow by hand to evaluate each draft against what the customer asked for, using the rep’s reply as context.

Before live drafting, I’ll fix the cleanup issue by falling back to the original email when cleanup returns nothing. I’ll enable drafting [one job at a time](system/job-catalog.md#how-a-job-qualifies-for-live-drafting) as each qualifies. None has qualified yet. I’ll work on quoting inside the Reply Agent after that.

I’d also like a weekly “librarian” to identify missing or outdated company facts, check the sources, and propose corrections to the Markdown knowledge base. I haven’t built or scheduled it. [How I manage the answers](system/agent-knowledge.md)

Longer term, I want the system to learn from the outcome of each play. A play is a way of handling a job. Rep edits would help me improve draft quality. Customer outcomes would help me decide which plays to recommend.

I’d use the sales work ledger to see which play a rep or agent used and whether the conversation or deal reached a next event, such as a quote sent, a proof approved, or an order placed. Each outcome would inform the next recommendation in a similar situation. This is a vision with no scheduled rollout. [Sales work ledger vision](system/sales-work-ledger-vision.md)

## Supporting materials

- [System documentation](system/README.md)
- [Evaluations](evaluations/README.md)
- [Diagrams](diagrams/README.md)

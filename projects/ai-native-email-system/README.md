# AI-Native Sales Email System

I’m building a system to help Sock Club’s sales team manage incoming email and get the work behind each message done.

![A customer asks for updated artwork and a quote for 200 pairs. The Reply Agent looks up project details in Portal+ via MCP, submits a design brief, and calls Quote Agent. A rep sends the draft unchanged, including a price break at 250 pairs. The customer orders 250. The ledger compares similar quotes with and without a price break to guide the next recommendation.](diagrams/sales-email-quote-loop-v4.gif)

*Synthetic example of the system I’m building toward. Routing and rep-triggered quotes are live. I’ve tested the Reply Agent offline and left it switched off. The learning loop is still a proposal.*

## Why I’m building it

A customer emails us for updated artwork and pricing. The rep has to get the design revised and prepare a quote. They’re working from one conversation in Front, but those two jobs can take different tools or different people. I think of emails as containers for jobs.

That matters at Sock Club, where we handle a high volume of transactions. My Sales Capacity Planner estimated that email accounted for the largest share of the team’s workload. I want to see whether helping with those repeatable jobs can make accounts easier to serve and give reps more time to grow them. I haven’t measured those effects yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status as of December 26, 2026 | In active development. The router is live and applies an advisory “Can wait” tag. It logs person-or-agent decisions. Rep-triggered quoting is live. The Reply Agent was tested offline and is switched off. |

## My contribution

I came up with the idea for this project and have led its design, implementation, and testing so far. I designed the architecture, chose the tools, and built the pipeline that gathers email context and routes messages. I also reviewed the job catalog, set the evaluation criteria, and used the results to make rollout decisions.

I used Claude to help with implementation, review routing decisions, and run draft evaluations. I spot-checked the judge’s calls before deciding what to change. [Job discovery and rollout criteria](system/job-catalog.md)

## From email topics to jobs-to-be-done

I started by grouping incoming emails by topic. That helped me sort the inbox. It still left me with a question. What did the rep actually have to do?

I paired customer emails with rep replies and checked warehouse records for work that happened outside the thread. That gave me a catalog of 195 jobs and a way to decide which ones need a person and which tools to build first. [How I built the job catalog](system/job-catalog.md)

I initially planned a multi-agent architecture where the router would choose among specialized agents. Anthropic’s article on when to fold subagents into a single agent loop helped me rethink that design. When one email asks for updated artwork and pricing, both jobs share the same customer and conversation context. I designed the Reply Agent as the main agent loop. It keeps the conversation context together, identifies the jobs in the email, and calls the tools it needs to prepare one draft for a rep to review. [Anthropic’s guide to folding subagents into the main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)

Moving to a single agent loop simplified the overall system design. I removed the handoffs between specialized agents from the design and dropped primary and secondary intent labels from routing. The router decides whether the email needs action and whether it needs a person. The Reply Agent would identify the individual jobs from the thread.

## How it works

1. **Route incoming email.** The pipeline adds thread and customer context when a message arrives in Front. The router uses a decision model from OpenAI’s Decisions API to check whether the email needs action, reports a problem, is urgent, or needs a person. Today it applies an advisory “Can wait” tag in Front and logs its recommendation about who should handle the email. [System architecture](system/architecture.md)
2. **Prepare a quote when a rep asks.** If a customer asks for updated artwork and pricing, the rep decides how to handle the artwork and can @mention Quote Agent in Front to prepare a priced quote. The rep reviews it in Portal+ and sends it. [Quote Agent case study](../quote-agent/README.md)
3. **Draft a reply when the jobs qualify.** I’ve tested the Reply Agent offline, and it’s currently switched off. Once enabled, the router would trigger it to identify the jobs in the thread, use permitted tools, and prepare one draft. A draft would appear in Front for the rep to review and send only if every job in the email qualifies for live drafting. [Job catalog and rollout](system/job-catalog.md)

### What a routing replay changed

**Sanitized historical replay.** A customer said the design tool kept changing their logo color. They didn’t explicitly ask for help, so an early router replay marked the message as needing no action despite detecting a problem. In the original conversation, the rep offered to submit the revisions and asked which color to use. I changed the rule to send reported problems like this to a person for review. Three later versions routed that same email to a person. I still need to test whether the rule catches similar issues in fresh mail. [Full routing replay](evaluations/router/router-historical-replay.md)

## Progress and evidence

### The draft tests changed where I’d start

I thought past rep replies would make the Reply Agent’s drafts better. Before trying it in shadow, I tested that idea on historical emails. The rep’s reply helped me understand what needed doing. A draft passed if it did the job, needed light edits or none, and made no unsupported claims.

About a third of the first drafts passed. Searching past replies made no measurable difference, so I switched it off for drafting.

I tried a company fact sheet next. The pass rate nearly doubled on the emails I tuned on, but only about half of unseen emails passed. Company facts were scattered across documents and past replies, and the sources sometimes disagreed. I tested a larger set of approved answers and still saw no measurable lift. Some jobs needed something an answer sheet couldn’t give the agent, like the file a customer asked for or access to the rep’s calendar.

The overall score hid the part that worked. In the 142-email December 23 test, simple replies such as follow-ups and sample offers passed **87%** of the time. Replies that needed a company fact passed about **a third** of the time. That made simple replies the leading candidate for shadow testing. I’d generate and score drafts alongside reps’ normal work without sending them to customers. [Reply Agent evaluation](evaluations/reply-agent/reply-agent-2026-12-23.md)

## What I learned

### Designing the workflow

- **Keep the router focused on the handoff.** The router needs to know when to involve a person. I designed the Reply Agent to work out the individual jobs from the full thread.
- **Use decision models like smart if statements.** I moved routing and classification to OpenAI’s Decisions API with System 1 models. The models interpret messy emails and give me consistent decisions I can use to drive the workflow.
- **Use replies to understand the work.** I use what reps did, including work outside the thread, to decide what tools to build.

### Testing what works

- **Start evaluating early.** I start with a small review and record what the sample can tell me before expanding it.
- **Judge whether the draft did the job.** A rep’s reply helps explain what the customer needed and how the conversation ended. A different draft can still solve the customer’s problem.
- **Test a tool before keeping it in drafting.** Past replies can help with tone, but I keep company facts separate because prices and policies can change.
- **Break down the score before adding more facts.** Scoring different kinds of replies separately helped me see which work was ready to test in shadow.
- **Check what data was available at the time.** I disabled order and quote lookups in historical tests because they return today’s data. I also added a cutoff after past-reply search returned examples sent after the email being tested.

### Keeping information current

- **Look up quote facts on every run.** In one test, Quote Agent built a quote from chat memory without fresh lookups. Each run now looks up the customer and bundles, Portal+ calculates prices, and code blocks quotes that the current lookups don’t support.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Next steps

Starting shadow testing with simple replies is my leading option. I plan to use those results to decide which jobs qualify for live drafting.

For replies that need company facts, I’m building and testing a knowledge base of approved facts in Markdown files. When the Reply Agent misses a fact, I want the system to propose an addition or correction for review. The follow-up test is still in progress, and the knowledge base is separate from the Reply Agent. [Approved-answers evaluation](evaluations/reply-agent/reply-agent-2026-12-23.md#approved-answers)

Order status is the next tool priority. I’ve requested read access to test tracking, ship estimates, and production status. Those lookups return today’s data, so I can only test them in shadow. [Rollout criteria and coverage estimates](system/job-catalog.md)

Longer term, I want the system to learn from the outcome of each play. A play is a way of handling a job. Edits from reps help me improve drafts. To recommend the next best action, I’d use the sales work ledger to see which play a rep or agent used and whether the conversation or deal reached a next event, such as a quote sent, a proof approved, or an order placed. Each new outcome would inform recommendations in similar situations. This is a vision with no scheduled rollout. [Sales work ledger vision](system/sales-work-ledger-vision.md)

## Supporting materials

- [System documentation](system/README.md)
- [Evaluations](evaluations/README.md)
- [Diagrams](diagrams/README.md)

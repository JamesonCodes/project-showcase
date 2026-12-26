# AI-Native Sales Email System

I’m building a system that routes Sock Club’s sales email in Front and helps reps with the work inside each message.

## Why I built it

Sock Club is a high-volume, transactional business. My Sales Capacity Planner estimated that email accounted for the largest share of the team’s workload. I wanted to see whether helping with repeatable inbox work could reduce the effort it takes to serve accounts and give reps more time to grow them. I haven’t measured those effects yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

I think of emails as containers for jobs. When a customer asks for updated artwork and pricing, the rep has two jobs to get done. They need to revise the design and prepare a quote. The conversation happens in Front, and getting the work done can mean gathering context, using another system, or handing a job to someone else. That’s why I organized the system around the jobs inside each message.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status as of December 26, 2026 | The router is live and applies an advisory “Can wait” tag. It logs person-or-agent decisions. Rep-triggered quoting is live. The Reply Agent was tested offline and is switched off. |

## My contribution

I led the architecture, technology selection, and implementation. I built the shared context and routing pipeline and reviewed the job catalog. I used Claude to help implement the system, review routing decisions, and run draft evaluations. I set the evaluation criteria, checked a sample of the judge’s calls, and made rollout decisions. [Job discovery and rollout criteria](system/job-catalog.md)

## From email topics to sales jobs

I started by grouping incoming emails. The groups helped me see what customers talked about, but the replies showed what reps actually had to do. I paired inbound messages with rep replies and checked warehouse records for actions that might never appear in the thread. That work became a catalog of 195 jobs. I used it to flag work that needs a person and decide which tools to build first. [How I built the job catalog](system/job-catalog.md)

I originally designed the router to choose among specialized agents. Once I moved to one Reply Agent, the router could focus on two questions. Does this email need action? Does it need a person? The Reply Agent is designed to identify the individual jobs and prepare a draft for a rep to review.

## How it works

Front captures the message, and the pipeline adds thread and customer context. The router checks whether someone needs to act, whether the customer reported a problem, and whether the work needs a person. Today, its only action in Front is applying an advisory “Can wait” tag. Person-or-agent decisions go into a log. Reps can already start a quote with an @mention in Front, then review the priced quote in Portal+ and send it themselves. [System architecture](system/architecture.md) · [Quote Agent case study](../quote-agent/README.md)

Routing is where AI already makes a decision the workflow uses. How much work the system can take on depends on the job. Quoting started with a rep asking the agent to prepare a quote and reviewing the result. For system-triggered drafts, I plan to use shadow results to decide which jobs qualify. A draft would appear in Front only when every job in the email qualifies, and the rep would still review and send it. [Job catalog and rollout](system/job-catalog.md)

**Sanitized historical replay.** A customer said the design tool kept changing their logo color. They didn’t explicitly ask for help, so an early router replay marked the message as needing no action despite detecting a problem. In the original conversation, the rep offered to submit the revisions and asked which color to use. I changed the rule to send reported problems like this to a person for review. Three later versions routed that same email to a person. I still need to test whether the rule catches similar issues in fresh mail. [Full routing replay](evaluations/router-historical-replay.md)

## Progress and evidence

### The draft tests changed where I’d start

I expected to start in shadow, generating and scoring drafts alongside reps’ normal work without sending those drafts to customers. I planned to use past rep replies to guide drafting, so I tested that approach on historical emails first. I used the rep’s reply to understand the job and asked the judge whether the draft did it with light edits or none and no unsupported claims. About a third of the first drafts passed. Past-reply search made no measurable difference, so I switched it off for drafting.

A company fact sheet nearly doubled the pass rate on the emails I tuned on, but only about half of unseen emails passed. I then tested a larger set of approved answers because company facts were scattered across documents and old replies, and those sources sometimes disagreed. Even that set produced no measurable lift. Some emails needed something an answer sheet couldn’t supply, like the actual file a customer asked for or access to a rep’s calendar.

The split that changed my plan came from the 142-email December 23 test. Simple replies such as follow-ups and sample offers passed **87%** of the time. Replies that needed a company fact passed about **a third** of the time. That made simple replies the leading candidate for shadow testing. [Reply Agent evaluation](evaluations/reply-agent-2026-12-23.md)

### What changed in routing

In the December 4 holdout, the number of emails routed to a rep unnecessarily fell from **24 to 3** between v1.9.1 and v2. The holdout used targeted samples and judge labels, so I treat the comparison as directional. [December 4 routing evaluation](evaluations/router-v2-jobs-2026-12-04.md)

From December 4 to 26, the router logged the person route for **19.8%** of emails that needed action, above the **15%** in the December 4 test and my catalog estimate of about **12%**.

Rush checks fired on 44.5% of emails on the person route. I started by sending all rush requests to a person, so that’s the first rule I’ll revisit. The production figures measure routing share. Live decisions still need accuracy labels. [Production routing results](evaluations/router-production-2026-12-26.md)

## What I learned

- **Keep the router focused on the handoff.** Once I moved to one Reply Agent, the router no longer needed a primary intent label to decide whether an email needed action or a person. The Reply Agent can work out the individual jobs from the thread.
- **Use decision models like smart if statements.** I moved routing and classification to OpenAI’s Decisions API with System 1 models. The models interpret messy emails and give me consistent decisions I can use to drive the workflow.
- **Use replies to understand the work.** Grouping inbound emails showed what customers talked about. Rep replies and warehouse records showed what it took to help them, which gave me a better basis for deciding what to build.
- **Start evaluating early.** I start with a small review and record what the sample can tell me before expanding it.
- **Judge whether the draft did the job.** A rep’s reply helps explain what the customer needed and how the conversation ended. A different draft can still solve the customer’s problem.
- **Test a tool before keeping it in drafting.** I expected past replies to help, but the test showed no measurable improvement. Most failures needed a company fact, and old replies can contain prices or policies that have changed.
- **Break down the score before adding more facts.** The overall pass rate stayed near half as I added reference material. Separating replies by whether they needed a company fact showed that simple replies were the strongest candidate for shadow testing.
- **Check what data was available at the time.** I disabled order and quote lookups in historical tests because they return today’s data. I also added a cutoff after past-reply search returned examples sent after the email being tested.
- **Look up quote facts on every run.** In one test, Quote Agent built a quote from chat memory without fresh lookups. Each run now looks up the customer and bundles, Portal+ calculates prices, and code blocks quotes that the current lookups don’t support.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Next steps

Starting shadow testing with simple replies is my leading option. First, the Reply Agent needs access to earlier automated sequence emails and a reliable way to tell whether a customer is a distributor or buys direct. Order status is the next tool priority. I’ve requested read access to test tracking, ship estimates, and production status. Those lookups return today’s data, so I can only test them in shadow. [Rollout criteria and coverage estimates](system/job-catalog.md)

## Supporting materials

- [System documentation](system/README.md)
- [Evaluations](evaluations/README.md)
- [Diagrams](diagrams/README.md)

# AI-Native Sales Email System

I’m building a system that routes Sock Club’s sales email in Front and helps reps with the work inside each message.

## Why I built it

My Sales Capacity Planner showed that email jobs accounted for the largest share of estimated team capacity demand. I wanted to see whether the system could take on some of that work so the team could spend more time growing accounts. I haven’t measured time savings or the effect on account growth yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

Sales and Sales Support work from conversations in Front, but completing a request often means gathering context or taking action in another system. A customer can ask for updated artwork and pricing in the same email. That’s two jobs, a design revision and a quote, and they may need different tools or different people.

I used what customers asked for and what reps did in response to build a catalog of 195 jobs. That gave me a way to decide which jobs need a person, which ones the system could help with, and which tools to build first. The router handles the initial decision about whether an email needs action or a person. The Reply Agent is designed to work out the individual jobs and prepare a draft for a rep to review.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status as of December 26, 2026 | The router is live and applies an advisory “Can wait” tag. It logs person-or-agent decisions. Rep-triggered quoting is live. The Reply Agent was tested offline and is switched off. |

## My contribution

I led the architecture, technology selection, and implementation. I built the routing pipeline and used inbound emails, rep replies, and warehouse records to identify jobs. I used Claude to help implement the system, review routing decisions, and run draft evaluations. I set the evaluation criteria, checked a sample of the judge’s calls, and made rollout decisions. [Job discovery and rollout criteria](system/job-catalog.md)

## Progress and evidence

| What I measured | What I found |
| --- | --- |
| December 4 routing holdout | Unnecessary person routes fell from 24 with v1.9.1 to 3 with v2. The targeted sample and judge labels make this comparison directional. [Holdout results](evaluations/router-v2-jobs-2026-12-04.md) |
| December 4 to 26 production routing | The router logged the person route for 19.8% of emails that needed action, above the 15% fresh-pool share and my estimate of about 12%. Live decisions have yet to be labeled for accuracy. [Production routing log summary](evaluations/router-production-2026-12-26.md) |
| December 23 offline drafting | Simple replies passed 87% of the time in the 142-email approved-answers test. Replies needing a company fact passed about a third of the time. Past-reply search and the larger set of approved answers showed no measurable lift. [Reply Agent evaluation](evaluations/reply-agent-2026-12-23.md) |

## How it works

**Synthetic example.** A customer emails a rep in Front to ask for a rush order and a quote.

1. A Front webhook captures the message. The pipeline adds thread and customer context from Front and HubSpot and stores it in Supabase.
2. The router checks whether the email needs action, reports a problem, is urgent, or needs a person. The rush rule sends this example to the person route. Today that route is a log entry, so the rep works the conversation in Front.
3. The rep can @mention the Quote Agent to create a priced quote in Portal+, then review it and send the PDF. For jobs that qualify for future live drafting, the Reply Agent would prepare a response for a rep to review and send. [Quote Agent case study](../quote-agent/README.md)

[Read the system architecture](system/architecture.md) · [See a sanitized routing replay](evaluations/router-historical-replay.md)

## Next steps

Starting shadow testing with simple replies is my leading option. First, the Reply Agent needs access to earlier automated sequence emails and a reliable way to tell whether a customer is a distributor or buys direct. Order status is the next tool priority. I’ve requested read access so I can test current lookups in shadow. [Rollout criteria and coverage estimates](system/job-catalog.md)

## Supporting materials

- [System documentation](system/README.md)
- [Evaluations](evaluations/README.md)
- [Diagrams](diagrams/README.md)

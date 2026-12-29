# System architecture

When an email arrives in Front, the pipeline gathers customer and thread context. The router uses a decision model to recommend who should handle the work. I designed the Reply Agent to use that context and its tools to prepare one reply for a rep to review.

**Routing and rep-triggered quoting are live.** I’ve tested the Reply Agent offline and left it switched off. A router recommendation doesn’t start a draft.

The stack includes Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake.

## Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account in Front and HubSpot, cleans and summarizes the message, then saves it in Supabase with thread identifiers and message metadata.

A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

<a name="classify-inbound-email"></a>

## Route incoming email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, a single [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call checks whether the message needs action, whether it reports a problem, and how urgent it is. It also asks one yes/no question per approved `needs_person` item and a catch-all question that favors a person when the listed checks miss something.

I keep the job catalog outside the router prompt and use it to guide routing rules and tool controls. I grouped 41 jobs I want a person to handle into 10 checks.

| Score on a `needs_person` check | What the router records |
| --- | --- |
| 0.5 or higher on any check | Recommend a person. |
| 0.3 or higher but below 0.5 | Flag for review if the email would otherwise go to the agent. |

Here’s what I’ve flagged for a person.

- **Customer and order issues.** Complaints, mid-production changes, shipment problems, and, for now, all rush and expedite requests.
- **Pricing and billing.** Discounts, credits and cancellations, price exceptions, refunds and invoice corrections.
- **Policy exceptions and conflicts.** Packaging branding exceptions, compliance, and distributor channel conflicts.

The router logs one recommendation per inbound email. In production, its only action in Front is applying the advisory “Can wait” tag. In shadow runs, it only logs recommendations. [Production routing results](../evaluations/router/router-production-2026-12-26.md)

<a name="hand-off-the-work"></a>

## How the Reply Agent works

The Reply Agent is the main agent loop. Only the router would trigger it. The agent has no chat memory.

1. Read the full thread and customer context.
2. Identify each job in the email.
3. Call the permitted tools each job needs.
4. Prepare one draft reply and one internal note for the rep.

The agent’s Front identity can create drafts and comments only. Once every job in the email qualifies for live drafting, the rep would review and send the reply. The agent never sends email.

I addressed two gaps from the December 23 test. The thread now includes earlier automated sequence emails, and the agent can distinguish distributors from customers who buy direct.

In the planned silent run, neither reps nor customers will see the drafts. I’ll give the judge the rep’s actual reply as context and spot-check its verdicts. [Offline results and remaining checks](../evaluations/reply-agent/reply-agent-2026-12-28.md)

### Drafting safeguards

- Answer every question in the thread.
- When context is missing, give the most likely answer, explain when it applies, then ask for clarification.
- Flag missing information for the rep and avoid guessing.
- Never claim work is already complete or promise a ship date.

I enforce the price-link rule in code. Each link must match the customer type on record. If it doesn’t, the code removes it and flags the omission for the rep. **All 11 test cases passed.**

## Reply Agent tools

| Tool | Purpose | Availability |
| --- | --- | --- |
| [Knowledge lookup](agent-knowledge.md) | Open approved Markdown topics by name. This replaced the fact sheet. | Read-only in offline tests |
| Portal+ via MCP | Look up contacts, users, and companies through the Model Context Protocol. | Read-only in offline tests |
| [Find Similar Replies](../evaluations/reply-agent/reply-agent-2026-12-23.md#find-similar-replies) | Search past inbound emails and retrieve the reps’ replies to similar requests. | Off for drafting |
| [Build Quote](../../quote-agent/README.md) | Create priced quotes in Portal+. | Off for the Reply Agent. Live for reps through a Front @mention. |

I removed Portal+ project lookups from the current setup because I hadn’t tested them.

## Execution controls

Each task workflow has two entry points. A rep can start it with a Front @mention, or the Reply Agent can call it as a tool. I can set the two entry points independently to off, shadow, or live for each task. I enable the rep entry point first and the agent entry point last.

The workflows enforce those settings and verify Front webhook signatures.

## Rollout history

- **December 4, 2026.** The router went live.
- **December 11, 2026.** The current configuration, v2.2.2, enabled rep-triggered quoting.
- **December 21, 2026.** I opened Quote Agent to all of sales.

[Architecture diagrams](../diagrams/README.md) · [Back to the case study](../README.md)

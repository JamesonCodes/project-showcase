# System architecture

The system has three main parts. When an email arrives in Front, the pipeline gathers customer and thread context. The router uses a decision model to recommend who should handle the work. I designed the Reply Agent to use that context and its tools to prepare one draft for a rep to review.

**Routing is live for selected accounts, and all sales reps can request quotes.** I’ve tested the Reply Agent offline but never published it. It’s switched off, so a routing recommendation doesn’t start a draft. The silent run hasn’t started.

The stack includes Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake.

## Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account in Front and HubSpot, cleans and summarizes the message, then saves it in Supabase with thread identifiers and message metadata.

**Known issue.** AI cleanup sometimes removes an entire customer message, even when it contains an address or phone number. The router marks the blank email as needing no action and skips it. Before live drafting, I’ll fall back to the original text when cleanup returns nothing. The [silent run could still miss these emails](../evaluations/reply-agent/reply-agent-2026-12-30.md#what-happened-to-the-blank-emails).

A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

<a name="classify-inbound-email"></a>

## Route incoming email

The Sales Inbox Router reads each new inbound message from selected accounts and up to three preceding messages. In v2, a single [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call checks whether the message needs action, whether it reports a problem, and how urgent it is. It also asks one yes/no question per approved `needs_person` item and a catch-all question that favors a person when the listed checks miss something.

I keep the job catalog outside the router prompt and use it to guide routing rules and tool controls. I grouped 41 jobs I want a person to handle into 10 checks.

| Score on a `needs_person` check | What the router records |
| --- | --- |
| 0.5 or higher on any check | Recommend a person. |
| 0.3 or higher but below 0.5 | Flag for review if the email would otherwise go to the agent. |

Here’s what I’ve flagged for a person.

- **Customer and order issues.** Complaints, mid-production changes, shipment problems, and, for now, all rush and expedite requests.
- **Pricing and billing.** Discounts, credits and cancellations, price exceptions, refunds and invoice corrections.
- **Policy exceptions and conflicts.** Packaging branding exceptions, compliance, and distributor channel conflicts.

The router logs one recommendation per email it processes. In production, its only action in Front is applying the advisory “Can wait” tag. In shadow runs, it only logs recommendations. [Production routing results](../evaluations/router/router-production-2026-12-26.md)

<a name="hand-off-the-work"></a>

## How the Reply Agent works

The Reply Agent is the main agent loop. Only the router would trigger it. The agent has no chat memory.

1. Read the full thread, including earlier automated sequence emails. Use the customer context to distinguish distributors from customers who buy direct.
2. Identify each job in the email.
3. Call the permitted tools each job needs.
4. Prepare one draft reply and one internal note for the rep.

The agent’s Front identity can create drafts and comments only. A rep would see a draft for review only if every job in the email qualifies for live drafting. The rep decides whether to send it. The agent never sends email.

### How I tag and score drafts

After drafting, a separate step [tags each request](job-catalog.md#how-i-track-each-job) without changing the reply. Code checks the job ID and reads the needs-a-person flag from the catalog. If both tagging models fail, the system logs the draft as untagged.

I’ve built and tested the scoring workflow. During the silent run, I’ll start it by hand. GPT-5.2 checks how well the draft addresses each customer request, using the rep’s reply as context. Code determines pass or fail.

I’ll use the tags to track results by job. I’ll spot-check verdicts and review every flag for made-up facts. [Scoring tests and remaining checks](../evaluations/reply-agent/reply-agent-2026-12-30.md)

### Drafting safeguards

- Answer every question in the thread.
- If missing context makes it unclear which approved answer applies, give the most likely answer, explain when it applies, and ask for clarification.
- If a required fact is unavailable, flag it for the rep and avoid guessing.
- Never claim work is already complete or promise a ship date.

I enforce the price-link rule in code. Each link must match the customer type on record. If it doesn’t, the code removes it and flags the omission for the rep. **All 11 test cases passed.**

## Reply Agent tools

| Tool | Purpose | Availability |
| --- | --- | --- |
| [Knowledge lookup](agent-knowledge.md) | Read Markdown topics by name from GitHub. | Read-only in offline tests |
| Portal+ via MCP | Look up contacts, users, and companies through the Model Context Protocol. | Read-only in offline tests |
| [Order status](#order-status) | Look up approved order, shipment, and tracking details. | Read-only in offline tests |
| [Find Similar Replies](../evaluations/reply-agent/reply-agent-2026-12-23.md#find-similar-replies) | Find similar inbound emails and retrieve the reps’ replies. | Off for drafting |
| [Build Quote](../../quote-agent/README.md) | Create priced quotes in Portal+. | Off for the Reply Agent. Live for reps through a Front @mention. |

The knowledge tool reads the main branch with a read-only token limited to the knowledge repository. If GitHub is unreachable, it uses a backup copy. If both sources fail, the agent tells the rep it couldn’t verify the answer.

### Order status

I built order status as a read-only lookup that only the Reply Agent can call. It has no separate agent or rep @mention.

I removed direct Portal+ project lookups from the Reply Agent’s tools because I hadn’t tested them. For order status, code finds the order, checks access, and returns only approved fields.

| Control | How it works |
| --- | --- |
| Customer identity | Code reads the From address on the newest email. The model supplies only purchase order (PO) or order numbers it finds in the email. |
| Sender verification | The sender must be the main contact on the order, work at the same company, or share its work email domain. |
| Approved exception | One partner’s order desk must provide an exact PO number to use this exception. |
| Withheld results | If a teammate wrote the email or the sender is unclear, the lookup returns nothing. If the sender fails the access checks, the tool withholds the order and flags the issue for the rep. |
| Returned fields | Order status, pair count, ship-to city and state, dates, carrier, and tracking. |
| Excluded fields | Code never returns costs, margins, vendor names, or street addresses. |
| Expired estimates | I instruct the agent to omit an estimated ship date that has passed. |
| One email per run | The router sends one email at a time. The lookup also checks the run and returns nothing if it contains multiple emails. |

The lookup doesn’t cover samples, proofs, carts awaiting approval, or payment. [Order status tests and the n8n batch that mixed up tool results](../evaluations/reply-agent/reply-agent-2026-12-29.md)

## Execution controls

I designed task workflows like quoting with two independent entry points. A rep can request a quote with a Front @mention. The Reply Agent could call the same workflow as a tool once I enable that entry point.

For each task, I can set the two entry points independently to off, shadow, or live. I enable rep access first and agent access last. The workflows enforce those settings and verify Front webhook signatures.

### Before the silent run

I tested the handoff from the router to the Reply Agent in a copy of the workflow. I haven’t tested a live call yet, so I’ll check the first five by hand. I configured a Slack alert for failed live runs. It hasn’t fired yet.

I’m aiming for the week of January 4, 2027. I still need to switch the agent to its dedicated model key and decide whether to start the run. Neither reps nor customers would see the drafts. No job has qualified for live drafting.

<a name="rollout-history"></a>

## Production rollout history

- **November 10, 2026.** The first router began applying the advisory “Can wait” tag in Front.
- **December 4, 2026.** Router v2 went live.
- **December 11, 2026.** The current configuration, v2.2.2, enabled rep-triggered quoting.
- **December 21, 2026.** I opened Quote Agent to all of sales.

[Architecture diagrams](../diagrams/README.md) · [Back to the case study](../README.md)

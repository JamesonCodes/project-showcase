# System architecture

The router went live December 4, 2026. Config v2.2.2, in use since December 11, switched on rep-triggered quoting. Quote Agent opened to all of sales December 21. The Reply Agent has been tested offline and is switched off.

The stack includes Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake.

## Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

## Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, one [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call asks whether action is needed, whether a problem was reported, and how urgent it is. It also asks one yes/no question per approved `needs_person` item plus a catch-all for anything else that needs a person. The router records one decision per inbound email. Shadow runs log recommendations without acting in Front.

- **Routing.** A `needs_person` item score of at least 0.5 sends the email to a person. On the agent route, scores from 0.3 up to 0.5 flag the email for review. The catch-all leans toward a person.
- **Agent tools.** The Reply Agent works out which jobs the email contains. Each tool has a switch that controls what it can do. The job catalog informs both sets of controls and lives outside the router prompt.

The approved `needs_person` list covers 41 jobs across 10 items. Under the current list, I estimate that about 12% of emails that need action would go to a rep. I flagged jobs I consider too risky for the Reply Agent to handle today. As I learn what the agent can handle reliably, I may revise the list and update the estimate. The list covers complaints, discounts/credits/cancellations, mid-production changes, all rush and expedite requests for now, shipment problems, price exceptions, refunds and invoice corrections, packaging branding exceptions, compliance, and distributor channel conflicts.

## Hand off the work

The router is the Reply Agent’s only trigger. When enabled, the agent would prepare one draft reply and one internal note. In planned shadow testing, the AI judge will score each draft using what the rep sent as context, and I’ll spot-check the verdicts. The agent’s Front identity can create drafts and comments only.

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches and verify Front webhook signatures.

## Reply Agent tools

- **Find Similar Replies.** Searches past inbound emails and returns the rep replies for similar requests. I said I’d keep it in drafting only if it improved draft scores. The offline test found no measurable benefit, so I switched it off in drafting and kept it available for checking what reps tell customers. [Retrieval test and limitations](../evaluations/reply-agent-2026-12-23.md#find-similar-replies)
- **Build Quote.** Reps use the [Quote Agent](../../quote-agent/README.md) live to create priced Portal+ quotes from a Front @mention. The Reply Agent’s Build Quote tool call is switched off.

## Design decisions

- **Keep the router focused on the handoff.** I originally designed the router to pick a specialized agent. Once I moved to one Reply Agent, the handoff came down to two questions. Does this email need action? Does it need a person? The primary intent label had no effect on that decision, so I dropped it. The Reply Agent can identify the jobs and choose tools using the full thread. [Earlier multi-agent proposal](../diagrams/multi-agent-architecture-proposal.png)
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from memory without fresh lookups. Each run now looks up the customer and bundles live, and Portal+ calculates prices. Code blocks quotes the current lookups don’t support. The Reply Agent has no chat memory.

[Architecture diagrams](../diagrams/README.md) · [Back to the case study](../README.md)

# System architecture

The router went live December 4, 2026. Config v2.2.2, in use since December 11, switched on rep-triggered quoting. Quote Agent opened to all of sales December 21.

The stack includes Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake.

## Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

## Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, one [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call asks whether action is needed, whether a problem was reported, and how urgent it is. It also asks one yes/no question per approved `needs_person` item plus a catch-all for anything else that needs a person.

The router records one decision per inbound email. In production, it logs the person-or-agent recommendation and applies the advisory “Can wait” tag. The tag is its only action in Front. In router shadow runs, the router only logs recommendations.

- **Routing.** A `needs_person` item score of at least 0.5 puts the email on the person route in the log. If the email is on the agent route, a score of at least 0.3 and below 0.5 flags it for review. The catch-all leans toward a person.

I keep the job catalog outside the router prompt and use it to guide both routing rules and tool controls.

The approved `needs_person` list groups 41 jobs into 10 checks. I flagged work I still want a person to handle. The list covers complaints, discounts/credits/cancellations, mid-production changes, all rush and expedite requests for now, shipment problems, price exceptions, refunds and invoice corrections, packaging branding exceptions, compliance, and distributor channel conflicts.

Before rollout, I estimated that about 12% of emails needing action would go to a rep. I may revise the list and the estimate as I learn what the Reply Agent can handle reliably. [Production routing results](../evaluations/router/router-production-2026-12-26.md)

## Hand off the work

The Reply Agent is the main agent loop. I’ve tested it offline and left it switched off. Only the router would trigger it. It would use the full thread to identify each job, call permitted tools, and prepare one draft and one internal note. It has no chat memory. Its Front identity can create drafts and comments only. It never sends email.

I addressed both gaps from the December 23 test. The agent now has earlier automated sequence emails in the thread and can distinguish distributors from customers who buy direct.

The drafting instructions tell it to read the thread first and answer every question. When the answer depends on missing context, it should give the most likely answer, explain when it applies, then ask for clarification. It must flag missing information for the rep, avoid guessing, never claim work is already done, and never promise a ship date.

Code checks each price link against the customer type on record. If the link doesn’t fit, the check removes it and flags the omission for the rep. All 11 test cases passed. In the planned silent run, reps won’t see any drafts. I’ll use what they send as context for the judge and spot-check its verdicts. [Offline results and remaining checks](../evaluations/reply-agent/reply-agent-2026-12-28.md)

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches and verify Front webhook signatures.

## Reply Agent tools

- **Company facts.** A read-only [knowledge lookup](agent-knowledge.md) opens approved Markdown topics by name. It replaced the fact sheet.
- **Portal+ via MCP.** The Reply Agent has read-only access to contacts, users, and companies in Portal+ through the Model Context Protocol (MCP). I removed project lookups from the current setup because I hadn’t tested them.
- **Find Similar Replies.** Searches past inbound emails and returns the rep replies for similar requests. It’s switched off for drafting. [Retrieval test and limitations](../evaluations/reply-agent/reply-agent-2026-12-23.md#find-similar-replies)
- **Build Quote.** Reps use the [Quote Agent](../../quote-agent/README.md) live to create priced Portal+ quotes from a Front @mention. The Reply Agent’s Build Quote tool call is switched off.

[Architecture diagrams](../diagrams/README.md) · [Back to the case study](../README.md)

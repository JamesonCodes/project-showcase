# System architecture

The router went live December 4, 2026. Config v2.2.2, in use since December 11, switched on rep-triggered quoting. Quote Agent opened to all of sales December 21. The Reply Agent has been tested offline and is switched off.

The stack includes Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake.

## Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

## Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, one [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call asks whether action is needed, whether a problem was reported, and how urgent it is. It also asks one yes/no question per approved `needs_person` item plus a catch-all for anything else that needs a person.

The router records one decision per inbound email. In production, it logs the person-or-agent recommendation and applies the advisory “Can wait” tag. The tag is its only action in Front. Shadow runs only log recommendations.

- **Routing.** A `needs_person` item score of at least 0.5 puts the email on the person route in the log. If the email is on the agent route, a score of at least 0.3 and below 0.5 flags it for review. The catch-all leans toward a person.
- **Agent tools.** Once enabled, the Reply Agent would work out which jobs the email contains. Each tool has a switch that controls what it can do. I keep the job catalog outside the router prompt and use it to guide both routing rules and tool controls.

The approved `needs_person` list groups 41 jobs into 10 checks. I flagged work I still want a person to handle. The list covers complaints, discounts/credits/cancellations, mid-production changes, all rush and expedite requests for now, shipment problems, price exceptions, refunds and invoice corrections, packaging branding exceptions, compliance, and distributor channel conflicts.

Before rollout, I estimated that about 12% of emails needing action would go to a rep. I may revise the list and the estimate as I learn what the Reply Agent can handle reliably. [Production routing results](../evaluations/router/router-production-2026-12-26.md)

## Hand off the work

The Reply Agent is the main agent loop. It has been tested offline and is still switched off. Once enabled, the router would trigger it to read the full thread, identify the jobs in the email, and call permitted tools as needed. It would prepare one draft reply and one internal note. In planned shadow testing, the AI judge will score each draft using what the rep sent as context, and I’ll spot-check the verdicts. The agent’s Front identity can create drafts and comments only.

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches and verify Front webhook signatures.

## Reply Agent tools

- **Find Similar Replies.** Searches past inbound emails and returns the rep replies for similar requests. I said I’d keep it in drafting only if it improved draft scores. The offline test found no measurable benefit, so I switched it off in drafting and kept it available for checking what reps tell customers. [Retrieval test and limitations](../evaluations/reply-agent/reply-agent-2026-12-23.md#find-similar-replies)
- **Build Quote.** Reps use the [Quote Agent](../../quote-agent/README.md) live to create priced Portal+ quotes from a Front @mention. The Reply Agent’s Build Quote tool call is switched off.

## Design decisions

- **Keep the router focused on the handoff.** I originally designed the router to pick a specialized agent. Once I moved to one Reply Agent, the handoff came down to two questions. Does this email need action? Does it need a person? That let me drop primary and secondary intent labels from routing. I designed the Reply Agent to identify the jobs and choose tools using the full thread. [Earlier multi-agent proposal](../diagrams/multi-agent-architecture-proposal.png)
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from memory without fresh lookups. Each run now looks up the customer and bundles live, and Portal+ calculates prices. Code blocks quotes the current lookups don’t support. The Reply Agent has no chat memory.

[Architecture diagrams](../diagrams/README.md) · [Back to the case study](../README.md)

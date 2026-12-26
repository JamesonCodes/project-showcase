# AI-Native Sales Email System

I’m building a system that routes Sock Club’s sales email. The router decides which messages need action and which need a person. For work the router assigns to the Reply Agent, the agent is designed to identify each job and prepare a response.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status | Active development as of December 26, 2026. The router went live December 4. Router config v2.2.2 has been in use since December 11 and only switched on rep-triggered quoting. Quote Agent opened to all of sales December 21. The Reply Agent has been tested offline and is switched off. |
| Tools | Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, Supabase, and Snowflake |

## The problem

Sales and Sales Support teammates work from Front conversations, but the work inside a message often requires information or actions elsewhere. They need to understand the request, gather context, decide who should handle it, and follow through.

Emails are just containers for jobs. One email can contain several jobs. A request for updated artwork and pricing calls for a design revision and a quote.

*This direction also builds on findings from my [Sales Capacity Planner](../sales-capacity-planner/README.md): email jobs accounted for the largest share of estimated capacity demand. Offloading some of that work could free team capacity, improve the economics of serving accounts, and create more room for growth activity. These outcomes have not yet been measured.*

## My contribution

- **Personal responsibilities.** I’ve taken the project from the initial idea through architecture, technology selection, and implementation. I organized the system around jobs, built the shared context and routing pipeline, and discovered jobs from inbound emails and rep replies using LLM extraction, embedding clustering, and my own review.
- **AI assistance.** I used Claude to help implement the system, review routing decisions, and build and run the Reply Agent tests. I set the evaluation question and pass thresholds, checked a sample of the judge’s calls, and made the rollout decisions.

## How it works

1. **Capture.** The pipeline saves Front messages with their thread and customer context.
2. **Understand.** The router uses AI to assess whether an inbound email needs action, reports a problem, is urgent, or involves work that needs a person.
3. **Decide.** Rules use those scores to choose “Can wait,” a rep, or the Reply Agent. Borderline agent decisions are flagged for review.
4. **Do the work.** I tested the Reply Agent offline. If a job qualifies for live drafting, the agent will prepare a reply and use permitted tools. A rep will review and send every reply.
5. **Learn.** I review routing decisions and use backtests to refine the rules. I plan to use draft reviews and job outcomes to guide future changes.

<img width="2840" height="2000" alt="Sales email system v2 architecture showing the router, job catalog, and Reply Agent" src="diagrams/ai-native-sales-email-system-v2.png" />

*The v2 diagram shows the design as of December 5, 2026. Quoting by @mention is now live, Find Similar Replies is off in drafting, the Reply Agent has been tested offline, and the catalog has 195 jobs.*

### Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

### Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, one [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call asks whether action is needed, whether a problem was reported, and how urgent it is. It also asks one yes/no question per approved `needs_person` item plus a catch-all for anything else that needs a person. The router records one decision per inbound email. Shadow runs log recommendations without acting in Front.

- **Routing.** A `needs_person` item score of at least 0.5 sends the email to a person. On the agent route, scores from 0.3 up to 0.5 flag the email for review. The catch-all leans toward a person.
- **Agent tools.** The Reply Agent works out which jobs the email contains. Each tool has a switch that controls what it can do. The job catalog informs both sets of controls and lives outside the router prompt.

The approved `needs_person` list covers 41 jobs across 10 items. Under the current list, I estimate that about 12% of emails that need action would go to a rep. I flagged jobs I consider too risky for the Reply Agent to handle today. As I learn what the agent can handle reliably, I may revise the list and update the estimate. The list covers complaints, discounts/credits/cancellations, mid-production changes, all rush and expedite requests for now, shipment problems, price exceptions, refunds and invoice corrections, packaging branding exceptions, compliance, and distributor channel conflicts.

### Hand off the work

The router is the Reply Agent’s only trigger. When enabled, the agent would prepare one draft reply and one internal note. In planned shadow testing, the AI judge will score each draft using what the rep sent as context, and I’ll spot-check the verdicts. The agent’s Front identity can create drafts and comments only.

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches and verify Front webhook signatures.

### Reply Agent tools

- **Find Similar Replies.** Searches past inbound emails and returns the rep replies for similar requests. I said I’d keep it in drafting only if it improved draft scores. The offline test found no measurable benefit, so I switched it off in drafting and kept it available for checking what reps tell customers. [Retrieval test and limitations](evaluations/reply-agent-2026-12-23.md#find-similar-replies)
- **Build Quote.** Reps use the [Quote Agent](../quote-agent/README.md) live to create priced Portal+ quotes from a Front @mention. The Reply Agent’s Build Quote tool call is switched off.

### A routing decision from a historical replay

**Sanitized replay of one email.** A customer on a rush project replied to a quote to say the design tool kept changing their logo color, even after two attempts to fix it. They expected to approve the design in a few days and made no explicit request.

The v1.2 replay used the customer’s message and three earlier emails from the thread.

| Recorded decision | v1.2 replay |
| --- | --- |
| Needs-action score | Low |
| Problem score | 0.94 |
| Routing outcome | No action |

The low needs-action score took precedence over the problem signal.

In the original conversation, the rep replied about 75 minutes later. They acknowledged the complaint, offered to submit the revisions, and asked which logo color to use. The retrospective replay only wrote to a test table.

I changed the rule so a problem score above 0.5 paired with a needs-action score below 0.3 sends the message to a person for review. Three later versions routed this same message to a person. The rule carried into v2, where the problem question explicitly names proof and mockup errors. Since the example informed the fix and other settings changed between replays, I still need to test whether the rule catches similar complaints in fresh mail.

I also set up a path to flag similar complaints for our product and development team. Once active, it will send them the feedback without requiring the rep to file a ticket.

### Discover jobs from email and reply pairs

I built the catalog by studying what customers asked and how reps replied. It now has 195 jobs in 24 groups. On December 11, I split the mockup job into create and revise because they are handed off differently. The catalog still flags 41 jobs for a person. Each job keeps a readable ID across versions. I use the groups for browsing and reporting.

- **Build the sample.** I paired each inbound email with the next rep reply in the same conversation within seven days. I included up to two earlier messages and stripped greetings, signatures, and quoted replies. In the 390-pair pilot, I sampled by who replied (reps, managers, or support). I joined the pairs to records from Snowflake models a teammate built. We checked a broader set of models for work that might be missing from the thread. Quotes, tasks, samples, tags, and deals were among the records we checked.
- **Look for rare jobs.** The text-only sweep added 1,636 pairs. It included a random sample and deliberately sought out human-routed mail, long or reassigned threads, conversations involving other staff, and emails with unusual embeddings. Of the 2,026 pairs, 21% required no work.
- **Extract the work.** I gave an LLM an open prompt with no category list or example labels. It extracted 2,542 jobs for about $15, recording what each job involved, whether it was an answer or a task, the steps, systems read or written, people involved, and judgment required. In the pilot, it credited automated CRM stage changes to reps. Reps create deals through a workflow and mark Closed Lost by hand. I corrected the extraction and revised the prompt before the sweep.
- **Build the catalog.** I embedded the extracted job descriptions with `text-embedding-3-small` at 256 dimensions and used average-linkage hierarchical clustering on cosine distance. I saved clusters at several cut levels. At the 0.50 cut, the share of singletons fell from 5.6% in the pilot to 1.2% after the sweep, suggesting the sample covered most common jobs. An LLM grouped and named the jobs. I reviewed the results and required three occurrences for a job to stand alone. Merging rarer work within its group brought the catalog from 225 to 194 jobs.

I estimated job frequency from the pilot and the randomly sampled pairs. The extra unusual emails helped find rare jobs and would have inflated their frequency estimates.

In v1, I used a modified HDBSCAN method to cluster about 6,000 inbound email embeddings. An LLM proposed intent labels from messages near each cluster center. [Email Vector Lab](https://email-vector-lab.jameson-on-the-rocks.chatgpt.site/)

## Jobs and earned autonomy

I ranked the tool backlog by job volume and implementation feasibility. Order status lookup comes next.

| Tier | Who starts and completes the work |
| --- | --- |
| 0: Manual | A person initiates, prepares, and completes the job |
| 1: Human-triggered assistance | A person starts the job, AI prepares it, and a person completes it |
| 2: System-triggered assistance | The system starts and prepares the job, and a person completes it |
| 3: Bounded autonomy | The system initiates and completes within defined policy |

I considered putting a job classifier before drafting and dropped it because the router already decides between a person and the agent. I plan to have the Reply Agent tag each ask with a catalog job in its output and have code validate those tags.

I plan to test every ready job together in shadow and enable live drafting by job. A draft would post only when every job in the email is approved. The bar to enter shadow is about 67% of drafts doing the job. For live drafting, a job needs at least 20 scored drafts, with at least 80% needing light edits or none and no invented facts. I’ll judge rare jobs as a group. The job tags and posting gate are planned.

I plan to use one configuration across reps and channels, pass customer type as context, and score it separately. Rep seniority won’t affect example weights, and the scores won’t be used to rank reps.

## Decisions and lessons

- **Keep the router focused on the handoff.** I originally designed the router to pick a specialized agent. Once I moved to one Reply Agent, the handoff came down to two questions. Does this email need action? Does it need a person? The primary intent label had no effect on that decision, so I dropped it. The Reply Agent can identify the jobs and choose tools using the full thread. [Earlier multi-agent proposal](diagrams/multi-agent-architecture-proposal.png)
- **Use the rep’s work to decide what to build.** Inbound email clusters reflected topic and tone. The replies and pilot warehouse records helped me see the work the requests led to. I used that catalog to flag jobs I want a person to handle and rank the tool backlog by how often the work comes up and how feasible it is to build.
- **Score whether the draft did the job.** A rep’s reply helps establish what the customer needed and how the conversation ended. Some replies rely on calls or systems the agent cannot see, and an independently written draft can still do the job.
- **Test a tool before keeping it in drafting.** I expected past replies to help. Most failures needed a company fact, and facts from older replies can go stale. The model mostly handled tone and structure on its own.
- **Break down the score before adding more facts.** Overall performance stayed near half as I added reference material. The split by whether a reply needed a company fact showed where shadow testing might be useful.
- **Check what data was available at the time.** Order and quote lookups return current data, so I disabled them for historical tests. I also added a date cutoff to past-reply search after it returned replies sent after the test emails.
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from memory without fresh lookups. Each run now looks up the customer and bundles live, and Portal+ calculates prices. Code blocks quotes the current lookups don’t support. The Reply Agent has no chat memory.

## Progress and evidence

### Reply Agent offline evaluation

Simple replies passed 87% of the time in the 142-email approved-answers test. Replies that needed a company fact passed about a third of the time. Simple replies, mainly lost deals, follow-ups, sample offers, and artwork requests, made up about 18% of the emails needing a reply in that sample. Simple replies cleared the threshold for shadow testing. The agent as a whole fell short.

The first drafts passed about a third of the time. Find Similar Replies made no measurable difference. A fact sheet nearly doubled the pass rate on the emails I tuned on, but the rate was about half on unseen emails. Adding facts and then testing 132 approved answers across 15 topics produced no measurable lift. The approved answers are still separate from the agent. [December 23 Reply Agent evaluation](evaluations/reply-agent-2026-12-23.md)

### Router in production, December 4 to 26

The production routing log shows that the router logged the person route for 19.8% of emails needing action, above the December 4 fresh-pool share of 15% and my catalog estimate of about 12%. The reported-problem rule, which my estimate excluded, accounts for about 2 percentage points. Excluding it brings the live share to 17.8%. Rush checks fired on 44.5% of emails on the person route. Sending all rush requests to a person was my starting rule, and it’s the first I’ll revisit.

These are routing shares. Live decisions haven’t been labeled for accuracy. The person-or-agent decision is logged, and the advisory “Can wait” tag is the router’s only action in Front.

### December 4 router evaluation

The biggest change in the December 4 holdout was fewer unnecessary handoffs to reps. An LLM judge scored the holdout using both the inbound email and the rep’s actual reply. I reviewed every routing disagreement and found 0 to 1 v2 misses under the approved list. The run produced 97 usable results out of 100. Only four emails in the random sample needed a person, so most of the evidence about missed handoffs came from the targeted samples. I treat the comparison as directional. [December 4 evaluation methods and caveats](evaluations/router-v2-jobs-2026-12-04.md)

| December 4 holdout | v1.9.1 | v2 |
| --- | ---: | ---: |
| Caught among 28 emails the judge said needed a person | 20 | 22 |
| Sent to a person unnecessarily | 24 | 3 |
| Missed emails that needed action, in the 50-email random slice | 5 | 3 |

In a separate 42-email tagging check, v2.2 routed all 12 emails that needed action for handling. It also routed 2 of 15 can-wait emails for handling, as v2.0 did. The larger unlabeled set was not retested. I haven’t measured end-to-end job completion or time savings.

### Earlier v1 evaluations

I labeled the December 1 intent set and the November tagging evaluations. [v1 evaluation notes](evaluations/source-notes.md)

| Evaluation | Result | Context |
| --- | --- | --- |
| v1 tagging gate, November 6 | 1 of 121 tagged emails needed action (0.8%). | Passed under the original review rules. |
| v1 tagging follow-up, November 10 | 0 of 114 tagged emails needed action, and all 19 regression cases routed correctly. | Supported activating v1.9. Both sets informed tuning, and the original sample was relabeled. |
| v1 intent review, as of December 1 | v1.9 got 24 of 114 primary intents wrong and missed 17 of 71 secondary asks. | Both exceeded the 5% bar on the relabeled 119-email set. v1.10 and v1.11 performed worse overall and stayed off. |
| v1 person-versus-agent replay | 25 of 96 emails previously routed to an agent moved to a person. | The v1 rule sent emails to a person if an identified primary or secondary item required human handling. The replay used the labeled set. |

## Next steps

Starting shadow with simple replies is my leading option. Before shadow, I need to give the agent access to earlier automated sequence emails and reliably identify whether a customer is a distributor or buys direct.

Order status is the next tool priority. Tracking, ship estimates, and production status together fully cover about 8% of email. I’ve requested read access and am still waiting for it. I can only test the lookups in shadow because they return current data.

From 673 sampled emails, I estimate the agent could fully handle about 18% with its existing tools, about 38% with order status, and about 44% with quotes as well. These estimates describe which jobs the available tools would cover. Draft quality is measured separately.

## Supporting materials

- [Diagrams](diagrams/README.md)
- [Evaluations](evaluations/README.md)

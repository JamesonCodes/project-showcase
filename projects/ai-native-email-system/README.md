# AI-Native Sales Email System

I’m building a system for Sock Club’s high-volume sales inbox that identifies what customers need and routes the work. I’m designing it around repeatable jobs and the decisions that still need a person.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status | Active development. Router v2.2.1 has been live since December 4, 2026. It routes, logs, and applies the advisory “Can wait” tag. Customer sending is disabled, and all agent switches are off. |
| Tools | Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, and Supabase |

## The problem

Sales and Sales Support teammates work from Front conversations, but the work inside a message often requires information or actions elsewhere. They need to understand the request, gather context, decide who should handle it, and follow through.

One email can contain several jobs. A request for updated artwork and pricing calls for a design revision and a quote.

*This direction also builds on findings from my [Sales Capacity Planner](../sales-capacity-planner/README.md): email jobs accounted for the largest share of estimated capacity demand. Offloading some of that work could free team capacity, improve the economics of serving accounts, and create more room for growth activity. These outcomes have not yet been measured.*

## My contribution

- **Personal responsibilities.** I’ve taken the project from the initial idea through architecture, technology selection, and implementation. I organized the system around jobs, built the shared context and routing pipeline, and discovered jobs from inbound emails and rep replies using LLM extraction, embedding clustering, and my own review.
- **AI assistance.** I used Claude to speed up implementation and review logged decisions for missing categories and mistakes in deciding which emails needed action.

## What I mean by AI-native

The litmus test is to remove the AI and see what changes. In an AI-assisted inbox, a person still interprets the request and drives the work. A summary or draft helps them do it faster. In an AI-native workflow, AI performs a core step. In this system’s design, recognizing and routing jobs are core steps that depend on AI.

AI-native describes how the workflow works. Earned autonomy determines which actions it can take on its own.

## How it works

<img width="1420" height="1000" alt="Version 1 architecture with intent-based routing" src="diagrams/ai-native-sales-email-system.png" />

*This diagram shows v1 intent routing. See the [diagram notes](diagrams/README.md) for the v2 changes.*

### Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

### Discover jobs from email and reply pairs

In v1, I used a modified HDBSCAN method to cluster about 6,000 inbound email embeddings. An LLM proposed intent labels from messages near each cluster center, a method I illustrated in the [Email Vector Lab](https://email-vector-lab.jameson-on-the-rocks.chatgpt.site/).

For v2, I paired each inbound customer email with the next rep reply in the same conversation within seven days and included up to two earlier messages. I stripped greetings, signatures, and quoted replies. I stratified the 390-pair pilot by who replied (reps, managers, or support) and joined it to warehouse records for quotes, tasks, samples, tags, and deals. The text-only sweep added 1,636 pairs, with a random slice and deliberate oversampling of human-routed mail, long or reassigned threads, other staff involvement, and embedding outliers. Of the 2,026 pairs, 21% held no real work.

An LLM used an open prompt with no category list or example labels to extract 2,542 jobs for about $15. For each job it recorded a description, whether it was an answer or a task, the steps, systems read or written, other people involved, and the judgment required. In the pilot, the LLM credited automated CRM stage changes to reps. Reps create deals through a workflow and mark Closed Lost by hand. I corrected the extraction and revised the prompt before the sweep.

I embedded the job descriptions with `text-embedding-3-small` at 256 dimensions and saved average-linkage hierarchical clusters at several cosine-distance cuts. At the 0.50 cut, singleton clusters fell from 5.6% in the pilot to 1.2% after the sweep, which suggested I was seeing few new common jobs. An LLM assigned groups and named jobs within them. I reviewed and merged the results. I required three occurrences for a standalone job and merged rarer work within its group, reducing the catalog from 225 to 194 jobs in 24 groups. Each job keeps a readable ID across versions. The jobs describe the work. I use groups for browsing and reporting.

Phone and Portal+ work can leave no reply text, and only the pilot had warehouse records. Message history starts in mid-September 2026, so seasonal jobs may be underrepresented. I use only the random and pilot pairs for frequency estimates because the sweep overrepresents unusual mail.

### Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages. In v2, one [Decisions API](https://developers.openai.com/api/docs/guides/decisions) call asks whether action is needed, whether a problem was reported, and how urgent it is. It also asks one yes/no question per approved `needs_person` item plus a catch-all for anything else that needs a person. The router records one decision per inbound email. Shadow runs log recommendations without acting in Front.

The `needs_person` list decides who gets the work. Its 10 items cover 41 jobs across complaints, discounts/credits/cancellations, mid-production changes, all rush and expedite requests for now, shipment problems, price exceptions, refunds and invoice corrections, packaging branding exceptions, compliance, and distributor channel conflicts. I estimate that about 12% of emails with work need a rep. An item score of 0.5 or higher sends the email to a person. Scores from 0.3 up to 0.5 on the agent route are flagged for review. The catch-all leans toward a person.

The Reply Agent works out which jobs the email contains, and per-tool switches control how much it can do. The job catalog is a reference for the routing list and tool switches and sits outside the router prompt.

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

### Hand off the work

The router is the Reply Agent’s only trigger. The agent handles requests that need an answer, calls task tools as needed, and writes one Front draft plus an internal note. It starts in shadow, where a person reviews every draft. Each agent has its own Front AI identity with permission to create drafts and comments only.

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches and verify Front webhook signatures. Reps will see Auto Label, Auto Draft, Auto Follow-Up, Auto Quote, and eventually Auto Design. Engineering keeps the internal names.

### Reply Agent tools

**Production status.** All agent switches are off.

- **Find Similar Replies.** Uses vector search to find a handful of similar inbound emails and gives the Reply Agent the replies our reps sent. The agent uses those examples to shape the draft’s tone and structure and gets prices and dates from live tools. I could test ranking that favors recent replies, better outcomes, or replies from specific reps. I keep the tool only when it improves draft scores on the agent’s eval set.
- **Build Quote.** The first task tool, rebuilt from the [Quote Agent](../quote-agent/README.md). During Phase 1 shadow testing, the tool only logs what the agent would request. The draft asks the rep to run the quote.

## Jobs and earned autonomy

The catalog tracks 194 jobs with a `needs_person` flag per job. I rank the tool backlog by volume and feasibility. Status lookup comes first, and write access to the order system would unblock six of the top ten items.

| Tier | Who starts and completes the work |
| --- | --- |
| 0: Manual | A person initiates, prepares, and completes the job |
| 1: Human-triggered assistance | A person starts the job, AI prepares it, and a person completes it |
| 2: System-triggered assistance | The system starts and prepares the job, and a person completes it |
| 3: Bounded autonomy | The system initiates and completes within defined policy |

I’ve paused per-job autonomy decisions until the Reply Agent runs in shadow. I’ll use the shadow results to weigh risk, recoverability, output quality, and which actions still need a person.

## Decisions and lessons

- **Move from intents to jobs.** Intent tuning stalled on the relabeled 119-email set. Most misses had several reasonable labels, and the primary intent had no effect on the handoff. The router prompt asked about 14 intents and 12 additional “also” questions, so wording changes shifted unrelated scores. “Other” was unavailable as a secondary intent, which sent some emails with a second ask that needed a person to the agent. Clustering inbound email alone grouped messages by topic and tone. The rep’s reply helped reveal the work.
- **One agent loop for this inbox.** I chose one Reply Agent with tool calls after considering specialized sub-agents. One loop keeps the thread in context across tool calls. The router decides whether work needs a person, so it no longer needs fine-grained labels. The agent can work out related asks from the thread. [Earlier multi-agent proposal](diagrams/multi-agent-architecture-proposal.png)
- **Use decision models like smart if statements.** I moved routing and classification to OpenAI’s Decisions API with System 1 models instead of an LLM. The models interpret messy emails and give me consistent decisions I can use to drive the workflow.
- **Start evaluating early.** I start with a review small enough to run, write down what it can tell me, and refine the method as I learn.
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from chat memory without fresh lookups. Every run now looks up the customer and price sets live. Code blocks any quote that the current run’s lookups don’t support. The Reply Agent has no chat memory.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Progress and evidence

These results are directional. I labeled the December 1 intent set and the November tagging evaluations. A separate LLM judge labeled the December 4 holdout using the email and the rep’s actual reply. I reviewed every routing disagreement. I haven’t measured end-to-end job completion or time savings.

| Evaluation | Result | Context |
| --- | --- | --- |
| v2 routing holdout, December 4 | v2 caught 22 of 28 emails the judge said needed a person, versus 20 for v1.9.1. v2 sent 3 emails to a person unnecessarily, versus 24 for v1.9.1. | 97 of 100 fresh emails parsed. Only four person-needed emails came from the random slice, so the targeted slices supplied most of the recall evidence. My review found 0 to 1 v2 misses under the approved list. |
| v2 action detection, December 4 | In the random 50, v2 routed 3 emails that needed action to no action, versus 5 for v1.9.1. | In the full fresh pool, v2 sent 15% of random emails needing action to a person. The catalog estimate was about 12%. |
| v2.2 targeted tagging check, December 4 | v2.2 dropped 0 of 12 emails that needed action and over-routed 2 of 15 can-wait emails, as v2.0 did. | 42 targeted emails. The larger unlabeled set was not retested. |
| v1 tagging gate, November 6 | 1 of 121 tagged emails needed action (0.8%). | Passed under the original review rules. |
| v1 tagging follow-up, November 10 | 0 of 114 tagged emails needed action, and all 19 regression cases routed correctly. | Supported activating v1.9. Both sets informed tuning, and the original sample was relabeled. |
| v1 intent review, as of December 1 | v1.9 got 24 of 114 primary intents wrong and missed 17 of 71 secondary asks. | Both exceeded the 5% bar on the relabeled 119-email set. v1.10 and v1.11 performed worse overall and stayed off. |
| v1 person-versus-agent replay | 25 of 96 emails previously routed to an agent moved to a person. | The v1 rule sent emails to a person if an identified primary or secondary item required human handling. The replay used the labeled set. |

[December 4 evaluation methods and caveats](evaluations/router-v2-jobs-2026-12-04.md) · [v1 evaluation notes](evaluations/source-notes.md)

The stored email and decision records could support future conversation traces that show what the router saw, what it decided, and how the work was handed off.

## Supporting materials

- [Diagrams](diagrams/README.md)
- [Evaluations and evidence register](evaluations/README.md)

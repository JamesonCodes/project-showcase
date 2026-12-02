# AI-Native Sales Email System

I'm building a system around Sock Club’s sales inbox that figures out what customers need and routes the work. Classification and advisory tagging are live. I’m building a Reply Agent and task workflows so reps can review drafts and request work such as preparing quotes.

Sock Club is a high-volume, transactional business. At this stage of growth, I’m designing the system around the repeatable jobs that come through the sales inbox and the decisions that still need a person. A business with a different sales model would likely need to organize the work and draw those boundaries differently.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status | Active development. Router v1.9.1 has been live since December 1, 2026. It classifies the same way as v1.9, with all agent switches off. Production routes, logs, and applies the advisory “Can wait” tag. Customer sending is disabled. |
| Tools | Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, and Supabase |

## The problem

Sales and Sales Support teammates work from Front conversations, but the work inside a message often requires information or actions elsewhere. They need to understand the request, gather context, decide who should handle it, and follow through.

One email can contain several jobs. A customer asking for updated artwork and pricing has asked for two things, each with a different outcome and different ways it can go wrong.

*This direction also builds on findings from my [Sales Capacity Planner](../sales-capacity-planner/README.md): email jobs accounted for the largest share of estimated capacity demand. Offloading some of that work could free team capacity, improve the economics of serving accounts, and create more room for growth activity. These outcomes have not yet been measured.*

## My contribution

- **Personal responsibilities.** I’ve taken the project from the initial idea through architecture, technology selection, and implementation. I organized the system around jobs, built the shared context and routing pipeline, and used clustering to discover email intents.
- **AI assistance.** I used Claude to speed up implementation and review logged decisions for missing categories and mistakes in deciding which emails needed action.

## What I mean by AI-native

The litmus test is to remove the AI and see what changes. In an AI-assisted inbox, a person still interprets the request and drives the work. A summary or draft helps them do it faster. In an AI-native workflow, AI performs a core step. In this system’s design, recognizing and routing jobs are core steps that depend on AI.

AI-native describes how the workflow works. Earned autonomy determines which actions it can take on its own.

## How it works

<img width="1420" height="1000" alt="08-system-diagram (6)" src="diagrams/ai-native-sales-email-system.png" />

### Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

### Discover the 14 intents

I pulled roughly 6,000 inbound emails flagged as requiring action since the study began. I grouped their embeddings into clusters using a modified version of HDBSCAN, an unsupervised clustering algorithm. For each cluster, I took a handful of messages nearest its center (the centroid) and used an LLM to propose an intent label based on those examples.

That gave me a starting set of intents grounded in the work customers actually asked for, without having to guess at categories up front or label thousands of messages by hand. The patterns in those clusters also helped me decide what questions the router should ask and which items to define in the Decisions API. I froze the intent definitions on December 1. I built a playground to illustrate the method using examples that contain no proprietary data. [Email Vector Lab](https://email-vector-lab.jameson-on-the-rocks.chatgpt.site/)

### Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages in the thread. It makes two calls to [OpenAI’s Decisions API](https://developers.openai.com/api/docs/guides/decisions) to classify the request across 14 intents, assess urgency, and recommend who should handle it. Supabase holds the versioned intents and thresholds and records one decision per inbound email. The idea is to choose decision thresholds based on the relative cost of false positives and false negatives. Shadow runs log recommendations without acting in Front.

### Hand off the work

The design uses one Reply Agent and separate task workflows.

The router is the Reply Agent’s only trigger. The agent handles requests that need an answer, calls task tools as needed, and writes one Front draft plus an internal note. It starts in shadow, where a person reviews every draft. Each agent has its own Front AI identity with permission to create drafts and comments only.

Each task workflow can start from a rep’s Front @mention or a Reply Agent tool call. Each entry point has an independent off, shadow, or live switch, grouped by task. The rep entry point goes live first and the agent entry point last.

The workflows enforce the switches, verify Front webhook signatures, and check that live lookups support the quote. Reps will see Auto Label, Auto Draft, Auto Follow-Up, Auto Quote, and eventually Auto Design. Engineering keeps the internal names.

### Reply Agent tools

**Production status.** All agent switches are off.

- **Find Similar Replies.** Uses vector search to find a handful of similar inbound emails and gives the Reply Agent the replies our reps sent. The agent uses those examples to shape the draft’s tone and structure and gets prices and dates from live tools. I could test ranking that favors recent replies, better outcomes, or replies from specific reps. I keep the tool only when it improves draft scores on the agent’s eval set.
- **Build Quote.** The first task tool, rebuilt from the [Quote Agent](../quote-agent/README.md). During Phase 1 shadow testing, the tool only logs what the agent would request. The draft asks the rep to run the quote.

## A routing decision from a historical replay

**Sanitized replay of one email.** The router saw a complaint and recommended no action. A customer on a rush project replied to a quote to say the design tool kept changing their logo color, even after two attempts to fix it. They expected to approve the design in a few days and made no explicit request.

The v1.2 replay used the customer’s message and three earlier emails from the thread.

| Recorded decision | v1.2 replay |
| --- | --- |
| Needs-action score | Low |
| Problem score | 0.94 |
| Routing outcome | No action |

The rule checked the needs-action score first. That low score took precedence over the problem signal.

In the original conversation, the rep replied about 75 minutes later. They acknowledged the complaint, offered to submit the revisions, and asked which logo color to use. The retrospective replay only wrote to a test table.

I changed the rule so a problem score above 0.5 paired with a needs-action score below 0.3 sends the message to a person for review. Three later versions routed this same message to a person. Since the example informed the fix and other settings changed between replays, I still need to test whether the rule catches similar complaints in fresh mail.

I also set up a path to flag similar complaints for our product and development team. Once active, it will send them the feedback without requiring the rep to file a ticket.

## Jobs and earned autonomy

I'm building a job repository to track each job's trigger, desired outcome, measures, failure modes, frequency, impact, and priority. A separate autonomy matrix records its live tier, risk and reversibility, proposed next behavior, promotion evidence, and actions that must remain human.

| Tier | Who starts and completes the work |
| --- | --- |
| 0: Manual | A person initiates, prepares, and completes the job |
| 1: Human-triggered assistance | A person initiates; AI prepares; a person completes |
| 2: System-triggered assistance | The system initiates and prepares; a person completes |
| 3: Bounded autonomy | The system initiates and completes within defined policy |

Promotion is a decision about a specific job. Frequency alone does not justify more authority. Risk, recovery, output quality, and explicit human boundaries determine what can advance. Shadow testing lets me spot uncertain cases and review decisions against real work before granting the system more authority.

I plan to use OpenAI’s Decisions API to help choose how to handle a job based on the context of each request. The decision can adapt as the details change, while the job’s autonomy tier sets which actions are permitted and when a person needs to step in.

## Decisions and lessons

- **Keep related work in one agent.** I considered a multi-agent orchestrator. On November 24, I chose one Reply Agent to keep email context together and moved repeatable task steps into deterministic n8n workflows for stable execution. [Earlier multi-agent proposal](diagrams/multi-agent-architecture-proposal.png)
- **Expect to rebuild parts of the system.** There’s no fixed blueprint for this work. New tools become available, and building the workflow can reveal a simpler way to solve the same problem. I initially used a general-purpose LLM for routing and classification. Moving those decisions to OpenAI’s Decisions API with System 1 models let me remove some custom logic and simplify the pipeline.

- **Start evaluating early.** Evals are my least favorite part of building these systems, and they’re foundational to deciding what the system can do. Start with a review small enough to run, write down what it can tell you, and improve the method as you learn.

- **Timebox intent tuning.** I froze the intents on December 1 after two prompt revisions traded one error for another. I’ll track intent errors in new labeled batches. The person-versus-agent decision is the routing gate, and code enforces it.
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from chat memory without fresh lookups. Every run now looks up the customer and price sets live. Code blocks any quote that the current run’s lookups don’t support. The Reply Agent has no chat memory.

- **Organize project context like a repository.** I use a Claude Project as a working documentation repository, structured like the documentation I’d keep alongside a coding project on GitHub. Parent folders group the material, an overview folder contains a README, and numbered sections (01, 02, 03, and so on) organize topics such as routing configuration. Decision logs, evaluations, and implementation notes live in Markdown files. That gives Claude a history to reference and gives me documentation I can read, review, and update directly. Keeping that context organized has helped me navigate the system and revisit why earlier decisions were made.

## Progress and evidence

These backtests are directional. I was the sole labeler for the new intent set and the November tagging evaluations. I haven’t measured end-to-end job completion or time savings.

| Evaluation | Result | Context |
| --- | --- | --- |
| Tagging gate, November 6 | 1 of 121 tagged emails needed action (0.8%). | Passed under the original review rules. |
| Tagging follow-up, November 10 | 0 of 114 tagged emails needed action, and all 19 regression cases routed correctly. | Supported activating v1.9. Both sets informed tuning, and the original sample was relabeled. |
| Intent review, as of December 1 | v1.9 got 24 of 114 primary intents wrong and missed 17 of 71 secondary asks. | Both exceeded the 5% bar on the relabeled 119-email set. v1.10 and v1.11 performed worse overall and stayed off. |
| Person-versus-agent replay | 25 of 96 emails previously routed to an agent moved to a person. | The code now routes to a person if it identifies any primary or secondary job that always requires a person. This is a replay result on the labeled set. |

On closer review, I judged most of the intent misses to be borderline. In a messy email with several asks, more than one intent label can be reasonable. The single Reply Agent gets the email context and can choose which task tools to call, so the workflow depends less on fine-tuning the router’s intent labels.

The tagging regression set grew to 21 cases. The v1.11 test surfaced two emails that needed action but would have been tagged. I rerun the tagging gate only when the prompt changes. Code-only and switch-only changes leave the tagging decision unchanged. [Evaluation methods and results](evaluations/README.md)

I can use the stored email and decision records to build conversation traces tailored to this workflow without buying a separate tracing tool. A trace could show the messages the router considered, the intent it identified, and who it recommended should handle the work. As dispatch and execution come online, the trace could include job handoffs and outcomes.

## Supporting materials

- [Diagrams](diagrams/README.md)
- [Evaluations and evidence register](evaluations/README.md)
- [Earlier build journal (historical background)](https://jamesoncodes.github.io/articles/ai-native-email-system.html)

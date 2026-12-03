# AI-Native Sales Email System

I’m building a system for Sock Club’s high-volume sales inbox that identifies what customers need and routes the work. I’m designing it around repeatable jobs and the decisions that still need a person.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status | Active development. Router v1.9.1 has been live since December 1, 2026. Its classification matches v1.9. Production routes, logs, and applies the advisory “Can wait” tag. Customer sending is disabled. |
| Tools | Front, HubSpot, n8n, JavaScript, OpenRouter, Claude, OpenAI’s Decisions API, and Supabase |

## The problem

Sales and Sales Support teammates work from Front conversations, but the work inside a message often requires information or actions elsewhere. They need to understand the request, gather context, decide who should handle it, and follow through.

One email can contain several jobs. A request for updated artwork and pricing calls for a design revision and a quote.

*This direction also builds on findings from my [Sales Capacity Planner](../sales-capacity-planner/README.md): email jobs accounted for the largest share of estimated capacity demand. Offloading some of that work could free team capacity, improve the economics of serving accounts, and create more room for growth activity. These outcomes have not yet been measured.*

## My contribution

- **Personal responsibilities.** I’ve taken the project from the initial idea through architecture, technology selection, and implementation. I organized the system around jobs, built the shared context and routing pipeline, and used clustering to discover email intents.
- **AI assistance.** I used Claude to speed up implementation and review logged decisions for missing categories and mistakes in deciding which emails needed action.

## What I mean by AI-native

The litmus test is to remove the AI and see what changes. In an AI-assisted inbox, a person still interprets the request and drives the work. A summary or draft helps them do it faster. In an AI-native workflow, AI performs a core step. In this system’s design, recognizing and routing jobs are core steps that depend on AI.

AI-native describes how the workflow works. Earned autonomy determines which actions it can take on its own.

## How it works

<img width="1420" height="1000" alt="AI-Native Sales Email System architecture" src="diagrams/ai-native-sales-email-system.png" />

### Capture and enrich emails

A Front webhook captures inbound and outbound messages. The n8n pipeline looks up the contact and account using Front and HubSpot, cleans and summarizes the message, then saves it with thread identifiers and message metadata in Supabase. A separate scheduled job generates embeddings and adds work classifications, including the task, category, work area, rationale, and classification version.

### Discover the 14 intents

I pulled roughly 6,000 inbound emails flagged as requiring action since the study began. I grouped their embeddings into clusters using a modified version of HDBSCAN, an unsupervised clustering algorithm. For each cluster, I took a handful of messages nearest its center (the centroid) and used an LLM to propose an intent label based on those examples.

Those clusters gave me intent categories grounded in customer requests and helped me decide which questions to ask in the Decisions API. I built a playground to illustrate the method with shareable examples. [Email Vector Lab](https://email-vector-lab.jameson-on-the-rocks.chatgpt.site/)

### Classify inbound email

The Sales Inbox Router reads each new inbound message and up to three preceding messages in the thread. It makes two calls to [OpenAI’s Decisions API](https://developers.openai.com/api/docs/guides/decisions) to classify the request across 14 intents, assess urgency, and recommend who should handle it. Supabase holds the versioned intents and thresholds and records one decision per inbound email. The idea is to choose decision thresholds based on the relative cost of false positives and false negatives. Shadow runs log recommendations without acting in Front.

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

I changed the rule so a problem score above 0.5 paired with a needs-action score below 0.3 sends the message to a person for review. Three later versions routed this same message to a person. Since the example informed the fix and other settings changed between replays, I still need to test whether the rule catches similar complaints in fresh mail.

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

I'm building a job repository to track each job's trigger, desired outcome, measures, failure modes, frequency, impact, and priority. A separate autonomy matrix records its live tier, risk and reversibility, proposed next behavior, promotion evidence, and actions that must remain human.

| Tier | Who starts and completes the work |
| --- | --- |
| 0: Manual | A person initiates, prepares, and completes the job |
| 1: Human-triggered assistance | A person starts the job, AI prepares it, and a person completes it |
| 2: System-triggered assistance | The system starts and prepares the job, and a person completes it |
| 3: Bounded autonomy | The system initiates and completes within defined policy |

I decide whether to grant more authority one job at a time. I review shadow results and weigh risk, recoverability, output quality, and which actions still need a person. In the planned workflow, the autonomy tier sets which actions the system can take on each request.

## Decisions and lessons

- **One agent loop for this inbox.** I considered an orchestrator with specialized sub-agents. On November 24, I chose one Reply Agent that keeps the email context together and calls deterministic n8n workflows. Repeated Decisions API prompt revisions failed to improve intent accuracy, so I froze the labels on December 1 and will track errors on fresh batches. The Reply Agent chooses tools from the email context, so tool selection depends less on fine-grained intent labels. Find Similar Replies also gives it examples of how reps handled similar requests to guide the draft. The router still decides whether an email needs action and uses intent labels to send jobs that always require a person to human review. [Earlier multi-agent proposal](diagrams/multi-agent-architecture-proposal.png)
- **Simplify the pipeline when the tools allow it.** Moving routing and classification from a general-purpose LLM to OpenAI’s Decisions API with System 1 models let me remove custom logic.
- **Start evaluating early.** I start with a review small enough to run, write down what it can tell me, and refine the method as I learn.
- **Keep chat memory for the rep’s asks.** In one Quote Agent test, it built a quote from chat memory without fresh lookups. Every run now looks up the customer and price sets live. Code blocks any quote that the current run’s lookups don’t support. The Reply Agent has no chat memory.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Progress and evidence

These backtests are directional. I was the sole labeler for the new intent set and the November tagging evaluations. I haven’t measured end-to-end job completion or time savings.

| Evaluation | Result | Context |
| --- | --- | --- |
| Tagging gate, November 6 | 1 of 121 tagged emails needed action (0.8%). | Passed under the original review rules. |
| Tagging follow-up, November 10 | 0 of 114 tagged emails needed action, and all 19 regression cases routed correctly. | Supported activating v1.9. Both sets informed tuning, and the original sample was relabeled. |
| Intent review, as of December 1 | v1.9 got 24 of 114 primary intents wrong and missed 17 of 71 secondary asks. | Both exceeded the 5% bar on the relabeled 119-email set. v1.10 and v1.11 performed worse overall and stayed off. |
| Person-versus-agent replay | 25 of 96 emails previously routed to an agent moved to a person. | The code now routes to a person if it identifies any primary or secondary job that always requires a person. This is a replay result on the labeled set. |

On closer review, I judged most intent misses to be cases where more than one label was reasonable for an email with several asks.

The tagging regression set grew to 21 cases. The v1.11 test surfaced two emails that needed action but would have been tagged. I rerun the tagging gate only when the prompt changes. Code-only and switch-only changes leave the tagging decision unchanged.

The stored email and decision records could support future conversation traces that show what the router saw, what it decided, and how the work was handed off.

## Supporting materials

- [Diagrams](diagrams/README.md)
- [Evaluations and evidence register](evaluations/README.md)
- [Earlier build journal (historical background)](https://jamesoncodes.github.io/articles/ai-native-email-system.html)

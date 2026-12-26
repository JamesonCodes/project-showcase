# AI-Native Sales Email System

I’m building a system that routes Sock Club’s sales email in Front and helps reps with the work inside each message.

## Why I built it

Sock Club is a high-volume, transactional business. My Sales Capacity Planner estimated that email accounted for the largest share of the team’s workload. I wanted to see whether helping with repeatable inbox work could reduce the effort it takes to serve accounts and give reps more time to grow them. I haven’t measured those effects yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

I think of emails as containers for jobs. A customer who asks for updated artwork and pricing is asking the rep to get two things done. The design needs a revision and the customer needs a quote. The conversation happens in Front, but completing the jobs can mean gathering context, working in another system, or handing something off to a teammate.

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status as of December 26, 2026 | The router is live and applies an advisory “Can wait” tag. It logs person-or-agent decisions. Rep-triggered quoting is live. The Reply Agent was tested offline and is switched off. |

## My contribution

I led the architecture, technology selection, and implementation. I built the shared context and routing pipeline and reviewed the job catalog. I used Claude to help implement the system, review routing decisions, and run draft evaluations. I set the evaluation criteria, checked a sample of the judge’s calls, and made rollout decisions. [Job discovery and rollout criteria](system/job-catalog.md)

## From email topics to jobs-to-be-done

I started by grouping incoming emails by topic. That gave me a way to sort the inbox, but I still couldn’t tell what a rep would have to do to resolve a request. The topic alone couldn’t tell me which tools or handoffs the work would require.

I paired customer emails with the replies reps sent and checked warehouse records for work that happened outside the thread. That showed me what reps did after the email arrived, including work the customer never saw in the reply. I used those actions to build a catalog of 195 jobs and decide which needed a person and which tools to build first. [How I built the job catalog](system/job-catalog.md)

I initially planned a multi-agent architecture where the router would choose among specialized agents. Anthropic’s article on when to fold subagents into a single agent loop helped me rethink that design. When one email asks for updated artwork and pricing, both jobs share the same customer and conversation context. A single Reply Agent can keep that context together, identify each job, choose which tools to use, and prepare one draft for a rep to review. [Anthropic’s guide to folding subagents into the main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)

Moving to a single agent loop simplified the overall system design. I removed the handoffs between specialized agents from the design and dropped primary and secondary intent labels from routing. The router decides whether the email needs action and whether it needs a person. The Reply Agent identifies the individual jobs from the thread.

## How it works

An email can take two paths after routing. A rep can handle it in Front and use tools like Quote Agent today. The planned Reply Agent path starts with the router and ends with a draft for the rep.

1. **Capture the email.** When a message arrives in Front, the pipeline adds thread and customer context.
2. **Decide who should handle it.** The router uses a decision model from OpenAI’s Decisions API to check whether the email needs action, reports a problem, is urgent, or needs a person. Today it applies an advisory “Can wait” tag in Front and logs whether it recommends a rep or the Reply Agent. [System architecture](system/architecture.md)
3. **Help the rep do the work.** If a customer asks for updated artwork and pricing, the rep decides how to handle the artwork and can @mention Quote Agent in Front to prepare a priced quote. The rep reviews it in Portal+ and sends it. [Quote Agent case study](../quote-agent/README.md)
4. **Draft when the jobs qualify.** In the planned flow, the router would trigger the Reply Agent for work on the agent route. The agent would read the thread, identify each job, use permitted tools, and prepare one draft. In shadow, drafts would be scored without sending them to customers. Once live drafting is enabled, a draft would appear in Front only if every job in the email qualifies. A rep would review and send it. The Reply Agent has been tested offline and is switched off. [Job catalog and rollout](system/job-catalog.md)

### What a routing replay changed

**Sanitized historical replay.** A customer said the design tool kept changing their logo color. They didn’t explicitly ask for help, so an early router replay marked the message as needing no action despite detecting a problem. In the original conversation, the rep offered to submit the revisions and asked which color to use. I changed the rule to send reported problems like this to a person for review. Three later versions routed that same email to a person. I still need to test whether the rule catches similar issues in fresh mail. [Full routing replay](evaluations/router-historical-replay.md)

## Progress and evidence

### What live routing showed

From December 4 to 26, the router recommended a rep for about one in five emails that needed action. Rush requests flagged many of those emails. I started with a rule that sends every rush request to a person, so that’s the first rule I’ll revisit. The log shows how often the router recommended a rep. I still need to label live decisions to see whether those recommendations were right. [Production routing results](evaluations/router-production-2026-12-26.md)

### The draft tests changed where I’d start

With routing live and the Reply Agent built, I expected the next step to be shadow testing. The agent would generate drafts alongside reps’ normal work, and I could score them without sending them to customers. I thought past replies would help it draft, so I tested that idea on historical emails first. I used the rep’s reply to understand the job and asked the judge whether the draft did it with light edits or none and no unsupported claims. About a third of the first drafts passed. Past-reply search made no measurable difference, so I switched it off for drafting.

A company fact sheet nearly doubled the pass rate on the emails I tuned on, but only about half of unseen emails passed. I then tested a larger set of approved answers because company facts were scattered across documents and old replies, and those sources sometimes disagreed. Even that set produced no measurable lift. Some emails needed something an answer sheet couldn’t supply, like the actual file a customer asked for or access to a rep’s calendar.

The split that changed my plan came from the 142-email December 23 test. Simple replies such as follow-ups and sample offers passed **87%** of the time. Replies that needed a company fact passed about **a third** of the time. That made simple replies the leading candidate for shadow testing, even though the agent as a whole fell short. [Reply Agent evaluation](evaluations/reply-agent-2026-12-23.md)

## What I learned

### Designing the workflow

- **Keep the router focused on the handoff.** Once I moved to one Reply Agent, the router no longer needed a primary intent label to decide whether an email needed action or a person. The Reply Agent can work out the individual jobs from the thread.
- **Use decision models like smart if statements.** I moved routing and classification to OpenAI’s Decisions API with System 1 models. The models interpret messy emails and give me consistent decisions I can use to drive the workflow.
- **Use replies to understand the work.** Grouping inbound emails showed what customers talked about. Rep replies and warehouse records showed what it took to help them, which gave me a better basis for deciding what to build.

### Testing what works

- **Start evaluating early.** I start with a small review and record what the sample can tell me before expanding it.
- **Judge whether the draft did the job.** A rep’s reply helps explain what the customer needed and how the conversation ended. A different draft can still solve the customer’s problem.
- **Test a tool before keeping it in drafting.** I expected past replies to help, but the test showed no measurable improvement. Most failures needed a company fact, and old replies can contain prices or policies that have changed.
- **Break down the score before adding more facts.** The overall pass rate stayed near half as I added reference material. Separating replies by whether they needed a company fact showed that simple replies were the strongest candidate for shadow testing.
- **Check what data was available at the time.** I disabled order and quote lookups in historical tests because they return today’s data. I also added a cutoff after past-reply search returned examples sent after the email being tested.

### Keeping information current

- **Look up quote facts on every run.** In one test, Quote Agent built a quote from chat memory without fresh lookups. Each run now looks up the customer and bundles, Portal+ calculates prices, and code blocks quotes that the current lookups don’t support.
- **Organize project context like a repository.** I keep decision logs, evaluations, and implementation notes in a Claude Project. The Markdown history gives Claude context and gives me a record of why I made earlier decisions.

## Next steps

Starting shadow testing with simple replies is my leading option. I plan to use those results to decide which jobs qualify for live drafting. First, the Reply Agent needs access to earlier automated sequence emails and a reliable way to tell whether a customer is a distributor or buys direct.

For replies that need company facts, I’m building and testing a knowledge base of approved facts in Markdown files. The goal is for it to be self-healing. When the Reply Agent misses a fact or encounters a gap, the system would use that miss to propose a new or revised entry for review. The follow-up test is still in progress, and the knowledge base is separate from the Reply Agent. [Approved-answers evaluation](evaluations/reply-agent-2026-12-23.md#approved-answers)

Order status is the next tool priority. I’ve requested read access to test tracking, ship estimates, and production status. Those lookups return today’s data, so I can only test them in shadow. [Rollout criteria and coverage estimates](system/job-catalog.md)

## Supporting materials

- [System documentation](system/README.md)
- [Evaluations](evaluations/README.md)
- [Diagrams](diagrams/README.md)

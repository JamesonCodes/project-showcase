# AI-Native Sales Email System

I’m building a system that routes Sock Club’s sales email in Front and helps reps with the work inside each message.

## Why I built it

A customer emails us for updated artwork and pricing. The rep has to get the design revised and prepare a quote. They’re working from one conversation in Front, but those two jobs can take different tools or different people. I think of emails as containers for jobs.

That matters at Sock Club, where we handle a high volume of transactions. My Sales Capacity Planner estimated that email accounted for the largest share of the team’s workload. I wanted to see if helping with the repeatable jobs could make accounts easier to serve and give reps more time to grow them. I haven’t measured those effects yet. [Sales Capacity Planner](../sales-capacity-planner/README.md)

| Field | Value |
| --- | --- |
| Documentation status | Documentation draft |
| Project status as of December 26, 2026 | The router is live and applies an advisory “Can wait” tag. It logs person-or-agent decisions. Rep-triggered quoting is live. The Reply Agent was tested offline and is switched off. |

## My contribution

I came up with the idea for this project and took it from the first design through implementation and testing. I designed the architecture, chose the tools, and built the pipeline that gathers email context and routes messages. I also reviewed the job catalog, set the evaluation criteria, and used the results to make rollout decisions.

I used Claude to help with implementation, review routing decisions, and run draft evaluations. I spot-checked the judge’s calls before deciding what to change. [Job discovery and rollout criteria](system/job-catalog.md)

## From email topics to jobs-to-be-done

I started by grouping incoming emails by topic. That helped me sort the inbox. It still left me with a question. What did the rep actually have to do?

I paired customer emails with rep replies and checked warehouse records for work that happened outside the thread. That gave me a catalog of 195 jobs and a way to decide which ones need a person and which tools to build first. [How I built the job catalog](system/job-catalog.md)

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

I thought past rep replies would make the Reply Agent’s drafts better. Before trying it in shadow, I tested that idea on historical emails. The rep’s reply helped me understand what needed doing. A draft passed if it did the job, needed light edits or none, and made no unsupported claims.

About a third of the first drafts passed. Searching past replies made no measurable difference, so I switched it off for drafting.

I tried a company fact sheet next. The pass rate nearly doubled on the emails I tuned on, but only about half of unseen emails passed. Company facts were scattered across documents and past replies, and the sources sometimes disagreed. I tested a larger set of approved answers and still saw no measurable lift. Some jobs needed something an answer sheet couldn’t give the agent, like the file a customer asked for or access to the rep’s calendar.

The overall score hid the part that worked. In the 142-email December 23 test, simple replies such as follow-ups and sample offers passed **87%** of the time. Replies that needed a company fact passed about **a third** of the time. That made simple replies the leading candidate for shadow testing. I’d generate and score drafts alongside reps’ normal work without sending them to customers. [Reply Agent evaluation](evaluations/reply-agent-2026-12-23.md)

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

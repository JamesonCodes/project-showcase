# Job catalog and rollout

I built the catalog to answer three questions. What work comes through the inbox? Which tools should I build first? How much of each job can I trust the system to handle?

A customer can ask for an artwork revision and a quote in one email. I track those jobs separately because they can require different tools, different people, and different levels of review.

## How I built the catalog

I started by grouping about 6,000 inbound email embeddings with a modified version of HDBSCAN. An LLM proposed intent labels from messages near each cluster center. That helped me see what customers wrote about. To see what reps actually did, I paired emails with replies and checked for work outside the thread. [Email Vector Lab](https://email-vector-lab.jameson-on-the-rocks.chatgpt.site/)

| What I counted | Total |
| --- | ---: |
| Inbound emails paired with rep replies | 2,026 |
| Individual instances of work extracted from those pairs | 2,542 |
| Distinct jobs in the current catalog | 195 |
| Job groups | 24 |
| Jobs flagged for a person | 41 |

### Build the sample

I paired each inbound email with the next rep reply in the same conversation if it came within seven days. I included up to two earlier messages and stripped greetings, signatures, and quoted replies.

For the 390-pair pilot, I sampled by who replied (reps, managers, or support). I joined the pairs to records from Snowflake models a teammate built. We also checked a broader set of models for work the thread might miss, including quotes, tasks, samples, tags, and deals.

### Find less common jobs

I added 1,636 pairs in a text-only sweep. I sampled some at random and deliberately sought out emails routed to a person, long or reassigned threads, conversations involving other staff, and emails with unusual embeddings. Across the full sample, 21% of pairs required no work.

I used only the pilot and the randomly sampled pairs to estimate job frequency. The targeted examples helped me find rare jobs but would have made them look more common.

### Extract the work

I gave an LLM an open prompt with no category list or example labels. For each job, it recorded what the work involved, whether it was an answer or a task, the steps, the systems read or written to, the people involved, and the judgment required. The extraction cost about $15.

In the pilot, the model credited reps for automated CRM stage changes. Reps create deals through a workflow and mark Closed Lost by hand. I corrected the extraction and revised the prompt before the text-only sweep.

### Group and validate the jobs

I embedded the job descriptions with `text-embedding-3-small` at 256 dimensions and used average-linkage hierarchical clustering on cosine distance. I saved clusters at several cut levels. At the 0.50 cut, the share of singletons fell from 5.6% in the pilot to 1.2% after the sweep. That suggested the sample covered most common jobs.

An LLM grouped and named the jobs. I reviewed the results and required at least three occurrences for a job to stand alone. Merging rarer work within each group brought the catalog from 225 jobs to 194. On December 11, I split creating a mockup from revising one because the handoffs differ. That brought the count to 195.

Each job keeps a readable ID across versions. I use groups for browsing and reporting.

## Jobs and earned autonomy

I assign autonomy to individual jobs. A rep can ask Quote Agent to prepare a quote, while a pricing exception in the same conversation still needs a person.

| Tier | Level | Who starts | Who prepares | Who completes |
| --- | --- | --- | --- | --- |
| 0 | Manual | Person | Person | Person |
| 1 | Human-triggered assistance | Person | AI | Person |
| 2 | System-triggered assistance | System | AI | Person |
| 3 | Bounded autonomy | System | System | System, within defined policy |

[Rep-triggered quoting](../../quote-agent/README.md) is live at Tier 1. The planned Reply Agent workflow would be Tier 2. The router would trigger the agent to draft a reply, and a rep would review and send it.

## How a job qualifies for live drafting

I plan to test eligible jobs together in a silent run (shadow mode), then approve live drafting one job at a time. In a silent run, neither reps nor customers see the drafts.

| Decision | What I require |
| --- | --- |
| Start silent testing | About 67% of drafts pass the offline evaluation overall. |
| Enable live drafting for a job | At least 20 scored drafts for that job, at least 80% needing light edits or none, and no invented facts. |
| Show a draft to a rep | Every job in the email qualifies for live drafting. |

The Reply Agent reached the [silent testing threshold on December 28](../evaluations/reply-agent/reply-agent-2026-12-28.md#what-i-decided). It’s still switched off. No individual job has qualified for live drafting.

I dropped the idea of a separate job classifier before drafting because the router already recommends a person or the agent.

I moved job tagging ahead of the silent run so every silent draft can count toward the 20 scored drafts each job needs. I still need to build it. The Reply Agent would tag each draft with the catalog jobs it covers, and code would validate the tags. Before showing a draft to a rep, code would check that every job qualifies. If only quoting qualified in the artwork and pricing example, the rep wouldn’t see a partial draft.

I’ll evaluate rare jobs as a group. I plan to use one configuration across reps and channels, give the agent the customer type as context, and review scores by customer type. Rep seniority won’t affect how I weight examples, and I won’t use the scores to rank reps.

## How I prioritize tools

I weigh how often a job comes up against how feasible it is to build the tool it needs. I also look at how often that tool would let the agent handle every job in an email.

I estimated coverage for three tool combinations using 673 sampled emails. I started with the tools available at the time, then considered adding order status, then both order status and quoting. I counted an email as fully covered only if the tools could handle every job in it. I measure draft quality separately.

I built and tested the read-only order status lookup on December 29. Order emails cleared my offline bar for silent testing. The lookup is connected to the Reply Agent, which is still off. [Order status evaluation](../evaluations/reply-agent/reply-agent-2026-12-29.md)

[Back to the case study](../README.md)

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

### How I sampled the emails

I paired each inbound email with the next rep reply in the same conversation if it came within seven days. I included up to two earlier messages and stripped greetings, signatures, and quoted replies.

For the 390-pair pilot, I sampled by who replied (reps, managers, or support). I joined the pairs to records from Snowflake models a teammate built. We also checked a broader set of models for work the thread might miss, including quotes, tasks, samples, tags, and deals.

### How I found less common jobs

I added 1,636 pairs in a text-only sweep. I sampled some at random and deliberately sought out emails routed to a person, long or reassigned threads, conversations involving other staff, and emails with unusual embeddings. Across the full sample, 21% of pairs required no work.

I used only the pilot and the randomly sampled pairs to estimate job frequency. The targeted examples helped me find rare jobs but would have made them look more common.

### What the reps actually did

I gave an LLM an open prompt with no category list or example labels. For each job, it recorded what the work involved, whether it was an answer or a task, the steps, the systems read or written to, the people involved, and the judgment required. The extraction cost about $15.

During the pilot, the model credited reps for CRM stage changes that happened automatically. I had to separate what the workflow did from what the rep did. Reps create deals through a workflow but mark them Closed Lost by hand. I corrected the extraction and revised the prompt before the text-only sweep.

### How I arrived at 195 jobs

I embedded the job descriptions with `text-embedding-3-small` at 256 dimensions and used average-linkage hierarchical clustering on cosine distance. I saved clusters at several cut levels. At the 0.50 clustering threshold, the share of job descriptions that formed a cluster on their own fell from 5.6% in the pilot to 1.2% after the sweep. That suggested the sample covered most common jobs.

An LLM grouped and named the jobs. I reviewed the results and required at least three occurrences for a job to stand alone. Merging rarer work within each group brought the catalog from 225 jobs to 194. On December 11, I split creating a mockup from revising one because the handoffs differ. That brought the count to 195.

Each job keeps a readable ID across versions. I use groups for browsing and reporting.

## How I prioritize tools

I prioritize tools based on how often the work comes up, how difficult the tool would be to build, and how often it would let the agent handle an entire email.

A quoting tool might cover a common job. But when a customer also asks for revised artwork, the rep still has to arrange the revision.

I estimated coverage across 673 sampled emails using three combinations of tools. I started with the tools available at the time, then considered adding order status, then both order status and quoting. I counted an email as fully covered only if the tools could handle every job in it. I measure draft quality separately.

On December 29, I built and tested a read-only order status lookup. It’s connected to the Reply Agent, which is still switched off.

Having the right tools tells me which jobs the agent could attempt. Evaluations tell me which jobs I’m willing to let it handle.

## Jobs and earned autonomy

Each job can move between tiers independently, even when several jobs appear in one email. A rep can ask Quote Agent to prepare a quote, while a pricing exception in the same conversation still needs a person.

| Tier | Level | Who starts | Who prepares | Who completes |
| --- | --- | --- | --- | --- |
| 0 | Manual | Person | Person | Person |
| 1 | Human-triggered assistance | Person | AI | Person |
| 2 | System-triggered assistance | System | AI | Person |
| 3 | Bounded autonomy | System | System | System, within defined policy |

[Rep-triggered quoting](../../quote-agent/README.md) is live at Tier 1. The planned Reply Agent workflow would be Tier 2. The router would trigger the agent to draft a reply, and a rep would review and send it.

<a name="how-i-plan-to-track-each-job"></a>

## How I track each job

I originally planned to have the Reply Agent tag its own drafts. On December 30, I built and tested a separate step that runs after drafting so tagging can’t change the reply. It’s connected to the Reply Agent, which is still off.

For each request, the tagger picks a catalog job or “other” and records whether the draft handled it or handed it to a rep. Code validates the job ID and gets the needs-a-person flag from the catalog. DeepSeek tags the jobs, with Gemini as backup. If both fail, the system logs the draft as untagged. [How I chose the tagger](../evaluations/reply-agent/reply-agent-2026-12-30.md#could-the-tagger-identify-each-job)

Once silent testing starts, I’ll use those tags to count scored drafts by job.

## How a job qualifies for live drafting

I plan to test eligible jobs together in a silent run (shadow mode), then approve live drafting one job at a time.

**Start silent testing.** My threshold is an overall pass rate of roughly 67% on the offline evaluation. During the silent run, neither reps nor customers would see the drafts.

**Enable live drafting for a job.** I’ll require all of the following.

- At least 20 scored drafts for that job.
- Correct handling of the job in at least 80% of those drafts.
- No more than 5% of those drafts contain made-up facts.
- No confirmed made-up price, date, tracking number, or policy is still awaiting a fix.

**Show a draft to a rep.** Code would check that every job in the email qualifies. If quoting qualified but artwork revisions didn’t, the rep wouldn’t see a partial reply.

**Pause live drafting for a job.** I’ll pull a job back if a made-up fact reaches a customer or fewer than 80% of the last 20 drafts for that job are right.

The judge raises false alarms, so I’ll check every flag before acting on it. I’ll revisit these criteria after the first week of silent testing. [December 30 evaluation](../evaluations/reply-agent/reply-agent-2026-12-30.md#when-a-job-qualifies-for-live-drafting)

The Reply Agent met my offline threshold for silent testing on [everyday emails on December 28](../evaluations/reply-agent/reply-agent-2026-12-28.md#what-i-decided) and [order status emails on December 29](../evaluations/reply-agent/reply-agent-2026-12-29.md). I haven’t started the silent run. **No individual job has qualified for live drafting.**

## How I’ll evaluate performance fairly

I plan to use the same configuration across reps and channels, give the agent the customer type as context, and review results by customer type.

I’ll group rare jobs for analysis. Each job will still need to qualify for live drafting on its own.

I’m measuring how well the system handles the work. Rep seniority won’t affect how I weight examples, and I won’t use the scores to rank reps.

[Back to the case study](../README.md)

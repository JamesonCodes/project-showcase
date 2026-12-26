# Job catalog and rollout

## Discover jobs from email and reply pairs

I built the catalog by studying what customers asked and how reps replied. It now has 195 jobs in 24 groups. On December 11, I split the mockup job into create and revise because they are handed off differently. The catalog still flags 41 jobs for a person. Each job keeps a readable ID across versions. I use the groups for browsing and reporting.

- **Build the sample.** I paired each inbound email with the next rep reply in the same conversation if it came within seven days. I included up to two earlier messages and stripped greetings, signatures, and quoted replies. In the 390-pair pilot, I sampled by who replied (reps, managers, or support). I joined the pairs to records from Snowflake models a teammate built. We checked a broader set of models for work that might be missing from the thread. Quotes, tasks, samples, tags, and deals were among the records we checked.
- **Look for rare jobs.** The text-only sweep added 1,636 pairs. I sampled some pairs at random and sought out mail routed to a person, long or reassigned threads, conversations involving other staff, and emails with unusual embeddings. Of the 2,026 pairs, 21% required no work.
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

My plan is to test eligible jobs together in shadow, then approve live drafting one job at a time. A job can enter shadow when about 67% of drafts do the job. To qualify for live drafting, a job needs at least 20 scored drafts. At least 80% must need light edits or none, and the drafts must contain no invented facts. I’ll judge rare jobs as a group.

I plan to use the job tags to check each email before posting a draft. Every job in the email would need to qualify.

I plan to use one configuration across reps and channels. I’ll give the agent the customer type as context and review scores by customer type. Rep seniority won’t affect example weights, and the scores won’t be used to rank reps.

## Tool priorities and reach estimates

Order status is the next tool priority. Tracking, ship estimates, and production status together fully cover about 8% of email. I’ve requested read access and am still waiting for it. I can only test the lookups in shadow because they return current data.

From 673 sampled emails, I estimate the agent could fully handle about 18% with its existing tools, about 38% with order status, and about 44% with quotes as well. These estimates describe which jobs the available tools would cover. Draft quality is measured separately.

[Back to the case study](../README.md)

# Sales work ledger vision

The inbox router helps me decide who should handle an email. I want to extend the AI-Native Sales Email System so it can learn from what happened after each job and recommend what to do next. The ledger is a proposed Snowflake model with one record per job. There’s no scheduled rollout.

## Follow one quote job

**Synthetic example.** A customer emails asking for an artwork revision and a quote. The ledger would keep those as separate jobs. For the quote, it would record who prepared it, whether a rep started the work or the system did, and what happened afterward. If the customer later placed an order for that deal, the order would count as a later event. It would take more evidence to tell whether the quote changed the outcome.

The job catalog would give each record a stable job ID. I’d use Front events to measure how long work waited in a queue and time studies to estimate hands-on effort. A handoff can add another wait, so I’d keep queue time separate from hands-on time. Agent run records would add run cost and the configuration used.

## How I’d score what happened after a play

For each play, I’d record where the conversation or deal stood when the work happened. Then I’d look for the next event that shows progress in Front or Portal+, such as a quote sent, a proof approved, or an order placed. I’d use historical data to set a time window for each stage and mark the work as stalled if no qualifying event follows within that window. Deals can skip steps. An order could count even if there was no new mockup in between.

The hardest part is linking an email to the right deal when an account has several open. I’d keep the work record grounded in what was known at the time and link later events separately. The ledger would store job and event references and leave email bodies, prompts, and evaluation labels in their source systems.

## Learn which play to recommend next

A play is a way to handle a job. For a quote, one play might be offering an upsell at the next price break. I’d compare how often and how quickly the next qualifying event followed when that play was used and when it wasn’t, starting with similar deals at the same stage.

A rep’s edit can show where a draft needed work. Even a draft that goes out unchanged can be followed by a stalled conversation. I’d use edits as feedback on the draft and score the play on whether the next event happened.

The system could use that history to suggest the next best action for an open deal, either to a rep or to a future follow-up agent. The ledger would record which play was used and what happened next, so later recommendations could draw on that outcome too. People would review proposed plays and test changes before rolling them out.

## What else I’d use it for

- **Estimate capacity.** Use observed job volume and estimated hands-on minutes to understand where rep time goes. Use queue time to see where customers wait.
- **Choose what to build next.** Compare how often a job comes up, how much effort it takes, and how ready it is for assistance.
- **Review autonomy by job.** Use live evidence to decide whether individual jobs should get more assistance or go back to a person. [Jobs and earned autonomy](job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../README.md#next-steps)

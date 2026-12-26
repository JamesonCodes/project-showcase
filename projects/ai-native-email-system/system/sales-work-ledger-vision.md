# Sales work ledger vision

The inbox router helps me decide who should handle an email. I want to extend the AI-Native Sales Email System so I can see what happened to each job after that decision. The ledger is a proposed Snowflake model with one record per job. There’s no scheduled rollout.

## Follow one quote job

**Synthetic example.** A customer emails asking for an artwork revision and a quote. The ledger would keep those as separate jobs. For the quote, it would record who prepared it, whether a rep started the work or the system did, and what happened afterward. If the customer later placed an order for that deal, the order would count as a later event. It would take more evidence to tell whether the quote changed the outcome.

The job catalog would give each record a stable job ID. I’d use Front events to measure how long work waited in a queue and time studies to estimate hands-on effort. A handoff can add another wait, so I’d keep queue time separate from hands-on time. Agent run records would add run cost and the configuration used.

## How I’d tell whether a deal moved forward

I’d link each job to the right deal and record the stage it was in when the work happened. A later stage observed in Front or Portal+ could count as progress within a window estimated from historical data. Deals can skip steps. An order could count even if there was no new mockup in between.

The hardest part is linking an email to the right deal when an account has several open. I’d keep the work record grounded in what was known at the time and link later events separately. The ledger would store job and event references and leave email bodies, prompts, and evaluation labels in their source systems.

## What I’d use it for

- **Estimate capacity.** Use observed job volume and estimated hands-on minutes to understand where rep time goes. Use queue time to see where customers wait.
- **Choose what to build next.** Compare how often a job comes up, how much effort it takes, and how ready it is for assistance.
- **Review autonomy by job.** Use live evidence to decide whether individual jobs should get more assistance or go back to a person. [Jobs and earned autonomy](job-catalog.md#jobs-and-earned-autonomy)
- **Improve how the system handles work.** Compare ways of doing the same job, such as offering an upsell with a quote, and look at what happens next. Those patterns could suggest examples, evaluation cases, or workflow changes. People would review the suggestions and test changes before rolling them out.

[Back to the case study](../README.md#next-steps)

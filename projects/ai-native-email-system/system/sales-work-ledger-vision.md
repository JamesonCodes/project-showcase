# Sales work ledger vision

The inbox router helps me decide who should handle an email. I want to extend the AI-Native Sales Email System so it can learn from what happened after each job and recommend what to do next. The ledger is a proposed Snowflake model with one record per job. There’s no scheduled rollout.

## Follow one quote job

**Synthetic example.** A customer emails asking for an artwork revision and a quote. The ledger would keep those as separate jobs. For the quote, it would record who prepared it, whether a rep started the work or the system did, and how the job was done. I call that last part the play. In this example, the play is offering an upsell at the next price break.

The job catalog would give each record a stable job ID. I’d use Front events to measure how long work waited in a queue and time studies to estimate hands-on effort. A handoff can add another wait, so I’d keep queue time separate from hands-on time. Agent run records would add run cost and the configuration used.

## How I’d score what happened after a play

For each play, I’d record where the conversation or deal stood when the work happened. Then I’d look for the next event that shows progress in Front or Portal+, such as a quote sent, a proof approved, or an order placed. If the customer in the quote example goes straight to an order, I’d count that as progress even if they skipped the mockup. The order is something I can observe. It would take more evidence to tell whether the upsell changed the outcome.

I’d start with one default time window, then use historical data to set a window for each stage. I’d look at deals that progressed and set the window at the time by which about 80% of those deals reached a later event. If no qualifying event happens within the window, I’d mark the work as stalled.

I’d score each play on whether and how quickly the next event happened, and record any errors or remakes. A fast next step can still leave someone with work to redo.

The hardest part is linking an email to the right deal when an account has several open. I’d keep the work record grounded in what was known at the time and link later events separately. The ledger would store job and event references and leave email bodies, prompts, and evaluation labels in their source systems.

## Learn which play to recommend next

Once I have enough examples, I can compare quotes that included the upsell with quotes that didn’t, starting with similar deals at the same stage. I’d look at how often and how quickly each group reached the next qualifying event.

I’d look at the work with the best outcomes for each job, whether a rep or an agent handled it. The system would use those examples to propose plays for people to review and approve. I’d use those outcomes to compare ways of doing the job and improve the play catalog across reps.

A rep’s edit can show where a draft needed work. Even a draft that goes out unchanged can be followed by a stalled conversation. I’d use edits as feedback on the draft. The play’s score would come from what happened in the conversation or deal.

The system could use that history to suggest the next best action for an open deal, either to a rep or to a future follow-up agent. The ledger would record which play was used and what happened next, so later recommendations could draw on that outcome too.

## Feed the results back into the system

- **Agent quality.** Use the strongest examples for each job to revise prompts and add evaluation cases.
- **Routing.** Compare the router’s recommendation with what actually happened. Turn disagreements into regression tests and use them to check changes to routing rules.
- **Play defaults.** Use patterns in later outcomes to propose changes, such as which price break to use for an upsell.

Those findings would give the next run better examples and give me a way to test changes before enabling them. People would decide which changes to make. Each change would have to pass its evaluation before reaching reps, and every job would have an off switch.

## What else I’d use it for

- **Estimate capacity.** Use observed job volume and estimated hands-on minutes to understand where rep time goes. Use queue time to see where customers wait.
- **Choose what to build next.** Compare how often a job comes up, how much effort it takes, and how ready it is for assistance.
- **Review autonomy by job.** Use live evidence to decide whether individual jobs should get more assistance or go back to a person. [Jobs and earned autonomy](job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../README.md#next-steps)

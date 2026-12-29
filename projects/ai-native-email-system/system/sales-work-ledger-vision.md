# Sales work ledger vision

A rep can send a draft without changing a word and still never hear back from the customer.

Rep edits help me see where the draft fell short. I also want to know what happened after the rep sent it. Did the conversation or deal move forward? What should we try the next time a customer asks for something similar?

I’m proposing a sales work ledger to connect each job, the approach we took, and what happened next. I call that approach a *play*. **There’s no scheduled rollout.**

## Follow one quote job

**Synthetic example from the [case study animation](../README.md).** A customer asks for revised artwork and pricing for 200 pairs. The Reply Agent drafts a response, and the rep sends it unchanged. The ledger would track the artwork revision and the quote as separate jobs.

| What I’d track | Quote example |
| --- | --- |
| Job | Prepare a quote for 200 pairs |
| Play | Show the lower price per pair at 250 pairs |
| Next event | Customer places an order |
| Outcome | 250 pairs ordered |

I can observe that the customer ordered 250 pairs. It would take more evidence to tell whether showing the price break changed their decision.

## What the ledger would record

I’d build a Snowflake model with one record per job, linked to a stable ID in the [job catalog](job-catalog.md). I’d record whether a rep or the system started the work, who prepared it, which play they used, and where the conversation or deal stood at the time.

I’d use Front events to measure queue time and time studies to estimate hands-on effort. A handoff can add another wait, so I’d keep those measures separate. For agent work, I’d also link the run cost and configuration.

## How I’d measure progress

I’d look for the next event in Front or Portal+ that showed progress from the starting stage. If the customer went straight from a quote to an order, I’d count that as progress even if they skipped the mockup.

I’d score each play on whether the next qualifying event happened and how long it took. I’d also track errors and remakes. A quick order can still leave the team with work to redo.

### How long should I wait for progress?

I’d start with one default time window. Once I had enough history, I’d set a window for each stage using only deals that progressed from that stage. I’d use the point by which **about 80% of those deals** reached a later event. If no qualifying event happened within the window, I’d mark the work as stalled.

### Measurement limitations

The hardest part is matching an email to the right deal when an account has several open. An order from the same customer could belong to a different conversation.

I’d keep the original record limited to what we knew when we did the work and link later events separately. The ledger would store job and event references. Email bodies, prompts, and evaluation labels would stay in their source systems.

## How the system would learn

1. **Record the play.** For the quote above, the ledger would show that the rep offered the next price break.
2. **Observe the outcome.** The order for 250 pairs would count as progress. The rep’s decision to send the draft unchanged would tell me about draft quality.
3. **Compare similar deals.** Once I had enough examples from reps and agents, I’d compare quotes with and without the offer at the same stage. I’d check how often and how quickly each group reached the next qualifying event.
4. **Recommend the next action.** If similar deals progressed more often with the offer, the system could propose that play for human review. After approval and testing, the system could recommend that a rep or a future follow-up agent show the next price break on a similar open deal.
5. **Learn from the next deal.** The ledger would record the play actually used, even if it differed from the recommendation. The outcome would become part of the next comparison.

## What those findings would improve

| Feedback | How I’d use it |
| --- | --- |
| Rep edits and accepted drafts | Use the strongest examples for each job to revise prompts and add evaluation cases. |
| Missing or corrected company facts | Flag answers for the [planned weekly librarian](agent-knowledge.md#planned-weekly-librarian) to recheck against its sources. |
| Differences between the router’s recommendation and what happened | Turn disagreements into regression tests for changes to routing rules. |
| Later customer and deal events | Propose changes to default plays, such as which price break to offer. |

People would decide which changes to make. Each change would have to pass its evaluation before reaching reps, and every job would have an off switch.

## Other uses for the ledger

- **Estimate capacity.** Combine observed job volume with estimated hands-on minutes to see where rep time goes. Use queue time to see where customers wait.
- **Choose what to build next.** Weigh job frequency, effort, and readiness for assistance alongside errors and remakes.
- **Review autonomy by job.** Use live evidence to decide which jobs should get more assistance and which should go back to a person. [Jobs and earned autonomy](job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../README.md#next-steps)

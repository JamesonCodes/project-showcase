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

I’ve built and tested a separate step that [tags each request after drafting](job-catalog.md#how-i-track-each-job). The Reply Agent is off, so there are no live drafts to tag. During silent testing, I’ll use those tags to evaluate draft quality by job. The same IDs could eventually connect each job to what happened after a rep sent the reply.

I’d build a Snowflake model with one record per job, linked to a stable ID in the [job catalog](job-catalog.md). I’d record whether a rep or the system started the work, who prepared it, which play they used, and where the conversation or deal stood at the time.

I’d use Front events to measure queue time and time studies to estimate hands-on effort. A handoff can add another wait, so I’d keep those measures separate. For agent work, I’d also link the run cost and configuration.

## How I’d measure progress

I’d look for the next event in Front or Portal+ that showed progress from the starting stage. If the customer went straight from a quote to an order, I’d count that as progress even if they skipped the mockup.

I’d score each play on whether the next qualifying event happened and how long it took. I’d also track errors and remakes. A quick order can still leave the team with work to redo.

### How long should I wait for progress?

A customer might take longer to approve a proof than to respond to a quote. I’d start with one default time window and set a window for each stage once I had enough history.

For each stage, I’d look only at deals that eventually progressed from it. I’d set the window to end when **about 80% of those deals** had reached a later qualifying event.

If the window closed without a qualifying event, I’d mark the work as stalled. The deal could still progress later.

### Measurement limitations

The hardest part is matching an email to the right deal when an account has several open. An order from the same customer could belong to a different conversation.

There’s also a risk of selection bias. Reps might offer the next price break more often to customers who already seem ready to order. A higher order rate could reflect which customers received the offer. I’d use that pattern to decide which play to test.

I’d keep the original record limited to what we knew when we did the work and link later events separately. The ledger would store job and event references. Email bodies, prompts, and evaluation labels would stay in their source systems.

## How the system would learn

I’ve reviewed by hand what reps changed in the quotes the system prepared. For replies, I’ve built and tested scoring with the rep’s reply as context, but the silent run hasn’t started. Learning from edits would come once reps can review drafts. Learning from customer outcomes is still a proposal.

Here’s how that last step could work for the quote above.

1. **Record the play.** The customer asked for pricing on 200 pairs. The ledger would show that the rep also offered the lower price per pair at 250.
2. **Observe the outcome.** The customer’s order for 250 pairs would count as progress. The rep’s decision to send the draft unchanged would tell me about draft quality.
3. **Compare similar deals.** Once I had enough examples from reps and agents, I’d compare quotes with and without the offer at the same stage. I’d check how often and how quickly each group reached the next qualifying event.
4. **Recommend the next best action.** If customers who saw the price break consistently ordered more often, the system could propose the play for human review. After approval and testing, it could recommend that a rep or a future follow-up agent show the next price break on a similar open deal.
5. **Learn from the next outcome.** The ledger would record what the rep or agent actually did, even if they chose a different play. I’d include the outcome in the next comparison so the system could refine its recommendation even when the deal stalled.

<a name="what-those-findings-would-improve"></a>

## How feedback would improve the system

| Feedback | How I’d use it |
| --- | --- |
| Rep edits and accepted drafts | Use the strongest examples for each job to revise prompts and add evaluation cases. |
| Missing or corrected company facts | Flag answers for the [planned weekly librarian](agent-knowledge.md#planned-weekly-librarian) to recheck against its sources. |
| Differences between the router’s recommendation and what happened | Turn disagreements into regression tests for changes to routing rules. |
| Later customer and deal events | Propose changes to default plays, such as which price break to offer. |

The loop would surface gaps. People would decide which changes to make. Each change would have to pass its evaluation before reaching reps, and every job would have an off switch.

## Other uses for the ledger

- **Estimate capacity.** Combine observed job volume with estimated hands-on minutes to see where rep time goes. Use queue time to see where customers wait.
- **Choose what to build next.** Weigh job frequency, effort, and readiness for assistance alongside errors and remakes.
- **Review autonomy by job.** Use live evidence to decide which jobs should get more assistance and which should go back to a person. [Jobs and earned autonomy](job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../README.md#next-steps)

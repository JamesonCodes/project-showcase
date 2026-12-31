# December 28, 2026 Reply Agent evaluation

[December 30 follow-up](reply-agent-2026-12-30.md) covers job tagging and the judge for silent drafts.

[December 29 follow-up](reply-agent-2026-12-29.md) covers order status and the sender checks.

Did the approved answers help, or did I just give the agent easier emails? To find out, I gave it the same 126 emails twice and changed where it got its facts.

## How I tested

I ran all eight tests offline on real past emails. Claude Sonnet 5.5 drafted the replies and GPT-5.2 judged them. A draft passed if it did the job, needed at most light edits, and made no unsupported claims.

For the first four tests, I’m reporting only the overall pass rate. From test 5 onward, I also report separate scores for simple replies and replies that needed a company fact. [December 23 methods and findings](reply-agent-2026-12-23.md)

## How the results evolved

I tuned the first fact sheet on the same 40 emails I used in test 2, so that score runs high. Most tests used different samples, and some were harder than others. The first and last scores don’t measure a controlled gain. I also can’t tell whether the changes between tests 6 and 7 improved quality.

| Test | Date | Setup | Emails | Overall | Needed a fact | Simple |
| --- | --- | --- | --- | ---: | ---: | ---: |
| 1 | Dec 22 | No company facts | 40 | 35% | | |
| 2 | Dec 22 | First fact sheet | Same 40 | 65% | | |
| 3 | Dec 23 | Fact sheet on held-back emails | 92 | 52% | | |
| 4 | Dec 23 | Added facts and links by hand | 158 fresh | 51% | | |
| 5 | Dec 23 | 132 approved answers | 142 new | 62% | 34% | 87% |
| 6 | Dec 28 | 232 answers | 126 new | 59% | 47% | 85% |
| 7 | Dec 28 | 301 answers and a new prompt | 99 new | 67% (66/99) | 61% (42/69) | 80% (24/30) |
| 8 | Dec 28 | Open topics as needed | Same 99 | 69% (68/99) | 64% (44/69) | 80% (24/30) |

## Did the knowledge base improve draft quality?

Yes. In test 6, I tried the old fact sheet and the 232 approved answers on the same 126 emails. The biggest difference was on the 86 emails that needed a company fact.

| Measure | Old fact sheet | Approved answers | p-value |
| --- | ---: | ---: | ---: |
| Pass rate when a fact was needed (86 emails) | 27% | 47% | 0.002 |
| Pass rate overall (126 emails) | 46% | 59% | 0.01 |
| Drafts with an unsupported claim | 21 | 11 | |

Fewer drafts made unsupported claims, too. Even with the approved answers, more than half the replies that needed a fact still failed.

<a name="could-the-agent-read-less"></a>

## Could I maintain quality at a lower cost?

In test 7, I put all 301 answers in the prompt. In test 8, I gave the agent a topic index and let it [open the topics it needed](../../system/agent-knowledge.md). I used the same 99 emails for both runs.

| Measure | All answers in the prompt | Topic lookup |
| --- | ---: | ---: |
| Draft pass rate | 67% | 69% |
| Average amount read per draft | About 136 KB | About 25 KB |
| Cost per draft | About 17 cents | 6–7 cents |

Topic lookup cut the cost per draft by **roughly 59–65%** while quality held steady. The agent opened at least one topic on 68 of the 69 emails that needed a fact.

The two runs disagreed on 34 of the 99 emails. Reusing the sample let me check whether quality held up with topic lookup. I’d need fresh emails for an independent score before drawing conclusions about the two-point difference.

## What the failures told me

In test 7, the judge seemed too strict or wrong on 9 of the 27 failed replies that needed a fact. I kept the original scores. After test 8, I checked two small fixes by hand without rescoring the drafts.

No single missing fact came up twice among the failures in test 7. I expect smaller returns from adding more answers by hand. A silent run would show me what the agent still misses in everyday sales email.

<a name="what-qualifies-for-a-silent-run"></a>

## What I decided

**The Reply Agent reached my roughly 67% threshold for a silent run.** I decided against limiting that run to simple replies. The agent is still switched off. No draft has gone to a rep or customer.

### What’s left before the silent run

This was my December 28 list. [December 29 checklist](reply-agent-2026-12-29.md#before-the-silent-run) · [December 30 update](reply-agent-2026-12-30.md#before-the-silent-run)

- Set up a dedicated model API key and budget.
- Skip blank emails.
- Set up scoring against the replies reps send.
- Recheck the router handoff end to end.

Once those checks are done, I’ll make a separate decision about switching it on.

### What would qualify a job for live drafting?

The criteria below applied on December 28. [December 30 qualification and rollback rules](reply-agent-2026-12-30.md#when-a-job-qualifies-for-live-drafting)

No job has qualified yet. For each job, I need at least 20 scored drafts, an 80% pass rate or better, and no invented facts. The 80% score for simple replies covers several jobs, so it can’t qualify any one of them. [Rollout criteria](../../system/job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../../README.md#progress-and-evidence)

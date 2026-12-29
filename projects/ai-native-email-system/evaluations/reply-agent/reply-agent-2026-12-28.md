# December 28, 2026 Reply Agent evaluation

Did the approved answers help, or did I just give the agent easier emails? To find out, I gave it the same 126 emails twice and changed where it got its facts.

## How I tested

I ran all eight tests offline on real past emails. Claude Sonnet 5.5 drafted the replies and GPT-5.2 judged them. A draft passed if it did the job, needed at most light edits, and made no unsupported claims. The split below separates emails that needed a company fact from simpler replies. For the first four tests I’m only reporting the overall score.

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

I tuned the first fact sheet on the same 40 emails I used in test 2, so that score runs high. Most other tests used different samples, and some were harder than others. The first and last rows don’t measure a controlled gain. I also can’t tell whether the changes between tests 6 and 7 improved quality. [December 23 methods and findings](reply-agent-2026-12-23.md)

## What changed on the same 126 emails

In test 6, I ran the old fact sheet alongside the 232 approved answers. I looked first at the 86 emails where the agent needed a company fact.

| Measure | Old fact sheet | Approved answers | p-value |
| --- | ---: | ---: | ---: |
| Pass rate when a fact was needed (86 emails) | 27% | 47% | 0.002 |
| Pass rate overall (126 emails) | 46% | 59% | 0.01 |
| Drafts with an unsupported claim | 21 | 11 | |

More replies passed and fewer made unsupported claims. Even with that improvement, over half the replies that needed a fact still failed.

## Could the agent read less?

In test 7, I put all 301 answers in the prompt. In test 8, I gave the agent a topic index and let it [open the topics it needed](../../system/agent-knowledge.md). It opened at least one topic on 68 of the 69 emails that needed a fact. Average reading volume fell from about 136 KB to 25 KB per draft. Cost fell from about 17 cents to 6–7 cents per draft.

I consider topic lookup an improvement because it cut the cost per draft by **roughly 59–65%** while quality held steady. The pass rate went from 67% to 69%, but the two runs disagreed on 34 of the 99 emails. Reusing the sample let me check whether quality held up. I’d need fresh emails for another independent score.

## What the failures told me

In test 7, the judge looked too strict or wrong on 9 of the 27 failed replies that needed a fact. I’ve kept the original scores. No single missing fact came up twice among the failures, so I expect smaller returns from adding more answers. After test 8, I checked two small fixes by hand without rescoring the drafts.

## What qualifies for a silent run

The agent reached my roughly 67% bar for a silent run. I decided against limiting that run to simple replies. The Reply Agent is still switched off. No draft has gone to a rep or customer.

Before I turn it on, I need a dedicated model API key and budget, a check to skip blank emails, a way to score silent drafts against the replies reps send, and an end-to-end recheck of the router handoff. I’ll make a separate decision about starting the run.

No job has cleared the bar for rep-facing drafts. I require at least 20 scored drafts for a job, an 80% pass rate or better, and no invented facts. A score for a whole group of simple emails can’t qualify an individual job. [Rollout criteria](../../system/job-catalog.md#jobs-and-earned-autonomy)

[Back to the case study](../../README.md#progress-and-evidence)

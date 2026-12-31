# December 29, 2026 Reply Agent evaluation

[December 30 follow-up](reply-agent-2026-12-30.md) covers job tagging and the judge for silent drafts.

Could the Reply Agent answer order status questions safely without hurting the quality of everyday replies?

The first order test fell short. Investigating the misses changed how I replayed historical orders, evaluated drafts, and verified who was asking about an order.

## How I tested

I continued the [December 28 tests](reply-agent-2026-12-28.md) offline on real past emails. Claude Sonnet 5.5 drafted the replies and GPT-5.2 judged them. A draft passed if it did the job, needed at most light edits, and made no unsupported claims.

## What the tests showed

| Test | Setup | Emails | Initial pass rate |
| --- | --- | --- | ---: |
| 9 | Added order lookup and the email subject | Same 99 everyday emails as tests 7 and 8 | 77% (76/99) |
| 10 | Order status emails | 45 new | 60% (27/45) |
| 11 | Added pair counts, ship-to city, and the partner exception | 42 new | 55% (23/42) |
| 12 | Fixed date handling | 51 new | 63% (32/51) |

Date errors distorted test 11. I later [rescored the same drafts from test 12](#why-i-scored-the-same-51-drafts-twice) after changing what the judge could see.

## Did order lookup hurt everyday replies?

I reran the same 99 emails from December 28 so I could compare each result with the earlier run.

| Measure | Test 8 | Test 9 |
| --- | ---: | ---: |
| Overall | 69% (68/99) | 77% (76/99) |
| Needed a company fact | 64% (44/69) | 71% (49/69) |
| Simple replies | 80% (24/30) | 90% (27/30) |

Sixteen misses became passes and eight passes became misses (p = 0.15). I saw no evidence of harm to everyday replies. I also couldn’t establish an improvement.

## Could I replay an order accurately?

About five misses in test 11 came from incorrect dates, mostly because of how I replayed old orders. The [read-only lookup](../../system/architecture.md#order-status) now hides anything that happened after the day the rep replied. I still can’t replay approvals because the order record has no approval date.

I also found a problem in the underlying data. Some shipments had a recorded ship date one day too early. The lookup now leaves out the ship day for those shipments and gives the tracking number.

## Why I scored the same 51 drafts twice

The judge couldn’t see the customer’s email address or tell that the lookup had already verified the sender. After reviewing the misses, I gave the judge both facts and had it score the same drafts again. Ten misses became passes and one pass became a miss.

| Scoring method | Passed | Pass rate |
| --- | ---: | ---: |
| Original judge context | 32/51 | 63% |
| Updated judge context | 41/51 | 80% |
| Original passes plus five clear corrections | 37/51 | 73% |

Because I changed the judge’s context after seeing the results, I wanted to know how much my decision depended on that change. Claude reviewed the ten new passes and found five clear corrections. I added only those five to the original 32 passes, keeping the one pass the judge reversed on the second run.

Both the **80%** rescore and the **73%** check cleared my roughly 67% threshold for a silent run.

<a name="who-actually-sent-the-email"></a>

## What the tests caught before rollout

**Verify the sender.** The agent used the contact on the Front conversation. When I checked 150 recent live emails, the contact differed from the sender on **16 (11%)**. Most mismatches involved colleagues at the same company.

Code now reads the From address on the newest email. If a teammate wrote it or the sender is unclear, the lookup returns nothing. I reran the six test emails that had the wrong person. All six identified the right sender.

**Isolate each email.** In a separate run with nine emails, the n8n agent node mixed up tool results. The router already sends one email at a time. The lookup now returns nothing if a run contains more than one email.

**Check for unsafe results.** Across tests 10 through 12, I found no incorrect or invented tracking numbers and no orders shared with someone who wasn’t on them.

## What still missed in test 12

| Reason | Misses after rescoring |
| --- | ---: |
| No tool could look up payment terms, an invoice, or proof status | 3 |
| The answer depended on an earlier message or attachment | 2 |
| The sender wasn’t on the order | 1 |
| The customer asked about samples | 1 |
| The draft omitted an available transit time | 1 |
| The agent claimed a phone number was missing without knowing whether it was | 1 |
| The judge made an inconsistent call | 1 |
| **Total** | **10** |

Half the misses involved information the tools couldn’t retrieve or context from earlier messages or attachments.

## How I interpret these results

The final test covered just 51 emails. About a third of verdicts change between runs with the same setup, and I adjusted the judge’s context after reviewing the misses. The results support trying a silent run. I wouldn’t use either revised score to estimate accuracy on incoming mail.

## What I decided

I’ve used up the historical order emails. The next fair test is a silent run on incoming mail.

<a name="before-the-silent-run"></a>

### What’s left before the silent run

This was my December 29 list. [December 30 progress](reply-agent-2026-12-30.md#before-the-silent-run) · [Updated qualification and rollback rules](reply-agent-2026-12-30.md#when-a-job-qualifies-for-live-drafting)

1. Set up a dedicated model API key and budget.
2. Tag every draft with its catalog job and validate the tags in code. I moved this ahead of the run so each draft can count toward the [20 scored drafts its job needs](../../system/job-catalog.md#how-a-job-qualifies-for-live-drafting).
3. Skip blank emails.
4. Set up scoring against the replies reps send.
5. Recheck the router handoff end to end.

Switching on the Reply Agent is a separate decision. It’s still off. No draft has gone to a rep or customer, and neither would see drafts during the silent run. No job has qualified for live drafting.

[Back to the case study](../../README.md#progress-and-evidence)

# December 29, 2026 Reply Agent evaluation

Could the Reply Agent answer order status questions without sharing the wrong order or getting in the way of everyday replies? The first batch of order emails fell short. When I checked the misses, I found problems in how I replayed orders, what the judge could see, and how I identified the sender.

## How I tested

I continued the [December 28 tests](reply-agent-2026-12-28.md) offline on real past emails. Claude Sonnet 5.5 drafted the replies and GPT-5.2 judged them. A draft passed if it did the job, needed at most light edits, and made no unsupported claims.

The [read-only lookup](../../system/architecture.md#order-status) hides anything that happened after the day the rep replied. I can’t replay approvals because the order record has no approval date.

## What the tests showed

| Test | Setup | Emails | Passed |
| --- | --- | --- | --- |
| 9 | Added order lookup and the email subject | Same 99 everyday emails as tests 7 and 8 | 77% (76/99) |
| 10 | Order emails | 45 new | 60% (27/45) |
| 11 | Added pair counts, ship-to city, and the partner exception | 42 new | 55% (23/42), distorted by date errors |
| 12 | Fixed date handling | 51 new | 63% (32/51) initially, 80% (41/51) after changing the judge’s context, 73% (37/51) adding only five clear corrections to the original count |

**Everyday replies.** In test 8, 69% passed (68/99). In test 9, 16 misses became passes and 8 passes became misses (p = 0.15). I saw no evidence of harm to everyday replies or a clear improvement. Of the replies that needed a fact, 71% passed (49/69). For simple replies, 90% passed (27/30).

**Order dates.** About five misses in test 11 came from wrong dates, mostly because of how I replayed old orders. That made the score unfair. I also found a real problem. For some shipments, the recorded ship date was often a day early. The lookup now leaves out the ship day for those shipments and gives the tracking number.

## Why I scored the same 51 drafts twice

The judge couldn’t see the customer’s email address or tell that the lookup had already verified the sender. Once I gave it both facts, ten drafts moved to a pass and one moved to a miss.

I changed the judge’s context after seeing the misses. To check how much my decision depended on that change, I asked Claude to review the ten new passes. It found five clear corrections. Adding just those five to the original 32 passes gives **37 of 51 (73%)**. That check keeps the original passes, including the one the second run reversed.

The full rescore was **41 of 51 (80%)**. Both readings cleared my roughly 67% bar for a silent run. The sample is small, and about a third of verdicts flip between runs with the same setup. I wouldn’t treat either score as an accuracy estimate for incoming mail.

## Who actually sent the email?

The agent used the contact on the Front conversation. When I checked 150 recent live emails, that contact differed from the sender on **16 (11%)**, mostly colleagues at the same company.

Code now reads the From address on the newest email. If a teammate wrote it or the sender is unclear, the lookup returns nothing. I reran the six test emails that had the wrong person. All six identified the right sender.

In a separate run with nine emails, the n8n agent node mixed up tool results. The router already sends one email at a time. The lookup now returns nothing if a run contains more than one email.

Across tests 10 through 12, I found no incorrect or invented tracking numbers and no orders shared with someone who wasn’t on them.

## What still missed in test 12

Of the ten misses after rescoring, three needed payment terms, an invoice, or proof status that no tool could look up. Two depended on something sent earlier or in an attachment.

The other five each had a different cause.

- The sender wasn’t on the order.
- The customer asked about samples.
- The draft left out a transit time the agent had.
- The agent claimed a phone number was missing without knowing whether it was.
- The judge made an inconsistent call.

<a name="before-the-silent-run"></a>

## What’s left before the silent run

I’ve used up the historical order emails. The next fair test is a silent run on incoming mail. I still need to do five things.

1. Set up a dedicated model API key and budget.
2. Tag every draft with its catalog job and validate the tags in code. I moved this ahead of the run so each draft can count toward the [20 scored drafts its job needs](../../system/job-catalog.md#how-a-job-qualifies-for-live-drafting).
3. Skip blank emails.
4. Set up scoring against the replies reps send.
5. Recheck the router handoff end to end.

Switching on the Reply Agent is a separate decision. It’s still off. No draft has gone to a rep or customer, and neither would see drafts during the silent run. No job has qualified for live drafting.

[Back to the case study](../../README.md#progress-and-evidence)

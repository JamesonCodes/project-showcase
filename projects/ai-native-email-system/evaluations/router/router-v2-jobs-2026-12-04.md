# December 4, 2026 router evaluation

## Fresh routing holdout

I compared v2 with the previous production version, v1.9.1, using 100 fresh emails in three groups.

- 50 at random.
- 25 that v2 routed to a person or flagged for review on the agent route.
- 25 that v1.9.1 routed to a person and v2 routed to the agent.

A judge using a different model from the router read the inbound email and the rep’s actual reply. The run produced usable results for 97 of the 100 emails.

| Measured result against judge labels | v1.9.1 | v2 |
| --- | ---: | ---: |
| Routed to a person among 28 emails labeled as needing one | 20 | 22 |
| Sent to a person without needing one | 24 | 3 |
| Missed emails that needed action, in the random slice | 5 | 3 |

I reviewed every routing disagreement. Applying the approved needs-a-person list, I found 0 to 1 v2 misses. That range reflects my own judgment.

In the full fresh pool, v2 sent 15% of random emails needing action to a person. My catalog-based estimate was about 12%.

This was one run with one judge. Its labels reflect the work the rep actually did and can go beyond the customer’s request. Only four emails in the random group were labeled as needing a person. Most of the evidence about how often the router caught those emails came from the targeted groups, so I treat the results as directional.

## Targeted tagging check

I checked the advisory “Can wait” tag separately on 42 targeted emails. v2.2 caught all 12 emails that needed action. It also routed 2 of 15 can-wait emails for handling, as v2.0 did. I accepted those two because each costs a rep a glance and further wording changes kept shifting other scores. The larger unlabeled set was not retested.

[Back to the case study](../../README.md#progress-and-evidence)

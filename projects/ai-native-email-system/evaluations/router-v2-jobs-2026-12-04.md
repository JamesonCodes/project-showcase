# December 4, 2026 router evaluation

I compared v2 routing with live v1.9.1 behavior on fresh mail and ran a targeted v2.2 check of the advisory “Can wait” tag.

## Fresh routing holdout

The 100-email holdout included 50 random emails, 25 that v2 sent to a person or flagged as a near miss, and 25 that v1.9.1 sent to a person while v2 chose the agent. An LLM judge using a different model from the router labeled each case from the inbound email and the rep’s actual reply. Of the 100 cases, 97 parsed.

| Measured result against judge labels | v1.9.1 | v2 |
| --- | ---: | ---: |
| Caught among the 28 emails labeled as needing a person | 20 | 22 |
| Sent to a person without needing one | 24 | 3 |
| Needed action but routed to no action, in the random slice | 5 | 3 |

I reviewed every routing disagreement. Applying the approved needs-a-person list, I found 0 to 1 v2 misses. That range reflects my own judgment. In the full fresh pool, v2 sent 15% of random emails needing action to a person. My catalog-based estimate was about 12%.

This was one run with one judge. Its labels reflect the work the rep actually did and can go beyond the customer’s request. The random slice contained only four emails labeled as needing a person, so the targeted slices supplied most of the evidence about how often the router caught those emails. I treat the results as directional.

## Targeted tagging check

I ran a smaller December 4 tagging check on 42 targeted emails. v2.2 routed 0 of 12 emails that needed action to no action. It over-routed 2 of 15 can-wait emails, which also happened in v2.0. I accepted those two because each costs a rep a glance and further wording changes kept shifting other scores. The larger unlabeled set was not retested.

[Back to the case study](../README.md#progress-and-evidence)

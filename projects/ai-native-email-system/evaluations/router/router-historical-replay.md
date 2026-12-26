# A routing decision from a historical replay

**Sanitized historical replay.** I replayed a customer’s report that their logo color kept changing after two attempts to fix it. The customer was on a rush project, expected to approve the design in a few days, and made no explicit request. The v1.2 replay used that message and three earlier emails from the thread. It wrote only to a test table.

| Recorded decision | v1.2 replay |
| --- | --- |
| Needs-action score | Low |
| Problem score | 0.94 |
| Routing outcome | No action |

The low needs-action score took precedence over the problem signal.

In the original conversation, the rep replied about 75 minutes later and offered to submit the revisions.

I changed the rule so a problem score above 0.5 paired with a needs-action score below 0.3 sends the message to a person for review. Three later versions routed this same message to a person. The rule carried into v2, where the problem question explicitly names proof and mockup errors.

Since the example informed the fix and other settings changed between replays, I still need to test whether the rule catches similar complaints in fresh mail.

I also set up a path to flag similar complaints for our product and development team. Once active, it will send them the feedback without requiring the rep to file a ticket.

[Back to the case study](../../README.md#how-it-works)

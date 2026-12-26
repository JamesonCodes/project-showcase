# Router in production, December 4 to 26, 2026

The router recommended a person for 19.8% of emails that needed action in production. For context, it recommended a person for 15% of random emails that needed action in the December 4 evaluation pool, and my catalog estimate was about 12%. [December 4 routing evaluation](router-v2-jobs-2026-12-04.md)

The rule for reported problems accounts for about 2 percentage points of the production figure. My catalog estimate excluded that rule. Without it, the live share was 17.8%.

Rush checks fired on 44.5% of emails on the person route. I started with a rule to send every rush request to a person, so it’s the first rule I’ll revisit.

The log shows how often the router recommended a person. I still need to label live decisions to measure accuracy. Its only action in Front is applying the advisory “Can wait” tag.

[Back to the case study](../../README.md#progress-and-evidence)

# December 23, 2026 Reply Agent evaluation

I evaluated drafts offline on real historical email. Customer and rep identities and raw messages are omitted. The scores measure whether drafts did the job under the test conditions.

## How I tested

I initially planned to compare each draft with the rep’s reply. Some rep replies were weak or relied on a call or a system the agent could not see. I used the rep’s reply to understand the job and how the conversation ended. A draft could pass with a different answer if it did the job.

GPT-5.2 judged drafts from Claude Sonnet 5.5 so the drafting model would not grade its own style. A draft passed if it did the job, needed light edits or none, and contained no unsupported claims. Tone differences counted as light edits.

- I selected 304 historical emails where the agent appeared to have what it needed. I tuned on some and held back 102 for a single run.
- I disabled order and quote lookups because they return current data. In a check of Find Similar Replies on six test emails, 11 of 18 retrieved examples were sent after the email being answered. After I added a date cutoff, zero of 17 retrieved examples came from after the email being answered.
- The held-back and fresh scores exclude 10 and four booking emails, respectively. Reps book their own calls, so I removed that job from the agent.
- For the approved-answers test, I used emails before December 7 to build the answers and tested only on emails from December 7 onward. The labelers who sorted the emails did not see the answers.

Claude helped build and run the tests and grouped the failures after reading the drafts. I set the evaluation question and pass thresholds, spot-checked verdicts, and made the decisions.

## Results

| Offline test | Measured result |
| --- | --- |
| First drafts | About one third passed. |
| Find Similar Replies | No measurable benefit. |
| Fact sheet | Nearly doubled the pass rate on the tuning emails. About half passed on unseen emails. |
| Additional facts and the larger set of approved answers | No measurable lift. |

The approved-answers test used 142 emails. Simple replies passed 87% of the time. Replies requiring a company fact passed about a third of the time. Simple replies were about 18% of the emails needing a reply in that sample, mostly lost deals, follow-ups, sample offers, and artwork requests.

### Fresh-email failures

I reviewed 77 failures from the fresh emails with Claude’s help grouping the drafts.

- Missing facts were spread across many topics. Each line I added to the fact sheet fixed about one email.
- Some jobs needed resources I had missed. Sending a template takes the actual file, and scheduling a call takes the rep’s calendar.
- One draft agreed to add a packaging item we do not sell. Several said “I’ve passed this to our team” when nobody had. I added a rule against claiming work was done, and no draft made that claim in the next run.
- Drafts volunteered facts customers had not asked for. A rule to share only what answered the question cut median draft length from 92 to 60 words, with a score change within judge noise.
- With approved answers, 11 of 142 drafts contained unsupported claims. With the old fact sheet, 15 did. A single unsupported claim fails a draft.

### Limits

Four of 40 verdicts changed on a re-score. The judge can also pass a polite reply that misses a sales opportunity. In four of the first 13 passes, the rep offered samples and the draft did not.

Before shadow testing, the agent needs access to earlier automated sequence emails and a reliable way to distinguish distributors from customers who buy direct.

## Find Similar Replies

I had planned to keep past-reply search in drafting only if it improved scores. The differences were within judge noise, so I turned it off in drafting.

Most failures involved missing facts, and I barred the agent from copying facts from old replies because prices and policies go stale. That left tone and structure, which the drafting model mostly handled already. A tone improvement would also be hard to see in this test because the judge counts tone differences as light edits.

I kept the tool for checking what reps actually tell customers. Matching individual reps’ voices remains a possible use and would need its own test.

## Approved answers

Company facts were spread across internal documents, past replies, and people’s heads. Sources sometimes disagreed, and adding facts by hand had stalled. I built an initial set of 132 customer-ready answers across 15 topics. AI agents drafted answers from internal documents, previous replies, and other company sources. Separate agents looked for evidence that would disprove them.

I allowed an answer through without my review only when an internal document supported it, at least three recent replies from at least two reps agreed, and no recent source contradicted it. Conflicts, fees, and compliance went to a person. Questions without a sourced answer went on a gap list.

I put the answers in a separate repository because access is scoped by repository. My project notes contain customer information, so the agent’s credential can access the answers without granting access to those notes. Changes are tracked and reversible.

The approved answers produced no measurable lift. Of the 44 fact-dependent emails that still failed, 12 needed a decision or a working link and 11 needed a fact we had not found. Fixing all 23 would only just reach the shadow bar, assuming every one then passed.

The answers are not connected to the Reply Agent. I plan to turn agent misses into draft answers for review, and that workflow is still to be built. I’ve expanded the set since this run, and the follow-up test is unfinished.

[Back to the case study](../README.md#progress-and-evidence)

# December 30, 2026 Reply Agent evaluation

After the [December 29 tests](reply-agent-2026-12-29.md), I had two questions to answer before deciding which jobs qualified for live drafting. Could I identify each job in a customer’s email? Could I tell how well the draft handled it?

I built and tested a job tagger and a separate draft judge. **These results tell me how well those two steps work. There’s no new draft quality score.**

I set the thresholds and made the rollout decisions. Claude helped me build, label, and check the tests.

## Could the tagger identify each job?

I originally planned to have the Reply Agent tag its own work. I moved tagging into a separate step after drafting so it can’t change the reply.

For each request, the model picks one of the 195 catalog jobs or “other” and records whether the draft handled it or handed it to the rep. Code checks the job ID and reads the needs-a-person flag from the catalog.

I gave five models the same prompt and 50 past emails containing 66 requests. Before testing, I set a 90% bar and decided to pick the cheapest model that cleared it and finished within five percentage points of the best score.

Claude labeled the requests before I ran any of the five models. **None cleared 90% against those labels. The best scored 82%.**

When a model disagreed with a label, Claude checked the request against what the rep actually sent. Claude had already seen the models’ answers, so the review wasn’t blind. With the revised labels, two models cleared the bar.

| Model | Right job after label review | Rate |
| --- | ---: | ---: |
| DeepSeek V4.1 Flash | 61/66 | 92% |
| Gemini 3.8 Flash | 60/66 | 91% |
| Claude Sonnet 5.5 | 59/66 | 89% |
| GPT-6 Luna | 54/66 | 82% |
| Claude Haiku 5.5 | 50/66 | 76% |

The top three finished within two correct answers of each other. DeepSeek was the cheaper of the two that qualified, so I chose it with Gemini as backup. I estimate tagging costs about $8 per 7,500 emails. If both models fail, the system still logs the draft and marks it untagged.

Two more misses would have put DeepSeek below 90%. Only four requests involved jobs that need a person, too few to draw conclusions about those jobs. I didn’t score the distinction between handling a request and handing it to a rep.

## How I score a silent draft

GPT-5.2 lists the requests in the customer’s email and answers four questions about each one.

1. Did the draft get it right, hand it to the rep, or get it wrong?
2. Did the draft make anything up?
3. Did the rep’s reply cover the request too?
4. If the draft fell short, was it missing a fact or a tool, relying on something only the rep could know, or misreading the email?

Code uses the judge’s answers to determine whether the draft passes. I score the draft against what the customer asked for.

The rep’s reply helps me understand the request. If it’s the only evidence for a fact in the draft, I count that fact as made up because the agent couldn’t have known it.

The judge sees the email text but can’t read attachments. I never report scores by rep. Scoring costs about 2 cents per draft.

## How well did the judge agree with Claude?

Claude independently reviewed the drafts and saved its verdicts before the judge scored them. This measures agreement between models. No human reviewer supplied the reference verdicts.

| Check | Result |
| --- | --- |
| First judge, 50 drafts | Agreed on 44/50, one short of my 45/50 bar |
| Revised judge, 50 different drafts | Agreed on 46/50 |
| Planted errors, including a wrong price or tracking number | Caught 10/10 |

Claude passed 44 of the 50 new drafts. A judge that passed everything would also have agreed on 44. I learned more from the six drafts Claude failed. The revised judge failed five of them, though one was for the wrong reason.

The judge caught every error I planted. **Made-up facts were harder to catch in real drafts.** The revised judge flagged 6 of 100 drafts. Four of those flags were false alarms, and it missed one real case.

That changed how I’ll use the judge. I’ll review every flag before anyone acts on it.

## When a job qualifies for live drafting

One false alarm shouldn’t block a job indefinitely. I’ll require all three conditions and revisit them after the first week of silent testing.

- At least 20 scored drafts for the job, with at least 80% right.
- Made-up facts in at most 5% of those drafts.
- No confirmed made-up price, date, tracking number, or policy still awaiting a fix.

I’ll pull a job back if a made-up fact reaches a customer or if fewer than 80% of its last 20 drafts are right. [Job catalog and rollout](../../system/job-catalog.md#how-a-job-qualifies-for-live-drafting)

## What happened to the blank emails?

The router already keeps empty messages from reaching the agent. When I checked the originals, I found at least 39 real customer messages that AI cleanup had emptied between November 10 and December 30. The router marked them as needing no action. About half contained only an address, ZIP code, or phone number. Reps replied to 36 of the 39 within a day.

I don’t need another blank-email filter. I need to fall back to the original text when cleanup returns nothing. I’ll make that change before live drafting. It’s still unresolved, so the silent run can miss these emails.

<a name="before-the-silent-run"></a>

## What’s left before the silent run

I settled four of the five [December 29 checks](reply-agent-2026-12-29.md#before-the-silent-run). I connected the tagger, built and tested scoring, and ruled out another blank-email filter.

To check the handoff to the Reply Agent, I replayed eight real emails through a copy of the router’s handoff steps. With the switch off, the router blocked all eight. When I simulated switching it on, only the three that should have gone through did.

The dedicated model key and budget are ready. The last setup step is to switch the agent to that key. I’m aiming for the week of January 4, 2027, but I’ll decide separately whether to start the silent run.

I haven’t tested a live call to the Reply Agent. I’ve set up a Slack alert for failed live runs, but it hasn’t fired yet. After publishing the agent, I’ll check the first five calls by hand and manually start the scoring workflow when there are drafts to review.

**The Reply Agent is still off.** I’ve never published it or shown a draft to a rep or customer. No job has qualified for live drafting.

[Back to the case study](../../README.md#progress-and-evidence)

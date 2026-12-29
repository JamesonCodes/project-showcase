# Quote Agent

I built Quote Agent to help Sock Club’s sales reps prepare quotes without waiting in the sales support queue. A rep can @mention the agent in Front to create a priced quote in Portal+, our internal quoting system.

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status | Live in production |
| My role | Designed and built Quote Agent in n8n and developed its evaluations |
| Rollout | I added Portal+ writes on December 8, 2026, started the pilot on December 11, and opened access to all of sales on December 21. |
| Tools | n8n Cloud, Front (webhook, API, and MCP), the company’s MCP server, OpenRouter, and Supabase (Postgres) |

## Why I built it

Preparing quotes is a frequent job for the sales team. An account manager would read a request in Front, @mention a sales support rep in a comment, and add context before handing off the conversation. Support would build the quote in Portal+, download the PDF, attach it to a Front comment with context, and reassign the conversation.

The request could sit behind other work in the support queue before anyone started the quote. Reps already knew how to ask for a quote with an @mention, so I kept that interaction and changed who prepared it.

Now a rep can @mention Quote Agent in the same thread and say “Quote this.” If the request is unclear, the agent asks a question in Front and waits for another @mention before creating anything in Portal+.

Once it has enough information, the agent creates a quote group and posts a short Front comment with the Portal+ link, line items, prices, and up to three things to check. The rep reviews the quote, downloads the PDF from Portal+, and sends it.

## My contribution

I designed and built the n8n workflow, integrations, and decision logic. I started by grouping six months of real quotes by how the team built them. A few patterns accounted for about 80–90% of the configurations I analyzed. I built for those patterns, left unusual quotes with reps, and used existing practices like rounding up to the minimum as defaults.

During development, I built a 24-case evaluation from real initial quote requests. I used the team’s actual quotes as the answer key, fixed the misses, and reran the tests.

In production, I wanted to know what reps changed. During the pilot, I compared each sampled quote with the version the rep ended up with and added bugs to the regression set.

- **Collaborators:** Ryu Watanabe developed the MCP server tools. Joshua Varghese developed the initial skills that informed the agent's system prompt.
- **AI assistance during development:** I used AI to brainstorm the initial architecture and speed up implementation.

## Demo

https://github.com/user-attachments/assets/4d28d966-4273-4b6c-a8b0-b3ec54a9a139

**Synthetic example.** The video follows a request for 500 crew socks. The agent reads the Front thread, looks up the customer and products in Portal+, and asks which crew style the rep wants. After the rep replies with another @mention, the workflow creates a Portal+ quote group with the requested socks, the default header cards, and an upsell quote at the next price break. Portal+ calculates the prices for both quotes.

## How it works

```mermaid
flowchart TD
  A[Rep @mentions agent in Front] --> B[Verify signature, load comment and emails]
  B --> C{Duplicate?}
  C -- yes --> R[Post comment in Front without creating a quote]
  C -- no --> D[Planner agent, read-only tools]
  D --> E{Enough information?}
  E -- no, ask --> R
  E -- yes --> F{Code checks pass?}
  F -- no, nothing written --> R
  F -- yes --> G[Fixed MCP write chain]
  G --> H[Portal+ creates and prices the quote]
  H --> Q[Post quote link in Front]
  Q --> S[Rep reviews and sends]
```

| Component | What it does |
| --- | --- |
| Front and n8n Cloud | Verify the webhook signature and load the @mention comment and the last six conversation messages. The comment takes precedence if they conflict. |
| Planner | Uses 13 read-only tools to look up the customer, products, and packaging. It returns a structured plan or asks the rep for clarification. |
| Planner configuration | Claude Sonnet 5.5 runs through OpenRouter at temperature 0.1 for up to 20 iterations. DeepSeek repairs malformed structured output. |
| Portal+ | Creates and prices the quote after validation. |
| Supabase | Stores the run log, off/shadow/live switches, evaluations, and chat memory. |

### Quoting defaults

- Add a custom header card unless the customer declines packaging.
- Include one upsell quote at the next price break unless the rep says “no upsell.”
- If the requested quantity falls below the minimum, round it up and flag the change.
- Mark every quote “shipping not included” and flag shipping requests for the rep.

### Validation and duplicate prevention

Code blocks the plan unless the current run looked up the customer and bundles live. Once the plan passes validation, a fixed sequence of separate MCP nodes writes to Portal+.

The workflow uses the comment ID as the idempotency key and checks for the same request within 15 minutes. I disabled automatic write retries to prevent duplicate writes.

### Failure handling

If a write fails, the workflow posts one Front comment explaining what it wrote and what it couldn’t write. I review runs using the run log and an internal scoreboard.

## Results and evidence

### What reps changed after rollout

In an expanded review on December 28, I checked every quote the agent had prepared since the December 21 rollout to all of sales. Reps left **121 of 169 quotes (72%)** unchanged. “Used as-is” means nobody changed the quote. I can’t tell from that whether a rep sent it.

| What changed | Quotes | Share |
| --- | ---: | ---: |
| Used as-is | 121 | 72% |
| Only shipping, duty, or tax added | 31 | 18% |
| Product, quantity, or price changed | 17 | 10% |

### How I evaluated the rollout

The pilot passed its December 18 check with 16 of 24 quotes unchanged (67%). For the rollout to all of sales, I planned to check the first 24 new quotes against the same 67% target. Reps left 15 of 24 unchanged (63%), one quote short.

I then widened the check to every quote since rollout, including those first 24. The expanded sample cleared the target. The difference between the pilot and the expanded result doesn’t establish an improvement.

### Early time and cost estimates

| What I observed | Early estimate |
| --- | ---: |
| Hands-on rep time per manual quote | About 4 minutes |
| Agent runtime per quote | About 40 seconds |
| OpenRouter cost per quote run | About $0.22 |

I estimated the average OpenRouter cost by dividing the total logged cost by the number of quote runs.

Agent runtime and hands-on rep time measure different things. I haven’t measured queue time for either workflow or whether Quote Agent reduced the total time from request to delivery.

## What I learned

- **AI plans, code writes.** I gave the planner read-only access. A fixed write sequence lets me control what gets written and when, including the timing the MCP server requires.
- **Keep pricing in Portal+.** In the prototype, the model picked price breaks and n8n did the math. Letting Portal+ calculate prices removed the risk of transcribing price breaks.
- **Look up quote facts on every run.** In one test, the agent built a quote from chat memory. I now require fresh customer and bundle lookups before creating a quote.
- **The @mention authorizes quote creation.** The rep still reviews the quote before sending it.
- **Check the final price.** Even with a correct plan, several designs of one product were priced as one design, making the quote too low. I fixed that bug, added a regression case, and added a check that reads back actual prices.
- **Turn pilot bugs into regression cases that day.** A multiline comment broke a database query. Trimming an email cut an emoji in half and stopped a run. Real inputs exposed both bugs.

## Next steps

1. Fix two separate underpricing issues found in the rollout check. One involves gift boxes and the other involves a different header card for each design.
2. Add shipping estimates and special account pricing once MCP supports them. Shipping is the biggest gap because the agent can’t price it yet.
3. Automate tracking of whether reps use, edit, or replace each quote.
4. Attach the Portal+ PDF to a Front draft. Reps do this by hand today.

## Role in the AI-Native Sales Email System

I built Quote Agent to handle quoting in the broader [AI-Native Sales Email System](../ai-native-email-system/README.md). Today, only a rep can start a quote, and the rep reviews the result. That’s Tier 1 on my [earned autonomy scale](../ai-native-email-system/system/job-catalog.md#jobs-and-earned-autonomy).

At Tier 2, I’d like the Reply Agent to recognize when a customer needs a quote and call Quote Agent directly. The rep would still review the quote before sending it. Bounded autonomy (Tier 3) is a longer-term possibility.

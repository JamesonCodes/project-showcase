# Quote Agent

I built Quote Agent to turn a sales rep's @mention in Front into a priced quote in Portal+, the company's internal quoting system. The rep reviews the quote and sends the PDF.

## Metadata

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status | Live in production |
| My role | Designed and built Quote Agent in n8n and developed its evaluations |
| Rollout | I built the Portal+ write version on December 8, 2026. The pilot opened December 11. I opened it to all of sales on December 21. |
| Tools | n8n Cloud, Front (webhook, API, and MCP), the company’s MCP server, OpenRouter, and Supabase (Postgres) |

## Problem and solution

Preparing quotes is a frequent job for the sales team. Before Quote Agent, an account manager would read the request in Front, @mention a sales support rep in a comment, and add context before handing off the conversation. Support built the quote in Portal+, downloaded the PDF, attached it to a Front comment with context, and reassigned the conversation. Requests could sit in the support queue behind competing tasks before anyone started the quote.

I kept the Front @mention so the team could adopt Quote Agent using a habit they already had. A rep can now @mention the agent in the same conversation and say “Quote this.” If the request is unclear, the agent asks in Front and waits for the rep to @mention it again before creating anything in Portal+. Once it has enough information, it creates the quote group and posts a short Front comment with the Portal+ link, line items, prices, and up to three things to check. The rep reviews the quote, downloads the PDF from Portal+, and sends it.

## My contribution

I designed and built the workflow, integrations, and decision logic. I started by analyzing six months of real quotes and grouping them by how the team built them. A small set of patterns accounted for about 80–90% of the quote configurations I analyzed, so I built for those patterns and left unusual quotes with reps. The analysis also gave me defaults that matched existing practice, such as rounding up to the minimum.

I built a 24-case evaluation from real first requests and used what the team actually quoted as the answer key. I ran the evaluation, fixed the misses, and ran it again. During the pilot, I compared each sampled quote with what the rep ended up with and added pilot bugs to the regression set.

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
| Front and n8n Cloud | Verify the webhook signature and load the @mention comment and the last six conversation messages. The comment takes precedence when they conflict. |
| Planner | Uses Claude Sonnet 5.5 through OpenRouter at temperature 0.1 with a maximum of 20 iterations. It uses 13 read-only tools to look up the customer, products, and packaging, then returns a structured plan or asks questions. DeepSeek repairs malformed structured output. |
| Validation and writes | Code checks the plan and blocks it unless the current run looked up the customer and bundles live. A fixed chain of separate MCP nodes writes to Portal+, which calculates the prices. |
| Supabase | Stores the run log, off/shadow/live switches, evaluations, and chat memory. Quote facts come from live lookups. |

The workflow adds a custom header card unless the client declines packaging. It adds one upsell quote at the next price break unless the rep says “no upsell.” It rounds below-minimum quantities up and flags the change. Every quote is marked “shipping not included,” and shipping requests are flagged for the rep.

The comment ID serves as the idempotency key, and the workflow also checks for the same request within 15 minutes. Write retries are disabled to prevent duplicate writes. If a write fails, the workflow posts one Front comment describing what was and wasn't written. I use the run log and an internal scoreboard to review runs.

## Results and evidence

| What I observed | Early estimate |
| --- | ---: |
| Hands-on rep time per manual quote | About 4 minutes |
| Agent runtime per quote | About 40 seconds |
| OpenRouter cost per quote run | About $0.22 |

I estimated the average OpenRouter cost by dividing the total logged cost by the number of quote runs.

**Queue time.** Measurement is pending for both the manual and agent workflows.

### What reps changed after rollout

The pilot passed its December 18 check. Reps left 16 of 24 quotes unchanged (67%). I planned to check the first 24 quotes after opening Quote Agent to all of sales on December 21. That first group came in one quote short of my 67% target. Reps left 15 of 24 unchanged (63%).

I then widened the December 28 check to every quote since rollout, including those first 24.

| What changed | Quotes | Share |
| --- | ---: | ---: |
| Used as-is | 121 | 72% |
| Only shipping, duty, or tax added | 31 | 18% |
| Product, quantity, or price changed | 17 | 10% |

The expanded check passed with **121 of 169 quotes (72%)** unchanged. As-is means nobody changed the quote. I can’t tell from that whether a rep sent it. The difference from the pilot doesn’t establish an improvement.

## Decisions and lessons

- **AI plans, code writes.** I gave the planner read-only access and put code checks in front of a fixed chain of MCP writes. That made the write path deterministic and gave me control over what gets written and when, so I could work within the MCP server’s write timing constraints. In the prototype, the model picked price breaks and n8n did the math. Moving pricing into Portal+ removed the risk of transcribing price breaks and kept pricing in one system.
- **The @mention is the approval.** I use the rep's request as approval to create the quote. The rep still reviews it before sending.
- **Check the final price.** Several designs of one product were priced as one design, which produced a quote that was too low even though the plan was correct. I fixed it, added a regression case, and added a check that reads back actual prices.
- **Turn pilot bugs into regression cases that day.** Multi-line comments broke a database query, and trimming an email cut an emoji in half and stopped a run. Real inputs exposed both bugs.

## Still open

- Fix two cases where the agent quoted too low in the final check. One involved gift boxes and the other involved a different header card for each design.
- Attach the Portal+ PDF to a Front draft. Reps do this by hand today.
- Shipping is the biggest gap. The agent can’t price it yet. I plan to add shipping estimates and special account pricing once MCP supports them.
- Automate tracking of whether each quote was used, edited, or replaced.

## Role in the AI-Native Sales Email System

Quote Agent is the quoting job in my broader [AI-Native Sales Email System](../ai-native-email-system/README.md). Tier 1, rep-triggered quoting, is live. Tier 2, system-triggered quoting, and Tier 3, bounded autonomy, are still planned. Today only a rep can start a quote.

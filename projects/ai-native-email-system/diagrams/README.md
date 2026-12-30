# Diagrams

## Target workflow

The [target workflow animation](sales-email-quote-loop-v4.gif) follows a synthetic customer request for revised artwork and pricing through routing, tool calls, and rep review. It then shows how the customer’s order could inform what the system recommends on the next similar quote. [Editable Python source](sales-email-flow-dark.py)

## Historical designs

- [v2 architecture, December 5, 2026](ai-native-sales-email-system-v2.png) shows the shift to job-based routing and a single Reply Agent with tools. The deployment labels and tool list reflect the design on that date.
- [Earlier multi-agent proposal](multi-agent-architecture-proposal.png) shows my original plan for an orchestrator to split the work among specialized agents. I later moved to a single agent loop.

## Implementation status as of December 29, 2026

| Component | Status |
| --- | --- |
| Sales Inbox Router | Live. Applies the advisory “Can wait” tag in Front and logs routing recommendations. |
| Quote Agent | Live for all sales reps through a Front @mention. Passed its [expanded rollout check](../../quote-agent/README.md#results-and-evidence). |
| Reply Agent | Met the offline threshold for silent testing. Still switched off. |
| Order status | Built and tested offline. The read-only lookup is off with the Reply Agent. |
| Agent knowledge base | Reads approved Markdown topics directly from GitHub in offline tests. |
| Outcome-based learning | Proposed through the sales work ledger. No rollout is scheduled. |

In offline tests, the Reply Agent has read-only access to contacts, users, companies, and order status in Portal+. The project lookup, design request, and agent-triggered quote shown in the animation are outside that setup.

[Current system architecture](../system/architecture.md) · [Sales work ledger vision](../system/sales-work-ledger-vision.md) · [Back to the case study](../README.md)

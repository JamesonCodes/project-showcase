# Diagrams

## Target workflow

The [target workflow animation](sales-email-quote-loop-v4.gif) follows a synthetic customer request for revised artwork and pricing. It shows how the Reply Agent could call multiple tools and prepare one draft for a rep to review. The proposed learning loop would use the customer’s order to guide recommendations on similar quotes. [Editable Python source](sales-email-flow-dark.py)

## Historical designs

- [v2 architecture, December 5, 2026](ai-native-sales-email-system-v2.png) shows the shift from specialized agents to a single Reply Agent that identifies jobs and calls tools. The deployment labels and tool list reflect the design on that date.
- [Earlier multi-agent proposal](multi-agent-architecture-proposal.png) shows my original plan for an orchestrator to distribute work across specialized agents.

## Implementation status as of December 29, 2026

| Component | Status |
| --- | --- |
| Sales Inbox Router | Live. Applies the advisory “Can wait” tag in Front and logs routing recommendations. |
| Quote Agent | Live for all sales reps through a Front @mention. Passed its [expanded rollout check](../../quote-agent/README.md#results-and-evidence). |
| [Reply Agent](../evaluations/reply-agent/reply-agent-2026-12-29.md) | Met the offline threshold for silent testing on everyday emails and order status questions. Still switched off. |
| Order status | Read-only lookup built and tested offline. Connected to the Reply Agent and unavailable in production. |
| [Agent knowledge base](../system/agent-knowledge.md) | The Reply Agent reads approved Markdown topics directly from GitHub in offline tests, with a backup copy available. |
| Outcome-based learning | Proposed through the sales work ledger. No rollout is scheduled. |

In offline tests, the Reply Agent has read-only access to contacts, users, companies, and order status in Portal+. The animation also shows the Reply Agent looking up a project, submitting a design request, and calling Quote Agent directly. None of those three capabilities is currently enabled for the Reply Agent.

[Current system architecture](../system/architecture.md) · [Sales work ledger vision](../system/sales-work-ledger-vision.md) · [Back to the case study](../README.md)

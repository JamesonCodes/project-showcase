# Diagrams

## Designs

- [Target workflow animation](sales-email-quote-loop-v4.gif) follows a synthetic email through a Portal+ lookup, a design request, pricing, rep review, and the proposed learning loop. [Editable Python source](sales-email-flow-dark.py)
- [v2 architecture, December 5, 2026](ai-native-sales-email-system-v2.png) shows the job-based router and single Reply Agent design at that point in development.
- [Earlier multi-agent proposal](multi-agent-architecture-proposal.png) shows the original plan for the router to choose among specialized agents. I moved from that proposal to a single Reply Agent loop.

## What’s live as of December 28, 2026

The router applies the advisory “Can wait” tag in Front and logs who it recommends should handle each email. All sales reps can trigger Quote Agent with an @mention. It passed its [final rollout check](../../quote-agent/README.md#results-and-evidence).

The animation shows the target workflow. The Reply Agent met the offline threshold for silent testing and remains switched off. Its tested setup includes the knowledge base and read-only Portal+ lookups for contacts, users, and companies. The project lookup shown in the animation is outside that setup. [Current system architecture](../system/architecture.md)

[Back to the case study](../README.md)

# Diagrams

## Designs

- [Target workflow animation](sales-email-quote-loop-v3.gif) follows a synthetic email through a Portal+ lookup, a design request, pricing, rep review, and the proposed learning loop. [Editable Python source](sales-email-flow-dark.py)
- [v2 architecture, December 5, 2026](ai-native-sales-email-system-v2.png) shows the job-based router and single Reply Agent design at that point in development.
- [Earlier multi-agent proposal](multi-agent-architecture-proposal.png) shows the original plan for the router to choose among specialized agents. I moved from that proposal to a single Reply Agent loop.

## What’s live as of December 26, 2026

The live router applies the advisory “Can wait” tag in Front and logs who it recommends should handle each email. Reps can trigger quoting with an @mention. The Reply Agent was tested offline and is switched off. Find Similar Replies is off for drafting, and the job catalog now has 195 jobs. [Current system architecture](../system/architecture.md)

[Back to the case study](../README.md)

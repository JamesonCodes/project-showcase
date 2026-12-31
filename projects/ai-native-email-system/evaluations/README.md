# Evaluations

## Reply Agent

- [December 30 job tagging and judge evaluation](reply-agent/reply-agent-2026-12-30.md) explains how I tested the tags and scoring, why I changed the rollout criteria, and what remains before silent testing.
- [December 29 order status evaluation](reply-agent/reply-agent-2026-12-29.md) examines how order lookup performed, what the tests revealed about sender verification and historical data, and why the results cleared my offline threshold for silent testing.
- [December 28 offline draft evaluation](reply-agent/reply-agent-2026-12-28.md) shows how expanding the knowledge base improved fact-dependent replies and how topic lookup reduced drafting costs while maintaining quality.
- [December 23 offline draft evaluation](reply-agent/reply-agent-2026-12-23.md) explains why I switched off past-reply search and how separating simple replies from fact-dependent replies revealed gaps in the agent’s knowledge.

## Router

- [December 4–26 production routing](router/router-production-2026-12-26.md) shows how often the router recommended a rep in production and why rush requests became the first rule I wanted to revisit.
- [December 4 holdout and tagging check](router/router-v2-jobs-2026-12-04.md) compares routing decisions between v1.9.1 and v2 on fresh emails and separately evaluates the advisory “Can wait” tag.
- [Logo-color routing replay](router/router-historical-replay.md) shows why the router detected a customer complaint but marked it as needing no action, and how I changed the routing rule.

### Archived tagging and intent tests

- [December 1 intent and routing review](router/archive/early-tagging-and-intent-tests.md#december-1-intent-and-routing-review) covers the 119-email review and the decision to freeze intent labels.
- [November 10 tagging follow-up](router/archive/can-wait-reevaluation-2026-11-10.md) explains why I revisited the original tagging results and what changed in v1.9.
- [November 6 tagging gate](router/archive/early-tagging-and-intent-tests.md#gate-1-advisory-can-wait-tagging) records the original sample and miss rate.
- [Exploratory intent and routing review](router/archive/early-tagging-and-intent-tests.md#exploratory-intent-and-routing-review) covers the 50-message review and what changed across versions.

[Back to the case study](../README.md)

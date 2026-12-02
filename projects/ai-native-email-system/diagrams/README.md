# Diagrams

As of December 1, 2026, the router is live on v1.9.1 and all agent switches are off. The dashed lines show the planned agent and task handoffs.

```mermaid
flowchart LR
    Mail[Front email] --> Intake[n8n capture and enrichment]
    Intake --> Router[Sales Inbox Router]
    Router --> Logs[Routing and decision logs]
    Router --> Tag[Advisory Can wait tag]
    Router -.-> Review[Person handles the request]
    Router -.-> Reply[Reply Agent in shadow]
    Reply -.-> Draft[Front draft and internal note]
    Reply -.-> Quote[Build Quote workflow]
    Rep[Rep @mention] -.-> Quote
```

[Earlier architecture sketch](ai-native-sales-email-system.png) shows the original pipeline and the agent design I was considering before the November 24 decision.

[Previously published system diagram](https://github.com/user-attachments/assets/6de50395-1fc5-413b-839f-64f03948b13d)

[Back to case study](../README.md)

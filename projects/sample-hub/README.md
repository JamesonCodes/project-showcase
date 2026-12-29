# Sample Hub

I built Sample Hub to help Sock Club’s sales reps turn customer emails into sample requests in HubSpot. Reps review the details before submitting each request.

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status | Deployed and used daily by the team |
| My role | Owned the project from inception to launch, with AI assistance for implementation and maintenance |
| Timeline | One week from idea to launch on January 5, 2026 |
| Tools | Next.js App Router, React, TypeScript, Front Plugin SDK and Core API, HubSpot API, OpenAI API, Git, GitHub, Vercel |

## Why I built it

We send prospects and customers a hand-picked selection of socks so they can see and feel the quality for themselves.

When someone asked for samples, a teammate had to leave the conversation in Front, our shared inbox, and open HubSpot. They’d create a record with the recipient’s details, shipping instructions, and sock selection so another team could prepare and send the samples.

The customer had often already told us who should receive the socks and where to send them. I wanted reps to be able to use those details right in the conversation.

## My contribution

I took Sample Hub from the initial idea through deployment. I researched the workflow, worked with teammates to define the requirements, and built the Front sidebar and HubSpot integration. I decided which sample options to offer and mapped the form fields and product selections to HubSpot.

I tested the plugin and deployed it to Vercel. After launch, I maintained the product selections and manually verified that a new option worked before releasing it.

I used Codex during development and maintenance to inspect the form and submission logic, update mappings, run build checks, commit changes, and publish updates.

## From customer emails to sample requests

Suppose a customer asks us to ship samples to a colleague. The address in their email signature might belong to a different office. Which address should go on the request?

I built Smart-fill to give priority to the recipient and shipping instructions in the message over details in signatures and footers. It fills in editable fields. The rep checks the address, chooses what to send, and submits the request. They can also skip Smart-fill and enter everything manually.

## Demo

Watch Smart-fill populate the form alongside the customer’s email, then follow the rep as they choose a sample pack and set shipping options.

https://github.com/user-attachments/assets/0ba51a46-5c15-485b-acac-8deba9de258b

*The recording doesn’t document whether the example is real, sanitized, or synthetic.*

## How it works

```mermaid
flowchart TD
    A[Customer email in Front] --> B[Open Sample Hub]
    B --> C[Use Smart-fill]
    B --> D[Enter details manually]
    C -->|Extraction fails| D
    C -->|Fields filled| E[Rep reviews details and selects samples]
    D --> E
    E --> F[Rep submits the request]
    F --> G{HubSpot contact found by email?}
    G -->|No| H[Block submission]
    G -->|Yes| I[Create sample record in HubSpot]
    I --> J[Confirm creation in Front]
    I --> K[Fulfillment team prepares and sends samples]
```

### Identify the conversation

One Next.js project contains the sidebar and server API routes. The sidebar runs in an iframe in Front and uses the Front Plugin SDK to follow conversation updates. A rep must select exactly one conversation to submit a request.

### Prepare the request

Smart-fill uses the OpenAI API to extract structured fields from message text. In advanced options, a rep can specify a message ID. If Sample Hub can’t use that message, it falls back to the latest eligible one and tells the rep. If extraction fails, the rep can still fill out the form manually.

Standard packs come with preset quantities. For a custom selection, the form calculates the total from the individual item counts. The rep can correct any field and set shipping options before submitting.

### Create the HubSpot record

When the rep submits, the server looks up an existing HubSpot contact by email. If there’s no match, submission stops until the contact exists. Sample Hub doesn’t create contacts or edit existing sample records.

The server builds the request payload by mapping fields and product options to HubSpot values, omitting empty values, generating an order number, and adding shipping notes. It links the new record to the contact and includes the Front conversation ID.

### Confirm the request and handle failures

The rep gets an on-screen confirmation when HubSpot creates the record. If the Front SDK supports it, Sample Hub also tries to post a comment with the HubSpot record ID. If that comment fails, the app logs the failure and leaves the record intact. The fulfillment team takes it from there.

The app handles missing fields, invalid conversation context, missing contacts, and upstream API failures. An optional debug panel shows the current context and operation logs.

### Authentication and access

Credentials stay on the server. Cookie authentication was difficult inside Front’s iframe, so both API routes check the conversation and teammate identifiers through the Front Core API.

## Results and evidence

### How much did the team use it?

From January 5 through October 14, 2026, teammates created **more than 2,600 sample records** through Sample Hub. That accounted for **approximately 54% of all sample submissions** in our internal HubSpot dashboard. The count covers requests submitted, not confirmed shipments.

### What changed for the team?

I saw fewer handoffs because teammates could complete requests inside Front without switching to HubSpot. I didn’t measure time savings.

### What happened after the request?

Linking each sample record to a contact made it easier to follow a request through to a deal and its outcome in our HubSpot dashboard.

The workflow and reporting improvements are qualitative observations with no recorded measurement period. Better visibility into deal outcomes doesn’t establish whether Sample Hub changed conversion rates.

## What I learned

- **Build where the work happens.** A sidebar let reps keep the customer’s instructions in view while completing the request.
- **Give the rep the final decision.** I kept extraction, review, and submission separate so I could automate more later if needed. For now, Smart-fill drafts the details and the rep decides what to send and explicitly submits the request.
- **Keep the request tied to the recipient.** Requiring an existing HubSpot contact can slow a rep down when a contact is missing. It also keeps the request connected to the right customer.
- **Separate product labels from system values.** Keeping the HubSpot mappings in one place made it easier to add product options without changing submission logic throughout the app.
- **Design for what you’ll want to learn later.** My immediate goal was to make samples easier to request. How we recorded each request also shaped what we could learn about the deals that followed.

## Supporting materials

- [Videos and hosted demos](videos/README.md)
- [Portal+ Assist](../portal-plus-assist/README.md) brings design requests into Front.
- [AI-Native Sales Email System](../ai-native-email-system/README.md) explores how to identify and handle multiple jobs in one customer email.

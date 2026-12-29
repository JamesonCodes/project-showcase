# Portal+ Assist

![Portal+ Assist cover (illustrative artwork, not a product screenshot)](cover.jpg)

I built Portal+ Assist so Sock Club’s sales team could look up customer projects and submit design requests without leaving their inbox.

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status | In production for internal use |
| My role | Product planning, plugin implementation, deployment, and maintenance |
| Timeline | I started building the plugin part-time in June 2026 and deployed it to production on August 1, 2026. |
| Tools | Next.js, React, TypeScript, Tailwind, Supabase Postgres, Vercel, Front Plugin SDK, Vercel AI SDK, AI Gateway, PostHog |

## Why I built it

When a customer asks for a new design or a revision, the rep usually has the instructions and artwork right there in the email thread.

Our sales and sales support teams handle those conversations in Front, our shared inbox. To get work to a designer, a rep had to switch to Portal+, our internal order system, find the right customer and project, and copy details from the emails and attachments into a task.

I wanted reps to be able to create that task with the conversation still in front of them. I built a sidebar in Front that brings up the customer’s projects and existing requests.

## My contribution

I took the plugin from planning through deployment and maintenance. I worked with Ross Gayler to define the new Portal+ API endpoints, OAuth scopes, and authentication the plugin needed. Once our internal development team made the first endpoints available, I could finish the integration.

I wrote the Portal+ API reference and documented the authentication strategy and analytics plan. I also mapped out how the plugin would handle large uploads and how Classify would draft design briefs.

I built the sidebar, server routes, OAuth integration, database schema, and Classify pipeline. I also set up continuous integration and deployment to Vercel.

I used Claude Code and AI-assisted code review with reference docs for the Portal+ API and our design system. I verified features against a live Portal+ environment before merging. After launch, I shipped fixes based on teammate reports, including improvements to client renaming and upload error messages suggested by sales support.

## From faster requests to clearer design briefs

A rep could submit a request quickly and still leave the designer guessing. Did the customer want an exact recreation of the artwork, a particular concept, or room for the designer to explore?

The team estimated that **about one in five requests** needed a second full design cycle before the customer saw something usable. I wanted to find out whether clearer instructions up front could reduce that rework.

I worked with Rachal Berry, our Director of Creative Operations, to define what an ideal brief should tell a designer. I built Classify to draft that brief from the customer’s emails and artwork. The rep reviews the draft, adds the details only Sales can provide, and submits the task.

## Demo

### New Design Request

Watch the rep add artwork and edit the design brief in the sidebar alongside the customer’s email.

https://github.com/user-attachments/assets/be65b427-5c96-40e9-89a3-b8873b3522af

### Design Revision Request

For a revision, the rep picks the design and version from a grid of previews and describes what needs to change.

https://github.com/user-attachments/assets/85fd1569-0e7e-4d00-9fb3-3b543f4e9d0c

*The recordings don’t document whether the examples are real, sanitized, or synthetic.*

## How it works

```mermaid
flowchart LR
  A[Customer email in Front] --> B[Portal+ Assist sidebar]
  B -->|lookup, task creation| C[Portal+ Assist server on Vercel]
  C -->|OAuth-scoped API calls| D[Portal+]
  C -->|thread text + artwork| E[AI model via AI Gateway]
  C --- F[(Encrypted credentials in Postgres)]
  D --> G[Design team works the task]
```

### Find the customer and project

The sidebar filters out internal and CRM addresses when identifying the customer in the thread. Each project card shows the deal stage, assigned designer, and existing design requests.

### Prepare the task

The rep can request a new design, a revision, or production files. The fields and available priorities change with the task type. For revisions, a visual picker lets the rep select an existing design and version. The rep can also turn off Portal+’s notification to the client when the task is complete.

### Draft the design brief

For new design requests with uploaded artwork, Classify can read the latest part of the email thread and up to six files. The server converts PDF, Illustrator, and EPS proofs to images before sending them to a vision-capable model through AI Gateway. Classify isn’t available for revisions.

The model drafts a **Design Direction** block with a request type (Recreate Template, Specific Ask, Inspired Direction, or Standard Deck), a short rationale, the use case, and notes on style and logos. The prompt tells the model to use explicit client information and return `n/a` when the direction is ambiguous. The app keeps chassis type, packaging, and sales notes blank for Sales to complete.

### Review and submit

The server checks allowed categories, features, and field limits, then clears invalid fields. A draft can pass those checks and still misinterpret the customer. The rep reviews and edits the brief before clicking **Create task**. For complex exceptions, the rep can still work directly in Portal+.

Changing attachments won’t rerun Classify or warn the rep that the brief may be stale. Running Classify again replaces the generated block and can overwrite edits inside it.

### Secure the integration

Server routes on Vercel call Portal+ through OAuth managed by the app. Portal+ tokens stay encrypted in Postgres. The browser receives a revocable app session. The server checks requests against Front’s plugin secret and the app’s origin. It also redacts Portal+ error logs.

### Test and deploy

As of October 15, 2026, **320 automated tests across 32 files** passed locally. They covered API routes, authentication, the Portal+ integration, and Classify parsing and validation. On each pull request, CI runs tests, linting, type checks, a production build, and a fresh database migration.

## Results and evidence

### Are people using it?

From August 1 through October 16, 2026, PostHog recorded **over 1,500 design tasks** submitted through Portal+ Assist.

### How long does a request take to submit?

| Workflow | Submission time | Source |
| --- | --- | --- |
| Portal+ before launch | About 4 minutes | Manual team time logs |
| Portal+ Assist | About 50 seconds (median) | PostHog |

The two measurements suggest faster submissions, but we collected them differently. The baseline dates weren’t recorded, and the PostHog timing window wasn’t specified. I don’t have documented sample sizes or a matched timing study.

As of October 16, 2026, I projected that faster design-request submissions alone could free up **3–6% of one full-time teammate’s annual capacity** (0.03–0.06 FTE).

### Are clearer briefs reducing rework?

I’m still collecting data on how often a request needs a second full design cycle. The team’s one-in-five estimate has no documented baseline period, and I haven’t established whether Classify has reduced that rate.

As of October 16, 2026, Rachal estimated that reducing rework could free up **168 hours a year**, about **1% of the team’s capacity** across roughly eight designers. That could give Design room for work the team can’t take on today.

The submission and design estimates are separate projections. Neither represents measured savings, and I wouldn’t add them together.

## What I learned

- **Follow the work downstream.** I started by looking at how long it took Sales to submit a request. Working with Design showed me why the quality of that request mattered just as much. I’m still measuring whether clearer briefs reduce rework.
- **Own the authentication lifecycle.** Front’s OAuth relay was unavailable for private plugins, so I managed OAuth in the app. Keeping tokens on the server meant handling refresh, rotation, revocation, and simultaneous refresh attempts. Temporary upstream outages don’t automatically clear stored credentials.
- **Expect models to behave differently.** Changing models exposed inconsistent labels, malformed fields, and incompatible provider schemas. Parsing and validating drafts in the app made the checks less dependent on the provider. Reps can correct mistakes that pass validation.
- **Leave business decisions to the rep.** The customer may never mention chassis type, packaging, or internal sales notes. I left those fields for Sales to complete.
- **Test where the software runs.** Classify worked locally but failed in deployment because the build included duplicate image-library binaries. I had to fix dependency resolution and the production bundler.
- **Make upload limits visible.** Vercel accepts smaller request bodies than Portal+ does. I made the plugin’s 4 MB upload limit explicit so reps know what they can attach.
- **Measure the original workflow before rollout.** The manual time logs gave me a starting point. Next time I’d use the same timing method for both workflows so I could compare them directly.

## Next steps

I plan to support direct-to-storage uploads to address the 4 MB limit. I’d also like to bring more Portal+ workflows into the sidebar. These are still proposals.

- **Prepare quotes.** Reps can already mention the separate [Quote Agent](../quote-agent/README.md) in Front to create quotes in Portal+ through MCP. The sidebar doesn’t generate quotes. My original plan for it depended on a Portal+ API endpoint that was unavailable at the time.
- **Create design decks and carts.** Let reps build either directly in Front.
- **Prepare purchase orders.** Let a rep upload a purchase-order PDF, have AI extract the details into the appropriate fields, and review and correct them before submitting, just as they do with Classify.

## Supporting materials

- [Videos and hosted demos](videos/README.md)
- **Related case study:** [AI-Native Sales Email System](../ai-native-email-system/README.md)

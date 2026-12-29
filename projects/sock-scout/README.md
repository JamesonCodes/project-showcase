# Sock Scout

![Sock Scout dark logo](screenshots/logo-dark.png)

I built Sock Scout to help Sock Club’s design and sales teams search more than 100,000 creative assets using natural language and images.

| Field | Value |
| --- | --- |
| Documentation status | Published |
| Project status | Deployed and used daily by the team |
| My role | Worked with designers and sales reps to define requirements and built the search system |
| Timeline | I built the sales features in two weeks and the design features in a month, both part-time. |
| Tools | Next.js / React, TypeScript, FastAPI, Vercel, Vertex AI, Pinecone, AWS S3, AWS Cognito, HubSpot API, PostHog |

## Why I built it

A sales rep looking for an example to show a customer might already be on the phone with them. Finding one in Dropbox meant guessing a filename, digging through folders, or interrupting a designer who might remember where to look.

Designers had the same problem with their own work. Sometimes they recreated a design because it took too long to find the original. New hires depended on teammates to find even basic brand files.

People could often describe the design they had in mind. I wanted them to be able to search the archive that way.

## My contribution

I worked with designers and sales reps to understand how they looked for past work and what they needed once they found it. I built the ingestion pipeline, search API, web app, and workflow for flagging assets. Baylor Meche and Rachal Berry created the logo.

I used Codex and Claude to research the technologies, learn how they worked, and help write the code. Sock Scout uses Vertex AI to generate embeddings when it indexes files and runs searches.

## From filenames to visual search

We tried Dropbox Dash first. It fell short when designers wanted to find work by concept. A rep might also get a reference image from a customer with no project name or other clues.

I chose Vertex AI because its multimodal embeddings let me compare words and images in the same index. A rep could start with a description, find something close, and use that design to search again. Embedding quality, predictable latency, and cost all factored into the choice.

Building our own search tool meant I also had to get years of artwork into the index, keep the original files secure, and make the whole thing simple enough to use during a call.

## Demo

To find past work for an existing client, start with `Denver airport`. You can also enter a client name or upload a reference image.

![Sock Scout home screen with text and image search](screenshots/home-dark.png)

The results show matching designs, similarity scores, and any flags teammates have added.

![Results for Denver airport with similarity scores and flagged assets](screenshots/results-dark.png)

*The results screen shows 113,125 styles at the time of capture. That count is a historical snapshot.*

Open a design to see the associated HubSpot deal or internal project, download the original Photoshop file (PSD), or explore similar designs.

![Asset detail view with deal links, PSD download, and similar-design controls](screenshots/asset-details-dark.png)

A close match can still have an outdated logo, licensing restrictions, or a pattern that’s difficult to knit. A teammate can flag the file, choose one of four reasons, and leave a note for review.

![Flagging options for artwork rights, knittability, outdated files, and other issues](screenshots/flag-asset-dark.png)

*These original portfolio screenshots illustrate the workflow. I didn’t time this search. The detail and flagging views have the deal name and owner blurred. Capture dates, other edits, and whether the search examples used real or synthetic data are undocumented. [Screenshot notes](screenshots/README.md)*

## How it works

![Sock Scout system architecture](diagrams/architecture.png)

*The diagram and screenshots show different historical archive sizes. [Diagram notes](diagrams/README.md)*

### Index the archive

The pipeline moves files from Dropbox to S3 and prepares PNG previews from PSDs, PNGs, and other exports. It checks Pinecone for existing records before sending previews to Vertex AI for embedding. It then upserts the vectors and metadata, including references to HubSpot deals, into Pinecone.

A batch could run for hours. I added progress tracking to recover from interruptions, skipped corrupt files, and handled PSDs that rendered blank. To stay within model rate limits, I made batch concurrency adjustable and added retries with exponential backoff.

### Search by text or image

The Next.js app sends the query to a FastAPI service running on Vercel’s serverless Python runtime. Vertex AI converts the text or image into a 1,408-dimensional vector. Pinecone uses cosine similarity to rank designs by how closely their vectors match the query.

I chose Pinecone’s serverless index for fast reads, metadata filtering, and bulk upserts without having to manage database servers.

### Connect a design to the original work

The API fills in the metadata for each match so the app can show a preview, quality flags, and links to the relevant deal or project. Cognito authenticates teammates, and the API checks authorization before granting access to original files in S3. I use PostHog to track usage and errors.

## Results and evidence

The team started using Sock Scout without a formal rollout or training. Designers shared positive feedback, and I noticed less repeat design work and fewer interruptions to help teammates find files.

**Usage and performance.** PostHog recorded **1,000+ searches per week** and search latency of **300–600 ms**.

**Time saved.** Based on team feedback comparing Sock Scout with manual searches in Dropbox, I estimated that searches were [about 10× faster](https://jamesoncodes.github.io/articles/semantic-search-engine.html) and that the team spent [about 40% less time looking for hard-to-find assets](https://jamesoncodes.github.io/#featured-project).

**Operating cost.** When I wrote the [original case study](https://jamesoncodes.github.io/articles/semantic-search-engine.html), Sock Scout cost about **$72 per month** to run, with credits covering nearly all Vertex AI costs.

**Measurement limits.** The feedback and workflow changes are qualitative. I didn’t run a formal timing study or document a sample size or measurement period for either estimate. The PostHog figures are historical. I don’t have the exact reporting window, raw counts, or a comparable Dropbox baseline. The latency data doesn’t specify where timing started and stopped or how results were distributed.

## What I learned

- **Start with what people remember.** A client name, a visual idea, or a reference image can each be enough to start a search. Nobody has to go back and tag years of files first.
- **Plan for interrupted runs.** Checking what was already indexed let me pick up a long batch without paying to embed the same files again.
- **Keep the next step close.** A rep might need the deal history while a designer needs the PSD. Putting both on the result page saves each person another search.
- **Leave production decisions to people.** A similarity score can help someone find a design. A designer can flag a pattern that won’t knit well and explain why.
- **Design for adoption.** I wanted a rep to be able to use Sock Scout in the middle of a customer call. Seeing teammates pick it up without training gave me confidence that the interface was simple enough.

## Supporting materials

- [Screenshots](screenshots/README.md)
- [Diagrams](diagrams/README.md)
- [Original portfolio case study](https://jamesoncodes.github.io/articles/semantic-search-engine.html)

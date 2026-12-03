# Account Research Agent

[Portfolio home](../../README.md)

**Who it helps:** a professional, in this case an attorney, building referral relationships with healthcare practices.

**Outcome:** qualified provider briefs and outreach drafts for human review. The local example filters out duplicates, opted-out accounts, and unverified contacts. The attorney decides what to send.

## Background

An attorney looking to establish professional referral relationships with
local healthcare practices needed a way to find suitable practices, understand
their services, and keep track of the next conversation. The workflow was
designed for an attorney doing business development with healthcare providers.

<details>
<summary><strong>Technical detail: source implementation</strong></summary>

## Source implementation

I framed the problem, defined the CRM and workflow requirements, and directed
development of a portable AI skill. The implementation uses workflow files
for setup, public research, qualification, drafting, sent-message sync, reply
triage, follow-ups, reporting, and preparing materials for ethics review.
Google Sheets acts as the CRM and holds the firm profile. Gmail provides draft,
sent, and reply access when connected. Web research supplies sources for
practice details and verified business contacts. A Python build script
produces a Claude upload and a flat ChatGPT Project package.

```mermaid
flowchart LR
    A["Public practice research"] --> B["Verify, qualify, deduplicate"]
    B --> C["Sheets CRM and firm profile"]
    C --> D{"Ethics gate and contact eligible?"}
    D -->|Yes| E["Create draft for attorney review"]
    D -->|Hold| F["Research or ethics review"]
    E --> G["Attorney reviews and sends"]
    G --> H["Sync status, triage replies, plan follow-ups"]
    H --> C
```

The source workflow keeps contact evidence with the account. The firm profile
controls drafting eligibility and cadence. The attorney decides what to send.
The workflow uses verified business contacts, holds opted-out accounts,
restricts mailbox scope, and excludes client and patient data. It prohibits
payment, exclusivity, and promised referrals. These controls are instructions
for the host assistant and depend on its tool permissions and behavior.

</details>

## Local demonstration

```sh
python3 projects/business-development/demo.py
python3 projects/business-development/demo.py --approved
```

[Fixture](accounts.json) · [Implementation](demo.py) · [Expected approved run](example-output.txt)

The demo starts with pre-researched fictional records. It uses reserved
`.example` domains, treats the fixture's contact marker as the evidence input,
and prints one sample draft after fictional approval. Duplicate, suppressed,
and unverified accounts receive no draft. It neither visits the evidence URLs
nor opens a mailbox. Domain matching is an intentionally simple duplicate
check for this fixture.

## Enterprise application and maturity

The same pattern could help a seller prepare account briefs and propose
personalized next touches for an account owner. A deployment would need
approved data sources, system-level permission enforcement, and validation of
the applicable outreach policy. The source skill and packaging are implemented.
Live connector behavior, handoff acceptance, and outreach outcomes were outside
this review.

# Governed Team Knowledge Agent

[Portfolio home](../../README.md)

**Who it helps:** a team that uses AI assistants daily and keeps losing earlier decisions and playbooks.

**Outcome:** assistants find and cite past decisions, and can propose updates, but nothing enters the permanent record until a person approves it.

## Background

A team using several assistants needs a reliable way to find earlier
decisions and playbooks. It also needs a process for letting assistants propose
updates while keeping the permanent record under human control.

<details>
<summary><strong>Technical detail: source implementation</strong></summary>

## Source implementation

I defined the operating model and governance for a shared Notion knowledge
base and versioned GitHub skills. The retrieval workflow opens relevant
records, preserves provenance and uncertainty, and reconciles conflicting
records using decision status and authority. Captures require human approval,
a duplicate check, verification of the Inbox schema, an Inbox write, and
read-back. People review entries and promote them into permanent records.

```mermaid
flowchart LR
    A["People and connected assistants"] --> B["Notion decisions and playbooks"]
    A --> C["Request explicit capture approval"]
    C --> D["Check duplicates and Inbox schema"]
    D --> E["Stage in Inbox and read back"]
    E --> F["Human reviews and promotes"]
    F --> B
    G["GitHub skill source and changelog"] --> H["Validate version and package"]
    H --> A
```

Notion holds shared context. GitHub holds canonical skill instructions and
change history. A Python packager checks each skill's name, description,
semantic version, and matching changelog entry before making an archive.
GitHub Actions runs the packager and uploads the archives on configured
events. This verifies package structure and version consistency. Deployed-copy
parity and runtime behavior require separate checks.

</details>

## Local demonstration

```sh
python3 projects/knowledge-workflows/demo.py
python3 projects/knowledge-workflows/demo.py --approved --db sample-inbox.sqlite
python3 projects/knowledge-workflows/demo.py --approved --db sample-inbox.sqlite
```

[Capture fixture](proposal.json) · [Implementation](demo.py) ·
[Expected approved run](example-output.txt)

Start the two approved runs with a new SQLite file. The first inserts a
fictional proposal and reads it back. The second returns the existing record.
The sample keys on a normalized topic and enforces a local schema. The source
process also searches related records and aliases. The fixture supplies a
playbook excerpt. The demo neither queries Notion nor promotes entries.

## Enterprise application and maturity

The design could support an internal decision registry or support playbook
library used across AI clients. A team rollout would need permission-aware
retrieval, identity controls, a steward for promotion, and deployment
verification. The skill, repository packaging, and human review process are
defined. The local sample verifies its own capture behavior.

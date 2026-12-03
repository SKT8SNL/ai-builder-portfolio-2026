# Recording Extraction Pipeline

[Portfolio home](../../README.md)

**Who it helps:** an enablement or operations team with hours of recorded training or town halls.

**Outcome:** the passage that matters, extracted with timestamps back to the source so a reviewer can verify it before sharing.

## Background

Long recordings mix the main presentation with announcements, transitions,
and other material. The original pipeline was designed for faith-community recordings.
This case study uses a fictional internal presentation to show how
timestamped extraction can give reviewers a traceable starting point.

<details>
<summary><strong>Technical detail: source implementation</strong></summary>

## Source implementation

The original Python application ingests audio from Google Drive, normalizes
audio, transcribes it through an OpenAI speech-to-text adapter, and forms
overlapping transcript windows. It uses a Claude adapter to label chunks,
merges selected spans, and exports verbatim documents to Google Docs. An
optional manuscript stage creates a separate edited version. SQLite tracks
per-recording progress and failures. The runner supports individual stages
and filtered jobs.

```mermaid
flowchart LR
    A["Drive audio"] --> B["Normalize and transcribe"]
    B --> C["Build overlapping windows"]
    C --> D["Label with model"]
    D --> E["Merge selected timestamp spans"]
    E --> F["Export verbatim document"]
    F --> G["Optional edited manuscript"]
    H["SQLite job status"] -.-> B
    H -.-> F
```

My contribution is presented at the workflow-design and AI-assisted build
level. Stage boundaries and timestamped intermediate records make the
application easier to inspect or restart. A reviewer should compare marked
spans and any edited manuscript against the underlying recording before
sharing it. An organizational deployment would need recording consent,
approved data handling and retention, and access controls.

</details>

## Local demonstration

```sh
python3 projects/document-intelligence/demo.py
```

[Fictional transcript and labels](transcript.json) · [Implementation](demo.py) ·
[Expected run](example-output.txt)

The demo uses prepared labels. It keeps an uncertain transition next to
positively labeled material, merges overlapping spans from **10s to 45s**,
and avoids repeating transcript segments from the overlap. The surrounding
event material stays out. The sample skips audio ingest, model inference,
manuscript editing, and document export.

## Enterprise application and maturity

The pipeline design could help enablement and operations teams extract
reviewable material from approved training recordings or town halls. The
source contains a multi-stage application with persisted job state. This
portfolio verifies the synthetic extraction and reviews the surrounding
source stages. It establishes neither model accuracy nor production usage.

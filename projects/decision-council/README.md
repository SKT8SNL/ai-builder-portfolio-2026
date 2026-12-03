# AI Decision Review

[Portfolio home](../../README.md)

**Who it helps:** a leader deciding on an AI contract, pilot, or build-versus-buy choice.

**Outcome:** a side-by-side view of options, which claims are verified and which are assumed, and the strongest objection, before anyone commits. Missing evidence blocks a "ready" verdict.

## Background

A decision owner weighing a consequential commitment needs an explicit
comparison of choices, a way to check material claims, and a record of the
strongest objection to the recommendation.

<details>
<summary><strong>Technical detail: source implementation</strong></summary>

## Source implementation

I specified a portable advisory workflow with Standard and Executive depths.
Standard frames the decision, gathers five advisory perspectives, verifies
material claims, and runs three critique passes. Executive can be selected
explicitly or triggered by material commitment, downside, or uncertainty.
It adds specialist input and deeper challenge, including scenarios,
sensitivities where meaningful, and staged commitments.

```mermaid
flowchart LR
    A["Human frames a decision"] --> B["Neutral brief and advisory passes"]
    B --> C["Verify material claims"]
    C --> D["Critical review and dissent"]
    D --> E{"Greater scrutiny warranted?"}
    E -->|Yes| F["Executive specialists and scenario tests"]
    E -->|No| G["Recommendation and readiness"]
    F --> G
    G --> H["Human decision"]
```

The skill runs in a compatible AI host. Separate subagents can receive the
same neutral brief, with initial responses collected independently where the
host supports isolation. In a single conversation, a model simulates the
perspectives and performs structured critique. Cross-model review requires a
distinct underlying model and a manual, authorized packet transfer. Shared
assumptions can persist across all three modes.

The evidence ledger records what was verified, supplied by a user, assumed,
disputed, or still unknown. The final output preserves material dissent and
states readiness separately from confidence. It conveys advice. A person
retains authority over implementation, disclosure, and knowledge capture.

</details>

## Local demonstration

```sh
python3 projects/decision-council/demo.py
```

[Scenario and scripted perspectives](case.json) · [Implementation](demo.py) ·
[Expected run](example-output.txt)

The sample concerns a fictional support automation contract. It reads prepared
advisory perspectives and dissent, evaluates fixture-based escalation flags,
and holds the commitment when a decisive claim lacks verification. It uses no
models or agents. It illustrates selected workflow decisions. For the full protocol, see
the source implementation overview above.

## Enterprise application and maturity

The design could structure a software procurement, AI adoption pilot, or
build-versus-buy decision. The portable operating specification and manual
behavioral test plan are implemented. The plan covers false premises,
missing evidence, dissent, privacy, and execution-mode disclosure. Comparative
decision quality and host behavior remain unverified. The design's inspirations
are listed in the [provenance notes](../../PROVENANCE.md).

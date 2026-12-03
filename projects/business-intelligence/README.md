# Operating Review Agent

[Portfolio home](../../README.md)

**Who it helps:** a finance or operations lead who runs a recurring budget review.

**Outcome:** a reconciled readout that separates posted, pending, and transfer activity, marks the close provisional when data is late, and shows a proposed next action with an owner and due date.

## Background

A recurring financial review should give its audience an accurate view of
the period, explain what remains uncertain, and record decisions with an owner
and review date. This case study applies the design of a personal finance review
skill to a fictional operating budget.

<details>
<summary><strong>Technical detail: source implementation</strong></summary>

## Source implementation

I set requirements for a twice-monthly review, including a data method, deck
specification, numeric and visual QA, and decision carry-forward. The source
workflow reads connected financial data via Monarch Money and retrieves prior
state from Drive. It normalizes dates and posted status, separates transfers
from spending, reconciles debt and expenses, and flags stale or incomplete
data. It calls for arithmetic checks in code and inspection of the exported
PDF before delivery.

```mermaid
flowchart LR
    A["Read-only financial data"] --> C["Normalize and reconcile"]
    B["Versioned rules and decisions"] --> C
    C --> D["Validate math, freshness, and completeness"]
    D --> E["Executive presentation with data status"]
    E --> F["Human reviews and confirms decisions"]
    F --> G["Version state for the next review"]
    G --> B
```

In the source specification, the month-end close and midmonth check-in have
different templates. A close with missing data remains provisional and can
be rerun as a new version. The source calls for PowerPoint and PDF, versioned
Drive state, and an optional Gmail draft under specified delivery gates.
Financial access is read-only and the person owns decisions and delivery.

</details>

## Local demonstration

```sh
python3 projects/business-intelligence/demo.py
python3 projects/business-intelligence/demo.py --format html > operating-review.html
```

[Fictional ledger and budget](period.json) · [Implementation](demo.py) ·
[Expected run](example-output.txt)

Open the generated HTML file in a browser for a three-section presentation
with print styling. The ledger example shows **$15,300.00** in posted spend
against a **$17,000.00** plan, with **$1,800.00** pending. The ledger lags the
report date, so the review shows **Provisional**. A refund offsets its
category, a transfer is excluded, and a pending item remains separate.
The decision line includes a proposed action, owner, due date, and evidence
to check.

## Enterprise application and maturity

The design could support a department operating review or a recurring
budget-variance meeting. In a company setting, a read-only ledger or warehouse
view and approved policy for material close exceptions would support the
same pattern. The source is a documented agent workflow. The portfolio
sample implements a narrow ledger model and printable HTML output. It uses
no real balances, finance connectors, email delivery, or state updates.

"""Reconcile a synthetic operating ledger and generate an executive readout."""

import argparse
import json
from datetime import date
from decimal import Decimal
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent


def reconcile(case):
    as_of = date.fromisoformat(case["as_of"])
    through = date.fromisoformat(case["ledger_through"])
    if through > as_of:
        raise ValueError("Ledger coverage cannot extend past the report date")

    budget = case["operating_budget_cents"]
    if not budget or any(type(cents) is not int or cents < 0 for cents in budget.values()):
        raise ValueError("Expected nonnegative integer budgets in cents")
    actual = dict.fromkeys(budget, 0)
    pending = 0
    excluded_transfers = 0
    seen = set()

    for entry in case["entries"]:
        if entry["id"] in seen:
            raise ValueError(f"Duplicate transaction: {entry['id']}")
        seen.add(entry["id"])
        posted_on = date.fromisoformat(entry["date"])
        if not as_of.replace(day=1) <= posted_on <= through:
            raise ValueError("An entry lies outside the covered period")
        if entry["status"] not in {"posted", "pending"}:
            raise ValueError("Unknown transaction status")
        if entry["kind"] not in {"expense", "refund", "transfer"}:
            raise ValueError("Unknown transaction kind")
        amount = entry["cents"]
        if type(amount) is not int or amount <= 0:
            raise ValueError("Expected positive integer transaction amounts in cents")
        if entry["kind"] == "transfer":
            excluded_transfers += 1
            continue
        if entry["category"] not in actual:
            raise ValueError("Missing budget category")
        signed_amount = amount if entry["kind"] == "expense" else -amount
        if entry["status"] == "pending":
            pending += signed_amount
        else:
            actual[entry["category"]] += signed_amount

    rows = [(category, actual[category], plan, actual[category] - plan)
            for category, plan in budget.items()]
    reasons = []
    if through < as_of:
        reasons.append(f"Ledger coverage ends {through}")
    if any(entry["status"] == "pending" for entry in case["entries"]):
        reasons.append(f"Pending activity exists (net {money(pending)})")
    return rows, pending, excluded_transfers, reasons


def money(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}${Decimal(abs(cents)) / 100:,.2f}"


def report(case, result):
    rows, pending, transfers, reasons = result
    actual = sum(row[1] for row in rows)
    budget = sum(row[2] for row in rows)
    decision = case["decision"]
    status = "Provisional" if reasons else "Complete through report date"
    detail = ". ".join(reasons) or "Ledger coverage and posting checks passed"
    lines = [
        f"SYNTHETIC BUSINESS DATA | {case['as_of']} | {status}",
        detail + ".",
        f"Posted spend {money(actual)} | Budget {money(budget)} | Variance {money(actual - budget)}",
        f"Pending net {money(pending)} | Transfers excluded {transfers}",
        "Category | Posted | Budget | Variance",
    ]
    for category, posted, plan, variance in rows:
        lines.append(f"{category} | {money(posted)} | {money(plan)} | {money(variance)}")
    lines.extend([
        f"Decision status: {decision['state']}",
        f"{decision['owner']} by {decision['due']}: {decision['action']}",
        f"Evidence to check: {decision['evidence']}",
    ])
    return "\n".join(lines)


def presentation(case, result):
    rows, pending, transfers, reasons = result
    actual, budget = sum(row[1] for row in rows), sum(row[2] for row in rows)
    status = "Provisional" if reasons else "Complete through report date"
    detail = ". ".join(reasons) or "Ledger coverage and posting checks passed"
    decision = case["decision"]
    table_rows = "\n".join(
        f"<tr><th scope='row'>{escape(category)}</th><td>{money(posted)}</td>"
        f"<td>{money(plan)}</td><td>{money(variance)}</td></tr>"
        for category, posted, plan, variance in rows
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Synthetic operating review</title>
<style>
:root {{ color-scheme: light; font-family: system-ui, sans-serif; color: #162e2d; background: #f3f6f1; }}
body {{ margin: 0; padding: 2rem 1rem; }}
main {{ max-width: 62rem; margin: auto; }}
section {{ background: #fff; border-top: .35rem solid #267367; padding: clamp(1.3rem, 5vw, 3rem);
           margin: 0 0 1.25rem; border-radius: .25rem; }}
p {{ line-height: 1.55; }}
h1, h2 {{ margin: .4em 0; }}
h1 {{ font-size: clamp(2rem, 6vw, 3.8rem); line-height: 1.04; letter-spacing: -.04em; }}
.meta {{ color: #415e57; font-size: .9rem; letter-spacing: .035em; }}
dl {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr)); gap: 1rem; }}
dt {{ font-size: .9rem; color: #415e57; }}
dd {{ margin: .25rem 0 0; font-weight: 700; font-size: 1.5rem; }}
table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
th, td {{ padding: .6rem .25rem; border-bottom: 1px solid #c9d9d4; text-align: right; }}
th:first-child {{ text-align: left; }}
.table-wrap {{ overflow-x: auto; }}
@media print {{
  @page {{ size: landscape; margin: 14mm; }}
  body, section {{ background: white; padding: .5rem; }}
  section {{ break-after: page; }}
  section:last-child {{ break-after: auto; }}
}}
</style>
</head>
<body><main>
<section>
<p class="meta">SYNTHETIC BUSINESS DATA · {escape(case['as_of'])} · {status}</p>
<h1>Operating review</h1>
<p>{escape(detail)}.</p>
<dl>
<div><dt>Posted spend</dt><dd>{money(actual)}</dd></div>
<div><dt>Budget</dt><dd>{money(budget)}</dd></div>
<div><dt>Variance</dt><dd>{money(actual - budget)}</dd></div>
</dl>
</section>
<section>
<h2>Spend by category</h2>
<div class="table-wrap">
<table>
<thead><tr><th scope="col">Category</th><th scope="col">Posted</th>
<th scope="col">Budget</th><th scope="col">Variance</th></tr></thead>
<tbody>{table_rows}</tbody>
</table></div>
<p>Positive variance means over budget. Pending net is {money(pending)}.
Internal transfers excluded from spend: {transfers}.</p>
</section>
<section>
<h2>Decision for the finance lead</h2>
<p>{escape(decision['action'])}</p>
<p><strong>{escape(decision['state'])}</strong> · {escape(decision['owner'])}
 · Due {escape(decision['due'])}</p>
<p>Evidence to check: {escape(decision['evidence'])}</p>
</section>
</main></body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=["text", "html"], default="text")
    args = parser.parse_args()
    case = json.loads((HERE / "period.json").read_text(encoding="utf-8"))
    result = reconcile(case)
    render = presentation if args.format == "html" else report
    print(render(case, result))


if __name__ == "__main__":
    main()

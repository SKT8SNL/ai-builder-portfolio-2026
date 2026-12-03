"""Replay a fictional, simulated decision review and calculate readiness gates."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def assess(case):
    triggers = [label for label, applies in case["escalation"].items() if applies]
    depth = "Executive" if triggers else "Standard"
    blockers = [
        item["claim"]
        for item in case["evidence"]
        if item["decisive"] and item["status"] != "verified in fixture"
    ]
    readiness = "Further investigation required" if blockers else "Ready for human review"
    return depth, triggers, blockers, readiness


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    case = json.loads((HERE / "case.json").read_text(encoding="utf-8"))
    depth, triggers, blockers, readiness = assess(case)
    print("SYNTHETIC COUNCIL | Scripted perspectives and critique")
    print(f"Decision: {case['decision']}")
    print(f"Review depth indicated: {depth}")
    print(f"Escalation reasons: {', '.join(triggers) or 'none'}")
    print("Advisory perspectives")
    for perspective, view in case["advisors"].items():
        print(f"- {perspective}: {view}")
    print("Evidence ledger")
    for item in case["evidence"]:
        print(f"- {item['status']}: {item['claim']} ({item['basis']})")
    print(f"Strongest dissent: {case['dissent']}")
    for blocker in blockers:
        print(f"Open gate: {blocker}")
    print(f"Readiness: {readiness}")
    print(f"Suggested next action: {case['next_action']}")
    print("Decision authority: Human owner. No decision has been recorded.")


if __name__ == "__main__":
    main()

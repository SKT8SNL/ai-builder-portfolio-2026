"""Stage fictional, local-only outreach drafts from researched account records."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent


def account_identity(account):
    domain = urlsplit(account["evidence"]).hostname
    return domain or account["name"].casefold()


def stage_accounts(accounts, approved):
    suppressed = {account_identity(account) for account in accounts if account["opted_out"]}
    seen = set()
    staged = []
    for account in accounts:
        evidence = urlsplit(account["evidence"])
        domain = evidence.hostname or ""
        email = account["email"]
        identity = account_identity(account)
        review_state = "research"
        draft = None

        if identity in suppressed:
            review_state = "suppressed"
        elif identity in seen:
            review_state = "duplicate"
        elif (
            evidence.scheme == "https"
            and domain.endswith(".example")
            and email.count("@") == 1
            and email.rsplit("@", 1)[1] == domain
            and account["verified_contact"]
            and account["fit"]
        ):
            review_state = "approval required"
            if approved:
                review_state = "draft for human review"
                draft = (
                    f"To: {email}\nSubject: Introduction to {account['name']}\n\n"
                    f"Hello, I noticed your practice highlights {account['service']}. "
                    "Would you be open to a short introductory conversation about "
                    "how our teams coordinate professional referrals?\n\n"
                    "Sample firm | Fictional mailing address\n"
                    "If you prefer to hear nothing further, please let us know."
                )
        seen.add(identity)
        staged.append((account["name"], account["evidence"], review_state, draft))
    return staged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved", action="store_true", help="Set the fictional review flag")
    args = parser.parse_args()
    accounts = json.loads((HERE / "accounts.json").read_text(encoding="utf-8"))
    print("SYNTHETIC OUTREACH | Local preview")
    for name, evidence, state, draft in stage_accounts(accounts, args.approved):
        print(f"{name} | {state} | {evidence}")
        if draft:
            print(draft)


if __name__ == "__main__":
    main()

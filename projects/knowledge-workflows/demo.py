"""Demonstrate approved capture and duplicate detection in a local SQLite inbox."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD_COLUMNS = {"topic", "title", "source", "area", "destination", "status", "summary"}


def create_inbox(db):
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS inbox (
            topic TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            source TEXT NOT NULL CHECK (source IN ('Assistant A', 'Assistant B')),
            area TEXT NOT NULL CHECK (area = 'Operations'),
            destination TEXT NOT NULL CHECK (destination IN ('Decisions', 'Playbooks')),
            status TEXT NOT NULL CHECK (status IN ('Proposed', 'Confirmed')),
            summary TEXT NOT NULL
        )
        """
    )


def submit(db, record, approved):
    if not approved:
        return "awaiting approval", None

    fields = {row[1] for row in db.execute("PRAGMA table_info(inbox)")}
    if fields != RECORD_COLUMNS or record.keys() != RECORD_COLUMNS:
        raise ValueError("Inbox schema does not match the proposed capture")

    topic = " ".join(record["topic"].casefold().split())
    if not topic:
        raise ValueError("Topic is required")
    values = {**record, "topic": topic}
    with db:
        insertion = db.execute(
            """
            INSERT INTO inbox (topic, title, source, area, destination, status, summary)
            VALUES (:topic, :title, :source, :area, :destination, :status, :summary)
            ON CONFLICT(topic) DO NOTHING
            """,
            values,
        )
        saved = db.execute("SELECT * FROM inbox WHERE topic = ?", (topic,)).fetchone()
    return ("saved and verified" if insertion.rowcount else "existing entry"), dict(saved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved", action="store_true", help="Approve the fictional capture")
    parser.add_argument("--db", default=":memory:", help="Optional local database path")
    args = parser.parse_args()
    example = json.loads((HERE / "proposal.json").read_text(encoding="utf-8"))

    print(f"SYNTHETIC KNOWLEDGE WORKFLOW | {example['retrieved_context']}")
    database = args.db if args.approved else ":memory:"
    with closing(sqlite3.connect(database)) as db:
        db.row_factory = sqlite3.Row
        create_inbox(db)
        status, saved = submit(db, example["capture"], args.approved)
        print(f"Inbox: {status}")
        if saved:
            print(f"{saved['title']} | {saved['status']} | {saved['destination']}")
            print(f"Provenance: {saved['source']}")
            print(saved["summary"])


if __name__ == "__main__":
    main()

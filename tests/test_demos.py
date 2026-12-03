"""Run the documented offline examples and exercise the review boundaries."""

import importlib.util
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"


def load_project(name, fixture):
    folder = PROJECTS / name
    spec = importlib.util.spec_from_file_location(name, folder / "demo.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, json.loads((folder / fixture).read_text(encoding="utf-8"))


def run_demo(project, *args):
    return subprocess.check_output(
        [sys.executable, str(PROJECTS / project / "demo.py"), *args],
        encoding="utf-8",
    )


class DemoTests(unittest.TestCase):
    def test_examples_match_the_documented_commands(self):
        examples = {
            "business-development": ("--approved",),
            "decision-council": (),
            "knowledge-workflows": ("--approved",),
            "business-intelligence": (),
            "document-intelligence": (),
        }
        for project, args in examples.items():
            with self.subTest(project=project):
                recorded = (PROJECTS / project / "example-output.txt").read_text(encoding="utf-8")
                self.assertEqual(run_demo(project, *args), recorded)

    def test_outreach_requires_approval_and_eligibility(self):
        demo, accounts = load_project("business-development", "accounts.json")
        self.assertFalse(any(row[3] for row in demo.stage_accounts(accounts, False)))
        approved = demo.stage_accounts(accounts, True)
        self.assertEqual([row[2] for row in approved],
                         ["draft for human review", "duplicate", "suppressed", "research"])
        self.assertEqual(sum(bool(row[3]) for row in approved), 1)
        self.assertIn("return-to-work physical therapy", approved[0][3])

    def test_outreach_suppression_covers_duplicate_before_opt_out(self):
        demo, accounts = load_project("business-development", "accounts.json")
        accounts[1]["opted_out"] = True
        rows = demo.stage_accounts(accounts, True)
        self.assertEqual([row[2] for row in rows[:2]], ["suppressed", "suppressed"])
        self.assertFalse(any(row[3] for row in rows))

    def test_council_decisive_unknown_blocks_readiness(self):
        demo, case = load_project("decision-council", "case.json")
        depth, triggers, blockers, readiness = demo.assess(case)
        self.assertEqual(depth, "Executive")
        self.assertIn("binding commitment", triggers)
        self.assertEqual(blockers, [case["evidence"][1]["claim"]])
        self.assertEqual(readiness, "Further investigation required")
        case["escalation"] = {}
        case["evidence"][1]["status"] = "verified in fixture"
        self.assertEqual(demo.assess(case), ("Standard", [], [], "Ready for human review"))

    def test_knowledge_approval_and_duplicate_on_reopen(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.sqlite"
            self.assertIn("awaiting approval", run_demo("knowledge-workflows", "--db", str(path)))
            self.assertFalse(path.exists())
            flags = ("--approved", "--db", str(path))
            self.assertIn("saved and verified", run_demo("knowledge-workflows", *flags))
            self.assertIn("existing entry", run_demo("knowledge-workflows", *flags))

    def test_knowledge_schema_and_enum_guards(self):
        demo, proposal = load_project("knowledge-workflows", "proposal.json")
        with closing(sqlite3.connect(":memory:")) as db:
            with self.assertRaisesRegex(ValueError, "schema"):
                demo.submit(db, proposal["capture"], True)
            demo.create_inbox(db)
            invalid = {**proposal["capture"], "destination": "Permanent store"}
            with self.assertRaises(sqlite3.IntegrityError):
                demo.submit(db, invalid, True)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM inbox").fetchone()[0], 0)

    def test_reporting_reconciles_without_counting_pending_and_transfers(self):
        demo, case = load_project("business-intelligence", "period.json")
        rows, pending, excluded, reasons = demo.reconcile(case)
        self.assertEqual(rows[0], ("Cloud", 540000, 500000, 40000))
        self.assertEqual(sum(row[1] for row in rows), 1530000)
        self.assertEqual(sum(row[3] for row in rows), -170000)
        self.assertEqual(pending, 180000)
        self.assertEqual(excluded, 1)
        self.assertEqual(len(reasons), 2)

    def test_reporting_rejects_duplicate_transactions(self):
        demo, case = load_project("business-intelligence", "period.json")
        case["entries"].append(case["entries"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate transaction"):
            demo.reconcile(case)

    def test_reporting_escapes_decision_content_in_html(self):
        demo, case = load_project("business-intelligence", "period.json")
        case["decision"]["action"] = "<span>Fictional action</span>"
        html = demo.presentation(case, demo.reconcile(case))
        self.assertIn("&lt;span&gt;Fictional action&lt;/span&gt;", html)
        self.assertNotIn("<span>Fictional action</span>", html)

    def test_reporting_can_mark_fresh_posted_data_complete(self):
        demo, case = load_project("business-intelligence", "period.json")
        case["ledger_through"] = case["as_of"]
        case["entries"][-1]["status"] = "posted"
        result = demo.reconcile(case)
        self.assertEqual(result[3], [])
        self.assertIn("Complete through report date", demo.report(case, result))

    def test_document_extraction_keeps_only_the_merged_passage(self):
        demo, case = load_project("document-intelligence", "transcript.json")
        case["segments"].append(case["segments"][2])
        self.assertEqual(demo.extract(case), [(10, 45, [s["text"] for s in case["segments"][1:4]])])

    def test_document_extraction_can_return_nothing(self):
        demo, case = load_project("document-intelligence", "transcript.json")
        case["threshold"] = 1.0
        self.assertEqual(demo.extract(case), [])


if __name__ == "__main__":
    unittest.main()

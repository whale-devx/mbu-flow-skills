"""Exercise project membership through the installed CLI's normal entry point."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/mbu-flow/scripts/mbu.py"


class ProjectItemsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "project"
        shutil.copytree(ROOT / "examples/independent-units", self.root)
        preview = subprocess.check_output([sys.executable, str(CLI), "tickets", "--root", str(self.root)])
        self.tickets = json.loads(preview)["tickets"]
        self.issue = {"type": "Issue", "repository": "Example/Project", "number": 7,
                      "body": self.tickets[0]["marker"] + "\nEdited issue body"}

    def run_snapshot(self, items, total=None):
        snapshot = {"items": items, "totalCount": len(items) if total is None else total}
        path = self.root / "snapshot.json"
        path.write_text(json.dumps(snapshot), encoding="utf-8")
        return subprocess.run([sys.executable, str(CLI), "project-items", "--root", str(self.root),
                               "--snapshot", path.name], capture_output=True, text=True)

    def test_matches_only_issue_marker_in_plan_repository(self):
        result = self.run_snapshot([
            {"id": "I1", "content": self.issue},
            {"id": "I2", "content": dict(self.issue, repository="elsewhere/project")},
            {"id": "I3", "content": dict(self.issue, type="PullRequest")},
            {"id": "I4", "content": {"type": "DraftIssue"}},
            {"id": "I5", "content": dict(self.issue, number=8, body="", title=self.tickets[1]["payload"]["title"])},
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["items_examined"], 5)
        self.assertEqual([row["match"] for row in report["tickets"]],
                         [{"issue_number": 7, "project_item_id": "I1"}] + [None] * (len(self.tickets) - 1))
        self.assertNotIn("Edited issue body", result.stdout)
        self.assertFalse((self.root / ".mbu-flow/local").exists())

    def test_reports_only_exported_board_status_on_matched_tickets(self):
        items = [{"id": "I1", "status": "รอตรวจ", "content": dict(self.issue, state="CLOSED")},
                 {"id": "I2", "status": None, "content": dict(self.issue, number=8, body=self.tickets[1]["marker"])}]
        result = self.run_snapshot(items)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)["tickets"]
        self.assertEqual(rows[0]["match"]["project_status"], "รอตรวจ")
        self.assertNotIn("project_status", rows[1]["match"])

    def test_rejects_incomplete_unreadable_and_ambiguous_snapshots(self):
        item = {"id": "I1", "content": self.issue}
        for items, total in [([item], 2), ([item, item], 2), ([item, dict(item, id="I2")], 2),
                             ([{"id": "I1", "content": {"type": "Redacted"}}], 1),
                             ([dict(item, content=dict(self.issue, body=None))], 1),
                             ([dict(item, status={"name": "Done"})], 1),
                             ([item, {"id": "I2", "content": dict(self.issue, body=self.tickets[1]["marker"])}], 2)]:
            with self.subTest(items=items, total=total):
                result = self.run_snapshot(items, total)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("error", json.loads(result.stderr))

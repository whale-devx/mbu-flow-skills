import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/mbu-flow/scripts/mbu.py"


class TitleReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "project"
        shutil.copytree(ROOT / "examples/independent-units", self.root)

    def review(self, rows, *extra):
        (self.root / "issues.json").write_text(json.dumps(rows), encoding="utf-8")
        return subprocess.run([sys.executable, str(CLI), "tickets", "--root", str(self.root),
                               "--review-titles", "issues.json", *extra], capture_output=True, text=True)

    @staticmethod
    def issue(number, title):
        return {"number": number, "title": title, "state": "CLOSED",
                "url": f"https://github.com/Example/Project/issues/{number}"}

    def test_rank_scope_ties_and_limit(self):
        issues = [self.issue(i, "part1 EXTRA") for i in range(8, 1, -1)]
        issues += [self.issue(9, "[U002] IMPLEMENT PART1"), self.issue(1, "[U001] unrelated")]
        result = self.review(issues)
        self.assertEqual(result.returncode, 0, result.stderr)
        ticket = json.loads(result.stdout)["tickets"][0]
        self.assertEqual(ticket["overlapping_titles"], 8)
        self.assertEqual([issue["number"] for issue in ticket["candidates"]], [9, 2, 3, 4, 5])
        self.assertEqual(ticket["candidates"][0]["shared_terms"], ["implement", "part1"])
        self.assertFalse((self.root / ".mbu-flow/local").exists())

    def test_thai_tone_marks_distinguish_closed_issue_titles(self):
        plan = self.root / ".mbu-flow/plan.yaml"
        plan.write_text(plan.read_text(encoding="utf-8").replace("Implement part1", "ป่า"),
                        encoding="utf-8")
        result = self.review([self.issue(1, "ป้า"), self.issue(2, "[U002] ป่า")])
        self.assertEqual(result.returncode, 0, result.stderr)
        ticket = json.loads(result.stdout)["tickets"][0]
        self.assertEqual(ticket["overlapping_titles"], 1)
        self.assertEqual(ticket["candidates"][0]["number"], 2)
        self.assertEqual(ticket["candidates"][0]["shared_terms"], ["ป่า"])

    def test_empty_export_and_invalid_inputs(self):
        self.assertEqual(json.loads(self.review([]).stdout)["tickets"][0]["candidates"], [])
        issue = self.issue(1, "Example")
        for rows in ([dict(issue, url="https://github.com/elsewhere/project/issues/1")],
                     [issue, issue], [dict(issue, state=None)], {}):
            with self.subTest(rows=rows):
                result = self.review(rows)
                self.assertEqual(result.returncode, 2)
                self.assertIn("error", json.loads(result.stderr))
        self.assertEqual(self.review([], "--apply").returncode, 2)

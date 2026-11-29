"""Replay planning decisions against the published example through the CLI."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).with_name("fixtures") / "independence.json"
CLI = ROOT / "skills/mbu-flow/scripts/mbu.py"


class IndependenceTests(unittest.TestCase):
    def test_plan_cases(self):
        for case in json.loads(CASES.read_bytes()):
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                shutil.copytree(ROOT / "examples/independent-units", root, dirs_exist_ok=True)
                path = root / ".mbu-flow/plan.yaml"
                plan = yaml.safe_load(path.read_bytes())
                unit = next(u for u in plan["units"] if u["id"] == case["unit"])
                unit.update(case["changes"])
                path.write_text(yaml.safe_dump(plan), encoding="utf-8")
                before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                result = subprocess.run([sys.executable, str(CLI), "validate", "--root", str(root)],
                                        capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 2 if case["error"] else 0, result.stdout + result.stderr)
                if case["error"]:
                    self.assertIn(case["error"], json.loads(result.stderr)["error"])
                else:
                    self.assertTrue(json.loads(result.stdout)["valid"])
                self.assertEqual(before, {p.relative_to(root): p.read_bytes()
                                          for p in root.rglob("*") if p.is_file()})

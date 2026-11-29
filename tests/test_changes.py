"""Exercise unit ownership reports through the installed CLI contract and local Git."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/mbu-flow/scripts/mbu.py"


class ChangedPathTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        shutil.copytree(ROOT / "examples/independent-units", self.root, dirs_exist_ok=True)
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q", "--template=")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
             "-c", "commit.gpgSign=false", "-C", str(self.root), *args],
            env=self.env, stderr=subprocess.PIPE, text=True, encoding="utf-8",
        ).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "fixture")
        return self.git("rev-parse", "HEAD")

    def change(self, name):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("fixture content", encoding="utf-8")

    def report(self, *args, code=0, staged=False):
        result = subprocess.run(
            [sys.executable, str(CLI), "check-changes", "--root", str(self.root),
             "--unit", "U001", *(["--staged"] if staged else ["--base", self.base]), *args],
            capture_output=True, text=True, encoding="utf-8", env=self.env,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def test_committed_unicode_path_and_uncommitted_files(self):
        self.assertEqual(self.report()["changed_paths"], [])
        name = "src/part1/guide \u0e44\u0e17\u0e22.txt"
        self.change(name)
        tip = self.commit()
        self.change("untracked.txt")
        self.change("staged.txt")
        self.git("add", "staged.txt")
        before = self.git("status", "--porcelain")
        result = self.report()
        self.assertEqual(result["head"], tip)
        self.assertEqual(result["changed_paths"], [name])
        self.assertEqual(result["outside_owned_paths"], [])
        self.assertEqual(self.git("status", "--porcelain"), before)

    def test_rename_checks_both_ends_and_prefix_boundary(self):
        old = "src/part10/component"
        new = "src/part1/component"
        self.change(old)
        self.base = self.commit()
        (self.root / new).parent.mkdir(parents=True, exist_ok=True)
        (self.root / old).rename(self.root / new)
        self.commit()
        result = self.report(code=1)
        self.assertFalse(result["within_scope"])
        self.assertCountEqual(result["changed_paths"], [old, new])
        self.assertEqual(result["outside_owned_paths"], [old])

    def test_staged_rename_and_copy_only_report_changed_index_paths(self):
        old = "src/part2/old"
        new = "src/part1/new"
        self.change(old)
        self.commit()
        self.change(new)
        self.git("add", new)
        self.change("untracked.txt")
        self.change("README.md")
        self.assertEqual(self.report(staged=True)["changed_paths"], [new])
        self.git("rm", old)
        before = self.git("status", "--porcelain")
        result = self.report(staged=True, code=1)
        self.assertEqual(result["source"], "index")
        self.assertCountEqual(result["changed_paths"], [old, new])
        self.assertEqual(result["outside_owned_paths"], [old])
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertIn("error", self.report("--head", "HEAD", staged=True, code=2))

    def test_staged_first_commit_and_unmerged_index(self):
        # Start with an empty branch and keep the reviewed plan in the worktree.
        self.git("checkout", "--orphan", "pending")
        self.git("read-tree", "--empty")
        name = "src/part1/pending.txt"
        self.change(name)
        self.git("add", name)
        self.assertEqual(self.report(staged=True)["changed_paths"], [name])

        self.git("commit", "-qm", "first pending change")
        self.git("switch", "-c", "other")
        path = self.root / name
        path.write_text("other version", encoding="utf-8")
        self.git("commit", "-qam", "other")
        self.git("switch", "pending")
        path.write_text("pending version", encoding="utf-8")
        self.git("commit", "-qam", "pending")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "other")
        self.assertIn("conflicts", self.report(staged=True, code=2)["error"])

    def test_unknown_unit_bad_ref_and_reversed_range(self):
        for args in (("--unit", "U999"), ("--head", "does-not-exist"), ("--base", "")):
            with self.subTest(args=args):
                self.assertIn("error", self.report(*args, code=2))
        self.change("src/part1/file")
        tip = self.commit()
        self.assertIn("error", self.report("--base", tip, "--head", self.base, code=2))

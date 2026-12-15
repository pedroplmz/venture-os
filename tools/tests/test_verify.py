"""Behavioral tests for tools/verify.py against throwaway Git repositories."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VERIFY = Path(__file__).resolve().parents[1] / "verify.py"
PASS = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
FAIL = "import unittest\nclass T(unittest.TestCase):\n    def test_bad(self): self.fail('no')\n"
SKIP = ("import unittest\nclass T(unittest.TestCase):\n"
        "    def test_ok(self): pass\n"
        "    @unittest.skip('x')\n    def test_skip(self): pass\n")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


class Verify(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Synthetic")
        git(self.repo, "config", "user.email", "synthetic@example.invalid")

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "fixture")
        return git(self.repo, "rev-parse", "HEAD")

    def run_verify(self):
        proc = subprocess.run([sys.executable, "-B", str(VERIFY), "--repo", str(self.repo)],
                              capture_output=True, text=True, timeout=120)
        return proc.returncode, json.loads(proc.stdout)

    def suite(self, report, path):
        return next(s for s in report["suites"] if s["path"] == path)

    def test_passing_suites_report_exact_revision(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("b/test_b.py", SKIP)
        head = self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 0)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["revision"], head)
        self.assertFalse(report["dirty"])
        self.assertEqual([s["path"] for s in report["suites"]], ["a/tests", "b"])
        self.assertEqual(self.suite(report, "b")["tests"], 2)
        self.assertEqual(self.suite(report, "b")["skipped"], 1)

    def test_failing_suite_fails_the_gate(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("c/tests/test_c.py", FAIL)
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(self.suite(report, "c/tests")["status"], "fail")
        self.assertEqual(self.suite(report, "a/tests")["status"], "pass")

    def test_no_suites_is_a_failure_not_a_vacuous_pass(self):
        self.write("README.md", "nothing\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(report["suites"], [])

    def test_untracked_tests_are_ignored_and_dirty_is_reported(self):
        self.write("a/tests/test_a.py", PASS)
        self.commit()
        self.write("scratch/test_x.py", FAIL)
        code, report = self.run_verify()
        self.assertEqual(code, 0)
        self.assertTrue(report["dirty"])
        self.assertEqual([s["path"] for s in report["suites"]], ["a/tests"])

    def test_suite_that_runs_zero_tests_fails(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("d/tests/test_empty.py", "X = 1\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "d/tests")["tests"], 0)
        self.assertEqual(self.suite(report, "d/tests")["status"], "fail")

    @unittest.skipUnless(shutil.which("node"), "node not on PATH")
    def test_node_test_files_run_and_fail_the_gate(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("w/tests/ok.test.cjs", "require('assert').strictEqual(1, 1);\n")
        self.write("w/tests/bad.test.cjs", "require('assert').strictEqual(1, 2);\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "w/tests/ok.test.cjs")["status"], "pass")
        self.assertEqual(self.suite(report, "w/tests/bad.test.cjs")["status"], "fail")

    def test_records_check_runs_when_present(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("secret/check.py", "import sys\nsys.exit(1)\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "secret/check.py")["status"], "fail")


if __name__ == "__main__":
    unittest.main()

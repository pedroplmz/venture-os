"""Behavioral tests for tools/verify.py against throwaway Git repositories."""
import json
import os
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

    def run_verify(self, env=None):
        proc = subprocess.run([sys.executable, "-B", str(VERIFY), "--repo", str(self.repo)],
                              capture_output=True, timeout=120, env=env)
        return proc.returncode, json.loads(proc.stdout.decode("utf-8"))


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

    def test_test_file_unittest_cannot_load_fails_the_gate(self):
        self.write("t/test_a.py", PASS)
        self.write("t/test_b-c.py", FAIL)
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "t")["status"], "fail")

    def test_unittest_suite_without_summary_line_fails(self):
        self.write("t/test_a.py", PASS)
        self.write("t/test_z.py", "import os\nos._exit(0)\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "t")["status"], "fail")

    def test_printed_summary_cannot_spoof_the_count(self):
        self.write("t/test_a.py", 'print("Ran 5 tests")\n' + SKIP)
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 0)
        self.assertEqual(self.suite(report, "t")["tests"], 2)

    def test_nested_package_suite_runs_once(self):
        self.write("t/test_a.py", PASS)
        self.write("t/sub/__init__.py", "")
        self.write("t/sub/test_b.py", PASS)
        self.write("u/test_u.py", PASS)
        self.write("u/plain/test_p.py", PASS)
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 0)
        self.assertEqual([s["path"] for s in report["suites"]], ["t", "u", "u/plain"])
        self.assertEqual(self.suite(report, "t")["tests"], 2)

    def test_non_ascii_paths_under_a_non_utf8_locale(self):
        self.write("t\u00e9sts/test_a.py", PASS)
        self.commit()
        env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        env.pop("PYTHONIOENCODING", None)
        code, report = self.run_verify(env)
        self.assertEqual(code, 0)
        self.assertEqual(report["suites"][0]["path"], "t\u00e9sts")

    def test_records_check_runs_when_present(self):
        self.write("a/tests/test_a.py", PASS)
        self.write("secret/check.py", "import sys\nsys.exit(1)\n")
        self.commit()
        code, report = self.run_verify()
        self.assertEqual(code, 1)
        self.assertEqual(self.suite(report, "secret/check.py")["status"], "fail")


if __name__ == "__main__":
    unittest.main()

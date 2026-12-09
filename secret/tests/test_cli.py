import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SECRET = Path(__file__).resolve().parents[1]


class RegisterCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.records = Path(tmp.name) / "records"
        shutil.copytree(SECRET / "examples/synthetic", self.records)

    def cli(self, command):
        return subprocess.run([sys.executable, str(SECRET / "check.py"), command,
                               "--records", str(self.records)], capture_output=True, text=True)

    def test_dedupe_preserves_ids_and_distinct_queries(self):
        path = self.records / "evidence.csv"
        extra = path.read_text().splitlines()[1].replace("E900", "E902").replace("/demo,", "/demo?q=1,")
        with path.open("a") as stream:
            print(extra, file=stream)
        result = self.cli("dedupe")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.reader(result.stdout.splitlines()))
        self.assertEqual([r[1] for r in rows[1:]], ["E900 E901", "E902"])

    def test_brief_keeps_contradiction_and_counts_origin_once(self):
        result = self.cli("brief")
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ("H900", "E901 [contradicts]", "1 known primary origins", "Kill condition"):
            self.assertIn(expected, result.stdout)

    def test_dangling_evidence_blocks_report(self):
        path = self.records / "hypotheses.csv"
        path.write_text(path.read_text().replace("E901", "E999"))
        result = self.cli("brief")
        self.assertEqual(result.returncode, 1)
        self.assertIn("H900", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_legacy_header_and_invalid_confidence(self):
        path = self.records / "evidence.csv"
        original = path.read_text()
        path.write_text(original.replace(",low", ",certain"))
        self.assertEqual(self.cli("validate").returncode, 1)
        path.write_text("".join(line.rsplit(",", 1)[0] + "\n" for line in original.splitlines()))
        result = self.cli("brief")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("observation confidence: unknown", result.stdout)

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Demo(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name)

    def run_demo(self, *args):
        return subprocess.run([sys.executable, str(ROOT / 'demo.py'), '--out',
                               str(self.out), *args], capture_output=True, text=True)

    def findings(self):
        process = self.run_demo()
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads((self.out / 'findings.json').read_text('utf8'))

    def test_labeled_examples(self):
        findings = self.findings()
        with (ROOT / 'fixtures/labels.csv').open() as file:
            labels = list(csv.DictReader(file))
        self.assertCountEqual([(f['workflow'], f['key'], f['status']) for f in findings],
                              [(r['workflow'], r['key'], r['status']) for r in labels])
        self.assertTrue(all(f['evidence'] and f['action'] and f['owner'] for f in findings))

    def test_report_escapes_evidence(self):
        self.findings()
        html = (self.out / 'report.html').read_text('utf8')
        self.assertIn('&lt;img', html)
        self.assertNotIn('<img', html)
        self.assertIn('<select', html)
        self.assertTrue((self.out / 'findings.csv').is_file())

    def test_naive_cutoff_rejected(self):
        result = self.run_demo('--as-of', '2026-12-09')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('timezone', result.stderr)

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BatchTests(unittest.TestCase):
    def test_dispatch_contract_and_provenance(self):
        payload = (ROOT / "dev/request.json").read_text()
        run = subprocess.run([sys.executable, str(ROOT / "batch.py")], input=payload,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["schema_version"], "1.0")
        self.assertGreaterEqual(result["elapsed_ms"], 0)
        self.assertEqual([case["state"] for case in result["cases"]],
                         ["confirmed_discrepancy", "suspected_discrepancy", "clean", "unresolved"])
        self.assertIn("Doc", result["source_records"]["invoices:2"])

    def test_requires_confirmation(self):
        run = subprocess.run([sys.executable, str(ROOT / "batch.py")], input='{}',
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("Confirm", run.stderr)

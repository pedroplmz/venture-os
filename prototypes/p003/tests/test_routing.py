import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workspace_server import dispatch

REQUEST = {
    "files": {
        "invoices": "invoice_id,amount,currency,payment_scope\nA,100,USD,complete\nB,100,USD,complete\nC,100,USD,partial\nD,100,USD,complete\nE,100,USD,complete\n",
        "payments": "invoice_ref,payment_id,amount,currency\nA,p1,60,USD\nB,p2,112,USD\nC,p3,70,USD\nD,p4,60,EUR\nE,p5,100,USD\nX,p6,25,USD\nA,p1,60,USD\n",
        "events": "invoice_ref,event_id\n",
    },
    "keys": {"payments": ["invoice_id", "invoice_ref"], "events": ["invoice_id", "invoice_ref"]},
    "confirmed": True,
}


class RoutingTests(unittest.TestCase):
    def test_amounts_never_net_or_cross_evidence_categories(self):
        result = dispatch("/investigate", REQUEST)
        summary = result["summary"]
        self.assertEqual(summary["gap_by_currency"], {"USD": "70"})
        self.assertEqual(summary["confirmed_shortfall_by_currency"], {"USD": "40"})
        self.assertEqual(summary["suspected_shortfall_by_currency"], {"USD": "30"})
        self.assertEqual(summary["overpayment_by_currency"], {"USD": "12"})
        self.assertEqual(summary["replays"]["payments"], 1)

    def test_case_queues_preserve_signed_values_and_source_rows(self):
        result = dispatch("/investigate", REQUEST)
        cases = {row["case_id"]: row for row in result["cases"]}
        self.assertEqual(
            {key: (row["disposition"], row["amount"]) for key, row in cases.items()},
            {"A": ("collections_review", "40"), "B": ("cash_application", "-12"),
             "C": ("evidence_review", "30"), "D": ("evidence_review", None),
             "E": ("no_action", "0")},
        )
        self.assertIsNone(cases["D"]["currency"])
        self.assertEqual(result["source_records"][cases["D"]["sources"][1]]["currency"], "EUR")

    def test_batch_and_workspace_share_dispositions_summary_and_evidence(self):
        result = dispatch("/investigate", REQUEST)
        run = subprocess.run([sys.executable, str(ROOT / "batch.py")], input=json.dumps(REQUEST),
                             capture_output=True, text=True, check=True)
        batch = json.loads(run.stdout)
        for key in ("cases", "summary", "payment_exceptions", "unknowns", "source_records", "source_mapping"):
            self.assertEqual(batch.get(key), result[key], key)
        self.assertEqual(len(batch["payment_exceptions"]), 1)
        orphan = batch["payment_exceptions"][0]
        self.assertEqual((orphan["disposition"], orphan["amount"], orphan["currency"]),
                         ("unapplied_payment", "25", "USD"))
        self.assertEqual(orphan["sources"], ["payments:7"])
        self.assertEqual(batch["source_records"]["payments:7"]["invoice_ref"], "X")

    def test_missing_key_or_invalid_amount_cannot_confirm_unapplied_cash(self):
        request = dict(REQUEST, files=dict(REQUEST["files"], payments=(
            REQUEST["files"]["payments"] + ",p7,55,USD\nZ,p8,invalid,USD\n"
        )))
        result = dispatch("/investigate", request)
        exceptions = {row["sources"][0]: row for row in result["payment_exceptions"]}
        for source in ("payments:9", "payments:10"):
            self.assertEqual(exceptions[source]["disposition"], "evidence_review")
            self.assertIsNone(exceptions[source]["amount"])
            self.assertIsNone(exceptions[source]["currency"])


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from analysis import analyze
except ModuleNotFoundError as missing:
    if missing.name != "analysis":
        raise
    analyze = None

KEYS = {role: ["invoice_id", "invoice_ref"] for role in ("payments", "events")}


def tables(invoices, payments, events):
    def table(headers, records):
        fields = headers.split()
        return fields, [(line, dict(zip(fields, record.split()))) for line, record in enumerate(records, 2)]
    return {
        "invoices": table("invoice_id amount currency channel", invoices),
        "payments": table("invoice_ref payment_id amount currency", payments),
        "events": table("invoice_ref event_id status minutes", events),
    }


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(analyze), "confirmed-key analysis is missing")

    def test_replays_controls_and_exact_gap(self):
        data = tables(["A 20.13 USD shop", "B 4 USD shop", "C 3 USD shop"],
                      ["A p1 4.12 USD", "A p1 4.12 USD", "B p2 4 USD", "C p3 3 USD"],
                      ["A e1 retry 5", "B e2 retry 2", "C e3 ok 1", "A e1 retry 5"])
        result = analyze(data, KEYS)
        case, = result["findings"]
        self.assertEqual((case["gap"], case["minutes"]), ("16.01", "5"))
        hypothesis, = case["hypotheses"]
        self.assertEqual(hypothesis["code"], "retry")
        self.assertIn("events:3", hypothesis["sources"])
        self.assertIn("1/2", hypothesis["support"])
        self.assertIn("events:2", case["sources"])
        self.assertEqual(result["summary"]["replays"]["payments"], 1)

    def test_uncertain_amounts_and_orphan_time_visible(self):
        data = tables(["A 12 USD web", "B 12 EUR web", "C 8 USD app", "D 9 EUR web"],
                      ["A q 1 USD", "B q 2 EUR", "C p 4 EUR"], ["Z e9 retry 40"])
        result = analyze(data, KEYS)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["summary"]["abstained_cases"], 4)
        self.assertTrue(any(item["minutes"] == "40" for item in result["unknowns"]))

    def test_separate_currency_order_and_unknown_duration(self):
        data = tables(["A 5 EUR web", "B 20 USD app", "C 8 USD app"],
                      ["A p1 1 EUR", "B p2 1 USD", "C p3 2 USD"],
                      ["B e1 retry NaN", "C e2 ok 4"])
        result = analyze(data, KEYS)
        self.assertEqual(result["summary"]["gap_by_currency"], {"EUR":"4", "USD":"25"})
        self.assertEqual([f["case"] for f in result["findings"]], ["A", "B", "C"])
        self.assertIsNone(result["findings"][1]["minutes"])

    def test_ambiguous_override_can_never_duplicate_payments(self):
        data = tables(["A 20 USD web", "B 20 USD web"], ["web p1 1 USD"], [])
        result = analyze(data, dict(KEYS, payments=["channel","invoice_ref"]))
        self.assertEqual(result["summary"]["comparable_cases"], 0)
        self.assertEqual(result["summary"]["abstained_cases"], 2)

    def test_ambiguous_events_are_excluded_from_control_comparison(self):
        data = tables(["A 20 USD shop", "B 4 USD shop", "C 3 USD shop", "D 5 USD shop"],
                      ["A p1 4 USD", "B p2 4 USD", "C p3 3 USD", "D p4 5 USD"],
                      ["A e1 retry 5", "B e2 ok 2", "C e3 retry 1", "D collision retry 3",
                       "D collision blocked 9", "D separate ok 1", "A other blocked 1"])
        result = analyze(data, KEYS)
        case, = result["findings"]
        self.assertEqual([h["code"] for h in case["hypotheses"]], ["blocked", "retry"])
        self.assertIn("1/2 exposed versus 0/1 unexposed", case["hypotheses"][1]["support"])
        self.assertIn("events:2", result["source_records"])

    def test_mixed_and_missing_duration_do_not_erase_money(self):
        data = tables(["A 5 USD x"], ["A p 1 USD"], ["A e1 blocked 1", "A e2 retry 2"])
        data["events"][0].append("duration_unit")
        data["events"][1][0][1]["duration_unit"] = "hours"
        data["events"][1][1][1]["duration_unit"] = "minutes"
        result = analyze(data, KEYS)
        case, = result["findings"]
        self.assertEqual((case["gap"], case["minutes"], case["minutes_rank"]), ("4", "2", 1))
        excluded, = result["unknowns"]
        self.assertEqual((excluded["duration"], excluded["duration_unit"]), ("1", "hours"))

    def test_time_coverage_and_raw_amount_units(self):
        data = tables(["A 5 USD shop", "B 8 USD shop", "C 8 USD shop", "D 9 USD shop"],
                      ["A q1 1 USD", "B q2 1 USD", "C q3 1 USD", "D q4 3 USD"],
                      ["A e1 blocked 1", "A e2 retry invalid", "B e3 ok 0"])
        for _, row in data["payments"][1]:
            row["amount_unit"] = "major" if row["invoice_ref"] != "D" else "cents"
        result = analyze(data, KEYS)
        self.assertEqual(result["summary"]["partial_duration_findings"], 1)
        self.assertEqual(result["summary"]["unknown_duration_findings"], 1)
        self.assertEqual({f["case"]:f["duration_coverage"] for f in result["findings"]},
                         {"A":"partial", "B":"complete", "C":"unknown"})
        self.assertTrue(any(u.get("amount_unit") == "cents" for u in result["unknowns"]))

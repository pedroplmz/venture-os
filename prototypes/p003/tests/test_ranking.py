import unittest
from test_analysis import KEYS, analyze, tables


class RankingTests(unittest.TestCase):
    def test_novel_status_competes_with_later_events_in_matching_currency(self):
        data = tables(["A 8 USD web", "B 8 USD web", "C 8 EUR web"],
                      ["A p1 2 USD", "B p2 8 USD", "C p3 8 EUR"],
                      ["A e1 reviewed 1", "A e2 queued 3", "B e3 settled 2", "C e4 queued 2"])
        for _, row in data["payments"][1]:
            row["payment_time"] = "2026-01-04T12:00:00Z"
        for (_, row), stamp in zip(data["events"][1],
                                   ["13:00:00+00:00", "13:00:00+02:00", "10:00:00Z", "10:00:00Z"]):
            row["event_time"] = "2026-01-04T" + stamp
        ranked = analyze(data, KEYS)["findings"][0]["hypotheses"]
        self.assertEqual([h["code"] for h in ranked], ["queued", "reviewed"])
        self.assertEqual([h["time_order"] for h in ranked], ["before_payments", "after_payments"])
        self.assertEqual(ranked[0]["feature"], {"field": "status", "value": "queued"})
        self.assertEqual(ranked[0]["comparison"]["exposed"], 1)
        self.assertIn("events:4", ranked[0]["sources"])
        self.assertIn("reviewed", ranked[0]["alternatives"])
        self.assertIn("causation", ranked[0]["uncertainty"])

    def test_naive_timestamps_and_absent_control_leave_comparison_unknown(self):
        data = tables(["A 8 USD web"], ["A p1 2 USD"], ["A e1 handed-off 3"])
        data["payments"][1][0][1]["payment_time"] = "2026-02-02T10:00:00Z"
        data["events"][1][0][1]["event_time"] = "2026-02-02T08:00:00"
        ranked = analyze(data, KEYS)["findings"][0]["hypotheses"]
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["time_order"], "unknown")
        self.assertIsNone(ranked[0]["score"])

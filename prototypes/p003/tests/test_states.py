import unittest

from test_analysis import KEYS, analyze, tables


class StateTests(unittest.TestCase):
    def cases(self, invoices, payments, complete=(), keys=KEYS):
        data = tables(invoices, payments, [])
        data["invoices"][0].append("payment_scope")
        for _, row in data["invoices"][1]:
            row["payment_scope"] = "complete" if row["invoice_id"] in complete else ""
        result = analyze(data, keys)
        self.assertIn("cases", result)
        return {case["case_id"]: case for case in result["cases"]}

    def test_positive_gaps_require_scope_to_confirm(self):
        cases = self.cases(["Q 7 USD x", "R 7 USD x"], ["Q a 3 USD", "R b 2 USD"], ["R"])
        self.assertEqual(cases["Q"]["state"], "suspected_discrepancy")
        self.assertEqual(cases["R"]["state"], "confirmed_discrepancy")
        self.assertEqual(cases["Q"]["amount"], "4")
        self.assertEqual(cases["R"]["currency"], "USD")

    def test_missing_requires_scoped_absence(self):
        cases = self.cases(["Q 7 USD x", "R 7 USD x"], [], ["R"])
        self.assertEqual((cases["Q"]["state"], cases["Q"]["amount"]), ("unresolved", None))
        self.assertEqual((cases["R"]["state"], cases["R"]["amount"]), ("confirmed_discrepancy", "7"))

    def test_equal_and_excess(self):
        cases = self.cases(["Q 7 USD x", "R 7 USD x"], ["Q a 7 USD", "R b 9 USD"])
        self.assertEqual(cases["Q"]["state"], "clean")
        self.assertEqual((cases["R"]["state"], cases["R"]["amount"]), ("confirmed_discrepancy", "-2"))

    def test_orphan_blocks_scope(self):
        case = self.cases(["Q 7 USD x"], ["Z a 1 USD"], ["Q"])["Q"]
        self.assertEqual((case["state"], case["amount"]), ("unresolved", None))
        self.assertIn("payments:2", case["sources"])

    def test_ambiguous_key_blocks_scope_even_without_child(self):
        cases = self.cases(["Q 7 USD x", "R 3 USD x"], [], ["Q","R"],
                           dict(KEYS, payments=["channel", "invoice_ref"]))
        self.assertTrue(all(case["state"] == "unresolved" for case in cases.values()))

    def test_currency_mismatch_and_identity_conflicts_keep_provenance(self):
        cases = self.cases(["Q 3 EUR x", "R 4 USD x", "R 5 USD x"], ["Q a 2 USD"], ["Q"])
        self.assertEqual((cases["Q"]["amount"], cases["Q"]["currency"]), (None, None))
        self.assertIn("payments:2", cases["Q"]["sources"])
        self.assertEqual(cases["R"]["state"], "unresolved")
        self.assertCountEqual(cases["R"]["sources"], ["invoices:3", "invoices:4"])

    def test_other_named_invoice_does_not_erase_independent_matches(self):
        cases = self.cases(["Q 7 USD x", "R 10 USD x"],
                           ["Z stray 1 USD", "Q a 7 USD", "R b 8 USD"])
        self.assertEqual(cases["Q"]["state"], "clean")
        self.assertEqual((cases["R"]["state"], cases["R"]["amount"]), ("suspected_discrepancy", "2"))

    def test_unresolved_invoice_unknown_preserves_grader_contract(self):
        data = tables(["Q 7 USD x"], [], [])
        result = analyze(data, KEYS)
        self.assertTrue(any(u["reason"].startswith("Unmeasured gap") and
                            u["sources"] == ["invoices:2"] for u in result["unknowns"]))

    def test_many_to_many_ownership_has_bounded_examples_and_exact_counts(self):
        size = 64
        invoices = [f"I{i} 10 USD shared" for i in range(size)]
        payments = [f"shared P{i} 1 USD" for i in range(size)] + ["outside O 2 USD"]
        result = analyze(tables(invoices, payments, []), dict(KEYS, payments=["channel", "invoice_ref"]))
        self.assertEqual(len(result["source_records"]), 2 * size + 1)
        for case in result["cases"]:
            self.assertLessEqual(len(case["sources"]), 9)
            self.assertEqual(case["ownership_counts"], dict(owner_rows=size, disputed_payments=size,
                                                            unassigned_payments=1))

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class BenchmarkTests(unittest.TestCase):
    def test_unreturned_positive_is_a_miss_even_if_abstained(self):
        from benchmark import score
        labels = {"A": "hold", "B": "other", "C": "", "D": ""}
        result = score(labels, {"A": ["other", "hold"], "C": []}, {"B"})
        self.assertEqual((result["tp"], result["fp"], result["fn"], result["tn"]), (1, 1, 1, 1))
        self.assertEqual((result["top1"], result["top2"], result["cause_denominator"]), (0, 1, 2))
        self.assertEqual(result["abstained"], ["B"])

    def test_engine_input_boundary(self):
        from benchmark import load_files
        files = load_files()
        self.assertEqual(set(files), {"invoices", "payments", "events"})
        for content in files.values():
            self.assertFalse({"cause", "target", "label"} & set(content.splitlines()[0].split(",")))

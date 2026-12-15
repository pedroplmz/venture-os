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

    def test_predictions_run_without_grading_file_access(self):
        import benchmark
        from unittest.mock import patch
        files = benchmark.load_files()
        original_open = Path.open

        def deny_evaluation_reads(path, *args, **kwargs):
            if (ROOT / 'evaluation') in path.resolve().parents:
                self.fail(f"Prediction attempted to read evaluation files: {path.name}")
            return original_open(path, *args, **kwargs)

        with patch.object(Path, 'open', deny_evaluation_reads):
            result = benchmark.investigate(files)
        self.assertIn('BK-1121', result[0])
        self.assertIn('BK-894', result[1])

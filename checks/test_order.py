"""Offline checks for question-level flips and aligned order reversals."""
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from common import DATA
from matched_order import matched_pair_totals, score_changes
from rq1_order import question_pair_counts


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = DATA / "aeollm2_stats"
        cls.edges = pd.read_csv(path / "order_pairs.csv")
        cls.matched = pd.read_csv(path / "matched_order_pairs.csv")
        cls.accuracy = pd.read_csv(path / "order_accuracy.csv")

    def test_four_comparisons_per_rate(self):
        totals = question_pair_counts(self.edges.sample(frac=1, random_state=7))
        self.assertEqual(len(totals), 6 * 10 * 3)
        self.assertTrue(totals.pairs.eq(4 * 120).all())
        duplicate = self.edges.copy()
        duplicate.iloc[1] = duplicate.iloc[0]
        with self.assertRaises(ValueError):
            question_pair_counts(duplicate)

    def test_invalid_counts(self):
        for field, value in (("pairs", 119), ("tie_created", -1), ("both_tied", 120.5)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                question_pair_counts(self.edges.assign(**{field: value}))
        with self.assertRaises(ValueError):
            question_pair_counts(self.edges.assign(strict_flips=120, tie_resolved=1))

    def test_transitions_include_ties(self):
        totals = matched_pair_totals(self.matched, self.accuracy.sample(frac=1, random_state=7))
        row = totals.set_index("model").loc["llama-3.1-8b-instruct"]
        self.assertEqual(row.strict_flips, 458 + 404)
        self.assertEqual((row.all_to_correct, row.all_to_wrong), (460, 434))
        self.assertEqual(row.RR_correct - row.OO_correct, 26)

    def test_matched_run_and_event_checks(self):
        for field, value in (("right", "RR_2"), ("flipped_human_tie", 1), ("all_to_correct", 11)):
            bad = self.matched.copy()
            bad.loc[0, field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                matched_pair_totals(bad, self.accuracy)

    def test_per_question_accuracy_before_pooling(self):
        # Cancelling errors preserve the model total but break two run-level identities.
        bad = self.accuracy.copy()
        rows = bad.index[bad.condition.eq("RR_1") & bad.model.eq("llama-3.1-8b-instruct")][:2]
        bad.loc[rows, "pair_correct"] += [1, -1]
        with self.assertRaisesRegex(ValueError, "question-level accuracy"):
            matched_pair_totals(self.matched, bad)


class ScoreTests(unittest.TestCase):
    def test_binary_changes_exclude_singletons(self):
        frame = pd.DataFrame([
            ("m", "a", 1, 1, 0, 0, 1, 1),
            ("m", "b", 1, 2, 0, 1, 0, 1),
            ("m", "b", 2, 2, 1, 1, 0, 1),
        ], columns="model record_id target_id target_count OO_1 OO_2 RR_1 RR_2".split())
        row, = score_changes("ruverbench", frame)
        self.assertEqual(row["observations"], 4)
        self.assertEqual(row["mean_absolute_change"], .25)

    def test_absolute_differences_before_averaging(self):
        frame = pd.DataFrame([("m", "a", 1, 0, 4, 4, 0)],
                             columns="model record_id target_id OO_1 OO_2 RR_1 RR_2".split())
        row, = score_changes("helpsteer2", frame)
        self.assertEqual(row["mean_absolute_change"], 4)
        with self.assertRaises(ValueError):
            list(score_changes("helpsteer2", frame.assign(RR_2=float("nan"))))


if __name__ == "__main__":
    unittest.main()

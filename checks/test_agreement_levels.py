"""Check condition mapping, aggregation and alignment independently of bootstrapping."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from agreement_levels import STATS, alignment, designs, external_metrics, load_reordering_runs


class AgreementTests(unittest.TestCase):
    def test_diagonal_means_and_direction(self):
        values = {"OO": .9, "RR": .5, "RO": .6, "OR": .2}
        result = alignment(values)
        self.assertAlmostEqual(result["matched"], .7)
        self.assertAlmostEqual(result["mismatched"], .4)
        self.assertAlmostEqual(result["matched_minus_mismatched"], .3)

    def test_controls_are_specific_to_the_comparison(self):
        model = "qwen3.5-9b"
        mapping = designs("aeollm2", model)
        self.assertEqual([mapping[key]["F_O"] for key in ("scope", "fixed_target", "full_reversal")],
                         ["F_O", "F_O_matched", "F_O_full_reverse"])
        runs = load_reordering_runs()
        # These controls have equal totals but distinct counts in each run.
        for condition, expected in (("F_O_matched", [941, 942]), ("F_O_full_reverse", [940, 943])):
            self.assertEqual(runs.loc[(model, condition), ["correct_1", "correct_2"]].tolist(), expected)
        for dataset in ("ruverbench", "helpsteer2"):
            self.assertEqual(designs(dataset, model)["full_reversal"]["F_O"], "F_O_matched")

    def test_provenance_and_coverage(self):
        frame = pd.read_csv(STATS / "reordering_runs.csv")
        mislabeled = frame.replace({"source": {"recomputed": "archived_runs"}})
        for bad in (mislabeled, frame.iloc[:-1], frame.assign(correct_1=1201),
                    pd.concat([frame, frame.iloc[[0]]])):
            with patch("agreement_levels.pd.read_csv", return_value=bad), self.assertRaises(ValueError):
                load_reordering_runs()

    def test_spearman_by_attribute_with_ties(self):
        # Four exact agreements and one reversed ranking yield a mean of 0.6.
        rows = [(i, attr, y, (3 - y if attr == 0 else y), 3 - y)
                for attr in range(5) for i, y in enumerate([0, 1, 1, 3])]
        frame = pd.DataFrame(rows, columns=["record_id", "target_id", "label", "first", "second"])
        metric = external_metrics("helpsteer2", frame, ["first", "second"])
        np.testing.assert_allclose(metric, [.6, -1])
        for bad in (frame.iloc[:-1], frame.assign(first=2), frame.assign(second=np.nan)):
            with self.assertRaises(ValueError):
                external_metrics("helpsteer2", bad, ["first", "second"])

    def test_binary_accuracy_uses_all_rows(self):
        frame = pd.DataFrame([(0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 0)],
                             columns=["record_id", "target_id", "label", "score"])
        self.assertAlmostEqual(external_metrics("ruverbench", frame, ["score"])["score"], 2 / 3)
        for bad in (frame.assign(score=2), pd.concat([frame, frame.iloc[[0]]])):
            with self.assertRaises(ValueError):
                external_metrics("ruverbench", bad, ["score"])


if __name__ == "__main__":
    unittest.main()

"""Check the order-alignment figure against the two runs of each condition."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from common import DATASETS, MODELS, ROOT
from make_figures import alignment_figure


class AlignmentFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(ROOT / "results/order_alignment.csv")

    def test_full_population_bars_and_labels(self):
        levels = pd.read_csv(ROOT / "results/agreement_levels.csv").query("design == 'order'")
        levels["agreement"] = (levels.run_1 + levels.run_2) / 2
        means = levels.pivot(index=["dataset", "model"], columns="condition", values="agreement")
        gaps = (means.OO + means.RR - means.RO - means.OR) / 2

        # The input also contains a separate RuVerBench sensitivity analysis.
        figure = alignment_figure(self.data.sample(frac=1, random_state=7))
        self.assertEqual(figure.axes[0].get_xlim(), figure.axes[1].get_xlim())
        self.assertNotEqual(figure.axes[1].get_xlim(), figure.axes[2].get_xlim())
        for axis, dataset in zip(figure.axes, DATASETS, strict=True):
            with self.subTest(dataset=dataset):
                scale, digits = (1, 4) if dataset == "helpsteer2" else (100, 2)
                expected = gaps.loc[dataset].reindex(MODELS).to_numpy() * scale
                centers = [bar.get_y() + bar.get_height() / 2 for bar in axis.patches]
                np.testing.assert_allclose(centers, np.arange(len(MODELS)))
                self.assertTrue(axis.yaxis_inverted())
                widths = [bar.get_width() for bar in axis.patches]
                np.testing.assert_allclose(widths, expected, rtol=0, atol=1.6e-10 * scale)
                labels = [f"{v:+.{digits}f}".replace("-", "−") for v in expected]
                self.assertEqual([t.get_text() for t in axis.texts], labels)

    def test_reject_missing_or_duplicate_full_population_rows(self):
        full = self.data.query("population == 'all'")
        for bad in (self.data.drop(full.index[0]), pd.concat([self.data, full.iloc[[0]]]),
                    self.data.query("population == 'multiple_criteria'")):
            with self.assertRaises(ValueError):
                alignment_figure(bad)

    def test_reject_wrong_population_size_metric_or_missing_value(self):
        for column, value in (("n_per_run", 1588), ("metric", "pair_accuracy"),
                              ("matched_minus_mismatched", np.nan)):
            bad = self.data.copy()
            bad.loc[bad.dataset.eq("ruverbench") & bad.population.eq("all"), column] = value
            with self.subTest(column=column), self.assertRaises(ValueError):
                alignment_figure(bad)


if __name__ == "__main__":
    unittest.main()

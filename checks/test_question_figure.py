"""Check the supplementary figure against the question and model summaries."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from common import MODELS, ROOT
from make_figures import LABELS, question_flip_figure
from rq1_order import QUESTIONS


class QuestionFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(ROOT / "results/report_pair_flips_by_question.csv")

    def test_points_and_means_by_question_id(self):
        pooled = pd.read_csv(ROOT / "results/report_pair_flips.csv")
        means = pooled.query("metric == 'strict_flips' and estimand == 'rate'").pivot(
            index="model", columns="comparison", values="effect")
        figure = question_flip_figure(self.data.sample(frac=1, random_state=7))
        keys = ["repeat", "criterion_order", "score_order"]
        for axis, model, label in zip(figure.axes, MODELS, LABELS, strict=True):
            with self.subTest(model=model):
                panel = self.data[self.data.model == model].sort_values("question_id")
                self.assertEqual([t.get_text() for t in axis.get_xticklabels()], list(map(str, QUESTIONS)))
                self.assertEqual([c.get_label() for c in axis.collections], keys)
                self.assertEqual([t.get_text() for t in axis.texts],
                                 [label, "Mean", *(f"{means.loc[model, key]:.1%}" for key in keys)])
                for points, key in zip(axis.collections, keys, strict=True):
                    x, y = points.get_offsets().T
                    np.testing.assert_array_equal(np.rint(x), axis.get_xticks())
                    np.testing.assert_allclose(y / 100, panel[f"{key}_rate"], rtol=0, atol=5.1e-11)

    def test_reject_incomplete_or_duplicate_panels(self):
        for bad in (self.data.iloc[:-1], pd.concat([self.data.iloc[1:], self.data.iloc[[1]]]),
                    self.data.assign(observations_per_rate=120)):
            with self.assertRaises(ValueError):
                question_flip_figure(bad)


if __name__ == "__main__":
    unittest.main()

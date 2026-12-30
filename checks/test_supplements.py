"""Exercise the sensitivity calculations and the coverage of archived request counts."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))

from common import ROOT
from multiple_testing import adjust, benjamini_hochberg
from request_diagnostics import LARGE, read_counts, summarize
from rq1_order import holm


class AdjustmentTests(unittest.TestCase):
    def test_unsorted_ties_and_endpoints(self):
        p = np.array([.04, .01, .04, .9])
        np.testing.assert_allclose(holm(p), [.12, .04, .12, .9])
        np.testing.assert_allclose(benjamini_hochberg(p), [.16 / 3, .04, .16 / 3, .9])
        for method in (holm, benjamini_hochberg):
            np.testing.assert_equal(method(np.array([1., 0., 1.])), [1., 0., 1.])

    def setUp(self):
        self.frame = pd.read_csv(ROOT / "results/score_change_pvalues.csv")

    def test_independent_of_row_order_and_other_families(self):
        expected = adjust(self.frame, "score_change")
        changed = self.frame.sample(frac=1, random_state=10)
        mask = changed.comparison.eq("J_minus_T")
        changed.loc[mask, ["draws_le_zero", "draws_ge_zero", "p_raw"]] = [2500, 2500, 1.]
        actual = adjust(changed, "score_change")
        pd.testing.assert_frame_equal(actual.drop(index=changed[mask].index),
                                      expected.drop(index=changed[mask].index))
        self.assertTrue(actual.loc[changed[mask].index, ["p_holm", "p_bh"]].eq(1).all().all())

    def test_reject_incomplete_or_malformed_families(self):
        frame = self.frame
        for bad in (frame.iloc[1:], pd.concat([frame.iloc[1:], frame.iloc[[1]]]),
                    frame.assign(draws=4999), frame.assign(p_raw=0),
                    frame.assign(draws_le_zero=-1), frame.assign(draws_ge_zero=5001),
                    frame.assign(draws_le_zero=1, draws_ge_zero=1)):
            with self.assertRaises(ValueError):
                adjust(bad, "score_change")


class RequestTests(unittest.TestCase):
    def setUp(self):
        self.frame = read_counts()

    def test_shared_requests_count_once(self):
        totals = summarize(self.frame)
        joint = totals[totals.protocol.eq("joint")]
        self.assertEqual(set(joint.dataset), {"aeollm2"})
        self.assertEqual(joint.expected_requests.sum(), 6 * 640 * 2)
        large = totals[totals.model.eq(LARGE) & totals.protocol.ne("order") & totals.protocol.ne("joint")]
        self.assertEqual(set(large.protocol), {"combined_single"})
        self.assertEqual(large.expected_requests.sum(), (3360 + 1461 + 5190) * 4 * 2)

    def test_missing_counters_survive_aggregation(self):
        totals = summarize(self.frame)
        missing = totals[totals.length_terminated.isna()]
        self.assertEqual(len(missing), 5)
        self.assertEqual(missing.expected_requests.sum(), 90664)
        early = totals[totals.batch.eq("E13-A0")]
        self.assertEqual(early.expected_requests.sum(), 26880)
        self.assertTrue(early.length_terminated.eq(0).all())
        fields = ["first_attempt_failures", "first_attempt_valid_rate", "retry_used"]
        self.assertTrue(pd.concat([missing, early])[fields].isna().all().all())

    def test_retry_counts_and_denominators(self):
        rows = self.frame[self.frame.retry_used.gt(0)]
        self.assertEqual(sorted(zip(rows.condition, rows.run, rows.retry_used, strict=True)),
                         [("F_O_matched", "1", 1), ("F_O_matched", "2", 1), ("F_S", "2", 1)])
        totals = summarize(self.frame)
        retry, = totals[totals.retry_used.gt(0)].itertuples()
        self.assertAlmostEqual(retry.first_attempt_valid_rate, 1 - 3 / (5190 * 6))
        self.assertEqual(retry.final_invalid, 0)

    def test_reject_missing_runs_imputed_zeros_and_invalid_counts(self):
        frame = self.frame
        for bad in (frame.iloc[1:], pd.concat([frame, frame.iloc[[1]]]), frame.fillna({"retry_used": 0}),
                    frame.assign(expected_requests=1), frame.assign(valid_requests=0),
                    frame.assign(valid_requests=frame.expected_requests + 1),
                    frame.assign(valid_requests=frame.expected_requests - .5),
                    frame.assign(retry_used=frame.retry_used * 0)):
            with self.assertRaises(ValueError):
                summarize(bad)


if __name__ == "__main__":
    unittest.main()

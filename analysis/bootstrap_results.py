"""Collect the paired-bootstrap tests reported in the manuscript."""
import pandas as pd

from common import save

KEYS = ["dataset", "model", "comparison"]
SUMMARY = ["effect", "ci_low", "ci_high", "draws", "draws_le_zero", "draws_ge_zero", "p_raw"]


def run(output):
    agreement = pd.concat([pd.read_csv(output / f"{name}_agreement.csv")
                           for name in ("order", "surrounding")], ignore_index=True)
    save(output, "human_agreement_pvalues", agreement[KEYS + SUMMARY].sort_values(KEYS))

    order = pd.read_csv(output / "figure1_source.csv").query("measure.str.endswith('_excess')")
    reversal = pd.read_csv(output / "reversal_distances.csv").query("measure == 'F_S_excess'")
    gaps = pd.read_csv(output / "paired_gaps.csv").query("anchor == 'matched_runs' and measure == 'raw'")
    distances = pd.concat([order.rename(columns={"measure": "comparison"}),
                           reversal.rename(columns={"measure": "comparison"}), gaps], ignore_index=True)
    distances = distances.rename(columns={"estimate": "effect"})
    save(output, "score_change_pvalues", distances[KEYS + SUMMARY].sort_values(KEYS))

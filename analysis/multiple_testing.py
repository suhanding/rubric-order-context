"""Post hoc sensitivity of the paired-bootstrap tests to multiple comparisons."""
from itertools import product

import numpy as np
import pandas as pd

from common import DATASETS, MODELS, N
from rq1_order import holm

FAMILIES = {
    "human_agreement": ("criterion_order", "score_order", "T_minus_F_O", "J_minus_F_O",
                        "T_minus_J", "F_S_minus_F_O"),
    "score_change": ("criterion_order_excess", "score_order_excess", "F_S_excess",
                     "T_minus_F_S", "J_minus_T"),
}
ALPHA = .05
METHODS = ("raw", "holm", "bh")


def benjamini_hochberg(p):
    """Take the cumulative minimum from the largest rank and restore input order."""
    order = np.argsort(p)
    scaled = p[order] * len(p) / np.arange(1, len(p) + 1)
    result = np.empty(len(order))
    result[order] = np.minimum(1, np.minimum.accumulate(scaled[::-1])[::-1])
    return result


def adjust(frame, outcome):
    """Recover p-values before CSV rounding. Each comparison has its own 18 tests."""
    keys = ["comparison", "dataset", "model"]
    expected = set(product(FAMILIES[outcome], DATASETS, MODELS))
    if len(frame) != len(expected) or set(frame[keys].itertuples(index=False, name=None)) != expected:
        raise ValueError(f"Require one complete model by dataset grid per {outcome} comparison")
    tails = frame[["draws_le_zero", "draws_ge_zero"]]
    if (not frame.draws.eq(N).all() or not tails.isin(range(N + 1)).all().all()
            or tails.sum(axis=1).lt(N).any()):
        raise ValueError("Inconsistent bootstrap tail counts")
    raw = (2 * (tails.min(axis=1) + 1) / (N + 1)).clip(upper=1)
    if not np.allclose(raw, frame.p_raw, atol=5.1e-11, rtol=0):
        raise ValueError("Stored p-values disagree with bootstrap counts")

    rows = frame[["comparison", "dataset", "model", "effect"]].copy()
    rows.insert(0, "outcome", outcome)
    rows["p_raw"] = raw
    families = rows.groupby("comparison").p_raw
    rows["family_size"] = families.transform("size")
    rows["p_holm"] = families.transform(lambda p: holm(p.to_numpy()))
    rows["p_bh"] = families.transform(lambda p: benjamini_hochberg(p.to_numpy()))
    for method in METHODS:
        rows[method + "_below_05"] = rows["p_" + method].lt(ALPHA)
    return rows.sort_values(keys)


def table(results, destination):
    lines = ["# Sensitivity to multiple comparisons", "",
             "Each row summarizes one family of 18 paired-bootstrap tests across six models and three "
             "datasets. The counts use p < 0.05 before display rounding. Holm targets the family-wise "
             "error rate and Benjamini–Hochberg (BH) targets the false discovery rate. The tests share "
             "datasets, so we present BH as a sensitivity check. Neither adjustment changes the paper's "
             "original tests or pointwise intervals.", "",
             "The [individual results](../results/multiple_testing.csv) give each effect, all three "
             "p-values and the corresponding decisions. Each count below is split into positive and "
             "negative effects in parentheses.", "",
             "| Outcome | Comparison | Raw (+/−) | Holm (+/−) | BH (+/−) |",
             "| --- | --- | ---: | ---: | ---: |"]
    groups = results.groupby(["outcome", "comparison"])
    for outcome, names in FAMILIES.items():
        for name in names:
            part = groups.get_group((outcome, name))
            cells = []
            for method in METHODS:
                effects = part.loc[part[method + "_below_05"], "effect"]
                cells.append(f"{len(effects)} ({effects.gt(0).sum()}/{effects.lt(0).sum()})")
            lines.append("| " + " | ".join([outcome.replace("_", " ").capitalize(), f"`{name}`", *cells]) + " |")

    lines += ["", "## Results by model", "",
              "A plus or minus sign gives the effect direction. **H** passes both Holm and BH, "
              "**B** passes BH only among the adjustments, and **R** passes only the raw test. "
              "A dot means the raw test did not pass. The model columns follow the "
              "[checkpoint table](../README.md#inference-settings).", "",
              "For human agreement, each order reversal is compared with OO. The first five families "
              "correspond to Table 3. F_S uses its own original-order control. For score changes, "
              "excess subtracts repeat variability. The two gap comparisons use absolute changes "
              "from the appropriate F_O control. A positive score-change effect means greater "
              "displacement, independently of agreement with people."]
    for outcome, names in FAMILIES.items():
        lines += ["", "### " + outcome.replace("_", " ").capitalize(), "",
                  "| Comparison | Dataset | Qwen 9B | Qwen 27B | Gemma 12B | Gemma 27B | Llama 8B | Llama 70B |",
                  "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for name in names:
            part = groups.get_group((outcome, name)).set_index(["dataset", "model"])
            for dataset, label in zip(DATASETS, ("AEOLLM-2", "RuVerBench", "HelpSteer2"), strict=True):
                cells = []
                for model in MODELS:
                    row = part.loc[dataset, model]
                    code = "H" if row.holm_below_05 else "B" if row.bh_below_05 else "R"
                    sign = "+" if row.effect > 0 else "−"
                    cells.append(sign + code if row.raw_below_05 else "·")
                lines.append("| " + " | ".join([f"`{name}`", label, *cells]) + " |")
    (destination / "multiple_testing.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def run(results, tables):
    data = pd.concat([adjust(pd.read_csv(results / f"{outcome}_pvalues.csv"), outcome)
                      for outcome in FAMILIES], ignore_index=True)
    data.to_csv(results / "multiple_testing.csv", index=False, float_format="%.10f", lineterminator="\n")
    table(data, tables)

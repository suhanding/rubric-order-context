"""Order sensitivity, report-pair changes and signed position effects."""
from itertools import product

import numpy as np
import pandas as pd

from common import DATA, DATASETS, N, SEED, cluster_means, indices, load, save, stats

CONDITIONS = ("OO", "RO", "OR", "RR")
PAIRS = {
    "repeat": [(f"{c}_1", f"{c}_2") for c in CONDITIONS],
    "criterion_order": [(f"{a}_{r}", f"{b}_{r}") for r in (1, 2) for a, b in (("OO", "RO"), ("OR", "RR"))],
    "score_order": [(f"{a}_{r}", f"{b}_{r}") for r in (1, 2) for a, b in (("OO", "OR"), ("RO", "RR"))],
}
ORDER_SEED = {"aeollm2": 20260928, "ruverbench": 20261026, "helpsteer2": 20261026}


def order_measures(frame):
    measures = {key: sum((frame[left] - frame[right]).abs() for left, right in edges) / len(edges)
                for key, edges in PAIRS.items()}
    for key in ("criterion_order", "score_order"):
        measures[f"{key}_excess"] = measures[key] - measures["repeat"]
    return measures


def axis_test(frame, dataset, difference):
    grouped = frame.assign(delta=difference).groupby("cluster_id").delta
    if dataset == "aeollm2":
        values = grouped.mean().to_numpy()
        null = np.asarray(list(product((-1, 1), repeat=len(values)))) @ values / len(values)
        point = values.mean()
        return point, np.mean(np.abs(null) >= abs(point) - 1e-15)
    values = grouped.sum().to_numpy()
    point = values.sum() / len(frame)
    rng = np.random.default_rng(ORDER_SEED[dataset])
    extreme = 0
    for start in range(0, 49999, 4096):
        count = min(4096, 49999 - start)
        null = rng.choice((-1., 1.), size=(count, len(values))) @ values / len(frame)
        extreme += np.count_nonzero(np.abs(null) >= abs(point) - 1e-15)
    return point, (extreme + 1) / 50000


def holm(pvalues):
    order = np.argsort(pvalues)
    adjusted = np.empty(len(order))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(np.asarray(pvalues)[order] * np.arange(len(order), 0, -1)))
    return adjusted


def report_pairs(output):
    frame = pd.read_csv(DATA / "aeollm2_stats/order_pairs.csv")
    rows = []
    for model, data in frame.groupby("model"):
        ix = indices(10, np.random.default_rng(SEED))
        for metric in ("strict_flips", "tie_created", "tie_resolved", "both_tied"):
            values = {}
            for comparison, group in data.groupby("comparison"):
                counts = group.groupby("question_id")[[metric, "pairs"]].sum()
                assert len(counts) == 10 and counts.pairs.eq(480).all()
                a, b = counts.to_numpy().T
                values[comparison] = np.r_[a.sum()/b.sum(), a[ix].sum(axis=1)/b[ix].sum(axis=1)]
            for comparison, value in values.items():
                info = dict(model=model, comparison=comparison, metric=metric)
                rows.append({**info, "estimand": "rate", **stats(value, "effect")})
                if comparison != "repeat":
                    rows.append({**info, "estimand": "minus_repeat", **stats(value-values["repeat"], "effect")})
    save(output, "report_pair_flips", rows)
    untied = frame.pairs - frame.both_tied - frame.tie_created - frame.tie_resolved
    denominator = np.sqrt((untied + frame.tie_created) * (untied + frame.tie_resolved))
    tau = (untied - 2 * frame.strict_flips) / denominator
    stability = frame.assign(kendall_tau_b=tau).groupby(["model", "comparison"], as_index=False)
    save(output, "report_ranking_stability", stability.kendall_tau_b.mean())


def position_effects(model, full):
    direction = np.sign(full.target_count - 1 - 2 * full.target_index)
    rows = []
    for population, base in (("multiple_criteria", full[full.target_count.gt(1)]), ("full", full)):
        for axis in ("criterion_order", "score_order"):
            for outcome in ("covered", "accuracy"):
                def value(condition):
                    return base[condition] if outcome == "covered" else base[condition].eq(base.label).astype(float)

                change = sum(value(b)-value(a) for a, b in PAIRS[axis]) / len(PAIRS[axis])
                for label in ("all", 0, 1):
                    subset = base if label == "all" else base[base.label.eq(label)]
                    movement = direction.loc[subset.index]
                    for group, mask in (("later_minus_earlier", movement.ne(0)),
                                        ("unmoved_reversal_minus_original", movement.eq(0))):
                        part = subset.loc[mask, ["cluster_id", "source"]].copy()
                        part["effect"] = change.loc[part.index]
                        if group == "later_minus_earlier":
                            part["effect"] *= movement.loc[part.index]
                        draws = cluster_means(part, "ruverbench", ["effect"])[:, 0]
                        rows.append(dict(model=model, population=population, axis=axis, outcome=outcome,
                                         label=label, group=group, targets=len(part),
                                         cases=part.cluster_id.nunique(), **stats(draws, "effect", test=True)))
    return rows


def run(output):
    figure, axes, position = [], [], []
    for dataset in DATASETS:
        for model, full in load("order", dataset, labels=True).groupby("model"):
            frame = full
            if dataset == "ruverbench":
                frame = full[full.target_count.gt(1)]
                assert len(frame) == 1588
                position.extend(position_effects(model, full))
            measures = order_measures(frame)
            draws = cluster_means(frame.assign(**measures), dataset, list(measures),
                                  ORDER_SEED[dataset], encounter_order=dataset == "helpsteer2")
            info = dict(dataset=dataset, model=model)
            figure.extend({**info, "measure": key, **stats(val, test=key.endswith("_excess"))}
                          for key, val in zip(measures, draws.T))
            point, pvalue = axis_test(frame, dataset, measures["score_order"] - measures["criterion_order"])
            axes.append({**info, "estimate": point, "raw_pvalue": pvalue})
    tests = pd.DataFrame(axes)
    tests["holm_by_dataset"] = tests.groupby("dataset").raw_pvalue.transform(holm)
    tests["family_size"] = tests.groupby("dataset").model.transform("size")
    tests["holm_reject_0_05"] = tests.holm_by_dataset.le(.05)
    external = tests.dataset.ne("aeollm2")
    tests.loc[external, "holm_external_combined"] = holm(tests.loc[external, "raw_pvalue"])
    save(output, "axis_tests", tests)
    save(output, "figure1_source", figure)
    save(output, "ruverbench_position_effects", position)
    report_pairs(output)

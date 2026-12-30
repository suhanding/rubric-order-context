"""Absolute human agreement and descriptive contrasts of order alignment."""
from itertools import product

import numpy as np
import pandas as pd

from common import DATA, DATASETS, MODELS, load, save
from rq1_order import CONDITIONS, QUESTIONS

STATS = DATA / "aeollm2_stats"
METRICS = {"aeollm2": "pair_accuracy", "ruverbench": "label_accuracy",
           "helpsteer2": "mean_attribute_spearman"}
SEPARATE_REVERSE = {"qwen3.5-9b", "gemma-3-12b-it"}
LARGE = "llama-3.3-70b-instruct"


def load_reordering_runs():
    """Additional AEOLLM-2 totals. Existing scope counts cover the 70B control and F_S."""
    frame = pd.read_csv(STATS / "reordering_runs.csv")
    rows = frame.set_index(["model", "condition"], verify_integrity=True)
    expected = {}
    for model in MODELS:
        keys = ["F_R"]
        if model != LARGE:
            keys.extend(["F_O_matched", "F_S"])
        if model in SEPARATE_REVERSE:
            keys.append("F_O_full_reverse")
        source = ("recomputed" if model == LARGE else
                  "archived_questions" if model in SEPARATE_REVERSE else "archived_runs")
        expected.update({(model, key): source for key in keys})
    if rows.source.to_dict() != expected or not rows.pairs_per_run.eq(1200).all():
        raise ValueError("Unexpected AEOLLM-2 reordering source or denominator")
    if not rows[["correct_1", "correct_2"]].isin(range(1201)).all().all():
        raise ValueError("Invalid AEOLLM-2 reordering count")
    return rows


def ae_counts():
    """Use only complete report-pair summaries, including the targets outside F_S."""
    totals = {}
    for family, names in (("order", CONDITIONS), ("surrounding", ("J", "T", "F_O"))):
        frame = pd.read_csv(STATS / f"{family}_accuracy.csv")
        expected = {(m, f"{c}_{run}", q) for m, c, run, q in product(MODELS, names, (1, 2), QUESTIONS)}
        if family == "surrounding":
            expected.update((LARGE, f"F_S_{run}", q) for run, q in product((1, 2), QUESTIONS))
        actual = frame.set_index(["model", "condition", "question_id"], verify_integrity=True)
        valid = frame.pair_total.eq(120) & frame.pair_correct.isin(range(121))
        if set(actual.index) != expected or not valid.all():
            raise ValueError(f"Incomplete or invalid {family} question counts")
        counts = frame.groupby(["model", "condition"]).pair_correct.sum()
        for (model, name), first in counts.items():
            if name.endswith("_1"):
                totals[model, name[:-2]] = (first, counts[model, name[:-2] + "_2"], "archived_questions")
    for key, row in load_reordering_runs().iterrows():
        totals[key] = (row.correct_1, row.correct_2, row.source)
    return totals


def external_metrics(dataset, frame, columns):
    """Evaluate each run separately. Average ranks give tied scores their midranks."""
    maximum = {"ruverbench": 1, "helpsteer2": 4}[dataset]
    if not frame[[*columns, "label"]].isin(range(maximum + 1)).all().all():
        raise ValueError(f"Missing or invalid scores for {dataset}")
    if frame.duplicated(["record_id", "target_id"]).any():
        raise ValueError(f"Duplicate {dataset} observation")
    if dataset == "ruverbench":
        return frame[columns].eq(frame.label, axis=0).mean()
    groups = frame.groupby("target_id")
    if len(groups) != 5 or not groups.size().eq(frame.record_id.nunique()).all():
        raise ValueError("Require the same five attributes for every HelpSteer2 response")
    correlations = []
    for _, part in groups:
        ranks = part[[*columns, "label"]].rank(method="average")
        if ranks.nunique().lt(2).any():
            raise ValueError("Undefined attribute correlation for a constant ranking")
        correlations.append(ranks[columns].corrwith(ranks.label))
    values = pd.DataFrame(correlations)
    if not np.isfinite(values.to_numpy()).all():
        raise ValueError("Undefined attribute correlation")
    return values.mean()


def designs(dataset, model):
    # The AEOLLM-2 70B controls and F_S are already in surrounding_accuracy.csv.
    control = "F_O" if dataset == "aeollm2" and model == LARGE else "F_O_matched"
    separate = dataset == "aeollm2" and model in SEPARATE_REVERSE
    return {
        "order": {name: name for name in CONDITIONS},
        "scope": {name: name for name in ("J", "T", "F_O")},
        "fixed_target": {"F_O": control, "F_S": "F_S"},
        "full_reversal": {"F_O": "F_O_full_reverse" if separate else control, "F_R": "F_R"},
    }


def levels(dataset, model, order, scope, totals):
    mapping = designs(dataset, model)
    for family, frame in (("order", order), ("surrounding", scope)):
        selected = {d: keys for d, keys in mapping.items() if (d == "order") == (family == "order")}
        n = 1200 if dataset == "aeollm2" else len(frame)
        if dataset != "aeollm2":
            inputs = sorted({v for keys in selected.values() for v in keys.values()})
            metrics = external_metrics(dataset, frame, [f"{c}_{i}" for c in inputs for i in (1, 2)])
        for design, keys in selected.items():
            for condition, key in keys.items():
                if dataset == "aeollm2":
                    a, b, source = totals[model, key]
                    first, second = a / n, b / n
                else:
                    first, second = metrics[key + "_1"], metrics[key + "_2"]
                    source = "scores_and_labels"
                    a, b = (round(first * n), round(second * n)) if dataset == "ruverbench" else (None, None)
                yield dict(dataset=dataset, model=model, design=design, condition=condition,
                           input_condition=key, metric=METRICS[dataset], n_per_run=n,
                           correct_1=a, correct_2=b, run_1=first, run_2=second,
                           mean_agreement=(first + second) / 2, source=source)


def alignment(values):
    """Average condition-level estimates with equal weights on the two diagonals."""
    matched = (values["OO"] + values["RR"]) / 2
    mismatched = (values["RO"] + values["OR"]) / 2
    return dict(**values, matched=matched, mismatched=mismatched, matched_minus_mismatched=matched - mismatched)


def run(output):
    totals = ae_counts()
    rows, contrasts, scores = [], [], []
    for dataset in DATASETS:
        ordered = load("order", dataset, labels=True)
        surrounding = load("surrounding", dataset, labels=True)
        for model in MODELS:
            order = ordered[ordered.model.eq(model)]
            scope = surrounding[surrounding.model.eq(model)]
            if dataset != "aeollm2" and not scope.surrounding_active.all():
                raise ValueError(f"Unexpected ineligible target in {dataset} scoring scope")
            block = list(levels(dataset, model, order, scope, totals))
            rows.extend(block)
            info = dict(dataset=dataset, model=model)
            values = {r["condition"]: r["mean_agreement"] for r in block if r["design"] == "order"}
            contrasts.append(dict(**info, population="all", metric=METRICS[dataset],
                                  n_per_run=1200 if dataset == "aeollm2" else len(order), **alignment(values)))
            if dataset == "ruverbench":
                order = order[order.target_count.gt(1)]
                rates = external_metrics(dataset, order, [f"{c}_{i}" for c in CONDITIONS for i in (1, 2)])
                values = {c: (rates[c + "_1"] + rates[c + "_2"]) / 2 for c in CONDITIONS}
                contrasts.append(dict(**info, population="multiple_criteria", metric=METRICS[dataset],
                                      n_per_run=len(order), **alignment(values)))
            # Score levels use the same populations and question weights as Figure 1.
            means = {}
            for c in CONDITIONS:
                per_target = (order[c + "_1"] + order[c + "_2"]) / 2
                if dataset == "aeollm2":
                    per_target = per_target.groupby(order.cluster_id).mean()
                means[c] = per_target.mean()
            scores.append(dict(**info, targets_per_run=len(order), **alignment(means)))
    save(output, "agreement_levels", pd.DataFrame(rows).astype({"correct_1": "Int64", "correct_2": "Int64"}))
    save(output, "order_alignment", contrasts)
    save(output, "order_score_levels", scores)

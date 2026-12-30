"""Descriptive OO to RR changes with criterion and score orders aligned."""
from itertools import product

import pandas as pd

from common import DATA, MODELS, load, save
from rq1_order import PAIR_METRICS, QUESTIONS, validate_pair_counts

TRANSITIONS = ["flipped_to_correct", "flipped_to_wrong", "flipped_human_tie",
               "all_to_correct", "all_to_wrong"]
RUNS = [("OO_1", "RR_1"), ("OO_2", "RR_2")]


def matched_pair_totals(pairs, accuracy):
    """Cross-check the two runs separately before pooling report-pair events."""
    keys = ["model", "question_id"]
    expected = {(m, q, left, right) for m, q in product(MODELS, QUESTIONS)
                for left, right in RUNS}
    validate_pair_counts(pairs, keys + ["left", "right"], expected, TRANSITIONS)

    flips = pairs.flipped_to_correct + pairs.flipped_to_wrong + pairs.flipped_human_tie
    if not flips.eq(pairs.strict_flips).all():
        raise ValueError("Strict flip outcomes must partition the flips")
    # Any additional change in correctness must create or resolve a tie.
    gained = pairs.all_to_correct - pairs.flipped_to_correct
    lost = pairs.all_to_wrong - pairs.flipped_to_wrong
    if (gained.lt(0) | lost.lt(0) | (gained + lost).gt(pairs.tie_created + pairs.tie_resolved)).any():
        raise ValueError("Correctness transitions disagree with flip and tie counts")

    data = pairs.copy()
    for side, condition in (("left", "OO"), ("right", "RR")):
        counts = accuracy.rename(columns={"condition": side, "pair_correct": condition + "_correct"})
        data = data.merge(counts, on=keys + [side], how="left", validate="one_to_one")
        valid_total = data.pop("pair_total").eq(data.pairs)
        if not valid_total.all() or not data[condition + "_correct"].isin(range(121)).all():
            raise ValueError(f"Missing or invalid {condition} accuracy counts")
    if (data.all_to_wrong.gt(data.OO_correct) | data.all_to_correct.gt(data.pairs - data.OO_correct) |
            (data.all_to_correct - data.all_to_wrong).ne(data.RR_correct - data.OO_correct)).any():
        raise ValueError("OO to RR transitions disagree with question-level accuracy")

    columns = ["pairs", *PAIR_METRICS, *TRANSITIONS, "OO_correct", "RR_correct"]
    totals = data.groupby("model", as_index=False)[columns].sum().rename(columns={"pairs": "pair_observations"})
    totals["strict_flip_rate"] = totals.strict_flips / totals.pair_observations
    for condition in ("OO", "RR"):
        totals[condition + "_accuracy"] = totals[condition + "_correct"] / totals.pair_observations
    return totals


def score_changes(dataset, frame):
    """On a binary scale the mean absolute change is the fraction that changed."""
    if dataset == "ruverbench":
        frame = frame[frame.target_count.gt(1)]
    maximum = {"ruverbench": 1, "helpsteer2": 4}[dataset]
    scores = frame[[col for run in RUNS for col in run]].astype(float)
    if not scores.isin(range(maximum + 1)).all().all():
        raise ValueError(f"Missing or invalid {dataset} scores")
    if frame.duplicated(["model", "record_id", "target_id"]).any():
        raise ValueError(f"Duplicate {dataset} target")
    change = sum((scores[left] - scores[right]).abs() for left, right in RUNS)
    for model, group in change.groupby(frame.model):
        observations = len(group) * len(RUNS)
        yield dict(dataset=dataset, model=model, targets_per_run=len(group), observations=observations,
                   absolute_change_sum=int(group.sum()), mean_absolute_change=group.sum() / observations)


def run(output):
    inputs = DATA / "aeollm2_stats"
    totals = matched_pair_totals(pd.read_csv(inputs / "matched_order_pairs.csv"),
                                 pd.read_csv(inputs / "order_accuracy.csv"))
    save(output, "matched_order_pairs", totals)
    rows = [row for dataset in ("ruverbench", "helpsteer2")
            for row in score_changes(dataset, load("order", dataset))]
    save(output, "matched_order_scores", rows)

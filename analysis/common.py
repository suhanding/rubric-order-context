"""Numeric inputs and paired cluster resampling."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATASETS = ("aeollm2", "ruverbench", "helpsteer2")
MODELS = ("qwen3.5-9b", "qwen3.5-27b", "gemma-3-12b-it", "gemma-3-27b-it",
          "llama-3.1-8b-instruct", "llama-3.3-70b-instruct")
N = 5000
SEED = 20261107
SOURCE_ORDER = ("DRB2", "RB", "RR")


def load(family, dataset, labels=False):
    frame = pd.read_csv(DATA / family / f"{dataset}.csv.gz")
    if labels and dataset != "aeollm2":
        keys = ["cluster_id" if dataset == "ruverbench" else "record_id", "target_id"]
        suffix = ".csv" if dataset == "ruverbench" else ".csv.gz"
        gold = pd.read_csv(DATA / f"{dataset}_labels{suffix}")
        frame = frame.merge(gold, on=keys, how="left", validate="many_to_one", sort=False)
        if frame.label.isna().any():
            raise ValueError(f"Missing labels for {dataset}")
    return frame


def save(output, name, rows):
    pd.DataFrame(rows).to_csv(output / f"{name}.csv", index=False, float_format="%.10f")


def stats(values, field="estimate", *, test=False):
    if not np.isfinite(values).all():
        raise ValueError("Non-finite bootstrap result")
    low, high = np.quantile(values[1:], [.025, .975])
    result = {field: values[0], "ci_low": low, "ci_high": high}
    if test:
        draws = values[1:]
        le_zero = int(np.count_nonzero(draws <= 1e-12))
        ge_zero = int(np.count_nonzero(draws >= -1e-12))
        result.update(draws=len(draws), draws_le_zero=le_zero, draws_ge_zero=ge_zero,
                      p_raw=min(1, 2 * (min(le_zero, ge_zero) + 1) / (len(draws) + 1)))
    return result


def indices(size, rng):
    return rng.integers(size, size=(N, size))


def cluster_layout(frame, dataset, encounter_order=False):
    keys = ["source", "cluster_id"] if dataset == "ruverbench" else ["cluster_id"]
    order = frame[keys].drop_duplicates()
    if not encounter_order:
        order = order.sort_values(keys)
    clusters = pd.MultiIndex.from_frame(order)
    codes = clusters.get_indexer(pd.MultiIndex.from_frame(frame[keys]))
    if dataset == "ruverbench":
        sources = order.source.to_numpy()
        strata = [np.flatnonzero(sources == source) for source in SOURCE_ORDER if source in sources]
    else:
        strata = [np.arange(len(order))]
    return codes, strata


def samples(strata, rng, *, style="blocked"):
    """Return each cluster's multiplicity in the observed data and every draw."""
    weights = np.zeros((N + 1, sum(map(len, strata))))
    weights[0] = 1
    if style == "interleaved" and len(strata) > 1:
        # Preserve the historical draw order across strata.
        selected = [[rng.integers(len(s), size=len(s)) for s in strata] for _ in range(N)]
        for part, stratum in zip(zip(*selected), strata):
            np.add.at(weights, (np.arange(1, N + 1)[:, None], stratum[np.asarray(part)]), 1)
    else:
        for stratum in strata:
            if style == "multinomial":
                weights[1:, stratum] = rng.multinomial(
                    len(stratum), np.full(len(stratum), 1 / len(stratum)), size=N)
            else:
                np.add.at(weights, (np.arange(1, N + 1)[:, None],
                                   stratum[indices(len(stratum), rng)]), 1)
    return weights


def cluster_means(frame, dataset, columns, seed=SEED, *, style="blocked", encounter_order=False):
    codes, strata = cluster_layout(frame, dataset, encounter_order)
    weights = samples(strata, np.random.default_rng(seed), style=style)
    counts = np.bincount(codes, minlength=weights.shape[1])
    sums = np.column_stack([np.bincount(codes, weights=frame[col], minlength=len(counts))
                            for col in columns])
    if dataset == "aeollm2":
        sums = sums / counts[:, None]
        counts = np.ones(len(counts))
    return (weights @ sums) / (weights @ counts)[:, None]


def repeat_mean(metrics, condition):
    return (metrics[f"{condition}_1"] + metrics[f"{condition}_2"]) / 2

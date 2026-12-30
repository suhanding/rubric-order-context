"""Human agreement from public labels and per-question pair counts."""
import numpy as np
import pandas as pd

from agreement_levels import load_reordering_runs
from common import (DATA, DATASETS, MODELS, N, SEED, cluster_layout, indices, load,
                    repeat_mean, samples, save, stats)
from rq1_order import ORDER_SEED, QUESTIONS

SCOPE_COMPARISONS = {"J_minus_F_O": ("J", "F_O"), "T_minus_F_O": ("T", "F_O"),
                     "T_minus_J": ("T", "J")}
ORDER_COMPARISONS = {"criterion_order": ("RO", "OO"), "score_order": ("OR", "OO")}


def quality(frame, dataset, columns, weights, codes):
    if dataset == "ruverbench":
        total = weights @ np.bincount(codes, minlength=weights.shape[1])
        return {col: (weights @ np.bincount(codes, weights=frame[col].eq(frame.label),
                                           minlength=weights.shape[1])) / total for col in columns}
    result = {col: np.zeros(len(weights)) for col in columns}
    for _, block in frame.assign(cluster_code=codes).groupby("target_id"):
        y = block.label.to_numpy(int)
        for col in columns:
            x = block[col].to_numpy(int)
            counts = np.zeros((weights.shape[1], 25))
            np.add.at(counts, (block.cluster_code.to_numpy(), x * 5 + y), 1)
            joint = (weights @ counts).reshape(-1, 5, 5)
            nx, ny = joint.sum(axis=2), joint.sum(axis=1)
            total = nx.sum(axis=1, keepdims=True)
            rx = nx.cumsum(axis=1) - (nx + total) / 2
            ry = ny.cumsum(axis=1) - (ny + total) / 2
            numerator = (joint * rx[:, :, None] * ry[:, None, :]).sum(axis=(1, 2))
            denominator = np.sqrt((nx * rx**2).sum(axis=1) * (ny * ry**2).sum(axis=1))
            result[col] += numerator / denominator / 5
    return result


def external(frame, dataset, conditions, rng, *, style="blocked", encounter_order=False):
    codes, strata = cluster_layout(frame, dataset, encounter_order)
    weights = samples(strata, rng, style=style)
    return quality(frame, dataset, [f"{c}_{r}" for c in conditions for r in (1, 2)], weights, codes)


def count_quality(frame, ix):
    result = {}
    for condition, block in frame.groupby("condition"):
        correct, total = block.sort_values("question_id")[["pair_correct", "pair_total"]].to_numpy().T
        assert len(correct) == 10 and (total == 120).all()
        result[condition] = np.r_[correct.sum()/total.sum(), correct[ix].sum(axis=1)/total[ix].sum(axis=1)]
    return result


def contrast(metrics, candidate, reference):
    after, before = (repeat_mean(metrics, c) for c in (candidate, reference))
    return dict(reference_quality=before[0], changed_quality=after[0], **stats(after - before, "effect", test=True))


def run(output):
    order_counts = pd.read_csv(DATA / "aeollm2_stats/order_accuracy.csv")
    scope_counts = pd.read_csv(DATA / "aeollm2_stats/surrounding_accuracy.csv")
    reordering_counts = pd.read_csv(DATA / "aeollm2_stats/surrounding_order_accuracy.csv")
    runs = load_reordering_runs()
    ae_rng = np.random.default_rng(20261018)
    external_rng = np.random.default_rng(20261019)
    order_rows, scope_rows, transitions = [], [], []
    # Preserve the original model order for the shared surrounding-order random streams.
    surrounding_model_order = (0, 2, 4, 1, 3, 5)
    for dataset in DATASETS:
        ordered = load("order", dataset, labels=True)
        surrounding = load("surrounding", dataset, labels=True)
        for i in surrounding_model_order:
            model = MODELS[i]
            info = dict(dataset=dataset, model=model)
            order = ordered[ordered.model.eq(model)]
            scope = surrounding[surrounding.model.eq(model)]
            scope_seed = SEED + 100 * DATASETS.index(dataset) + i
            if dataset == "aeollm2":
                scope_metrics = count_quality(scope_counts[scope_counts.model.eq(model)],
                                              indices(10, np.random.default_rng(scope_seed)))
                order_rng = np.random.default_rng(SEED if model == MODELS[-1] else 20261106 + 3000 + i)
                order_metrics = order_counts[order_counts.model.eq(model)]
                metrics = count_quality(order_metrics, indices(10, order_rng))
                for name, pair in ORDER_COMPARISONS.items():
                    order_rows.append(dict(**info, comparison=name, **contrast(metrics, *pair)))
                    if model != MODELS[-1]:
                        metrics = count_quality(order_metrics, indices(10, order_rng))
            else:
                order = order.sort_values(["record_id", "cluster_id", "source", "target_id"])
                metrics = external(order, dataset, ("OO", "RO", "OR"), np.random.default_rng(ORDER_SEED[dataset]),
                                   style="interleaved", encounter_order=True)
                order_rows.extend(dict(**info, comparison=name, **contrast(metrics, *pair))
                                  for name, pair in ORDER_COMPARISONS.items())
                scope_metrics = external(scope, dataset, ("J", "F_O", "T"), np.random.default_rng(
                    SEED if dataset == "helpsteer2" else scope_seed))
            for name, (candidate, reference) in SCOPE_COMPARISONS.items():
                scope_rows.append(dict(**info, comparison=name, **contrast(scope_metrics, candidate, reference)))
                if dataset == "ruverbench":
                    a, b = (scope[[f"{c}_1", f"{c}_2"]].to_numpy() == scope.label.to_numpy()[:, None]
                            for c in (candidate, reference))
                    transitions.append(dict(**info, comparison=name, denominator=a.size,
                                            corrected=int((a & ~b).sum()), harmed=int((~a & b).sum()),
                                            accuracy_difference=(a.sum() - b.sum()) / a.size))
            if dataset == "aeollm2" and model != MODELS[-1]:
                # Keep the original question-level paired bootstrap. Run totals supply
                # absolute levels without reconstructing missing question-specific levels.
                by_q = reordering_counts[reordering_counts.model.eq(model)].sort_values("question_id")
                pair_counts = runs.loc[model, ["correct_1", "correct_2"]].sum(axis=1)
                before, after = pair_counts["F_O_matched"], pair_counts["F_S"]
                if tuple(by_q.question_id) != QUESTIONS or by_q.net_correct_pairs.sum() != after - before:
                    raise ValueError(f"Inconsistent AEOLLM-2 reordering totals for {model}")
                delta = by_q.net_correct_pairs.to_numpy() / 240
                ix = indices(10, ae_rng)
                reordering = stats(np.r_[delta.mean(), delta[ix].mean(axis=1)], "effect", test=True)
                reordering.update(reference_quality=before / 2400, changed_quality=after / 2400)
                # Advance through the other metrics and full-list comparison in the original analysis.
                ae_rng.integers(10, size=(5, N, 10))
            else:
                scope = scope[scope.surrounding_active] if model != MODELS[-1] else scope
                if dataset == "aeollm2":
                    metrics = scope_metrics
                    reference = "F_O"
                else:
                    reference = "F_O_matched" if model != MODELS[-1] else "F_O"
                    rng = external_rng if model != MODELS[-1] else np.random.default_rng(
                        SEED if dataset == "helpsteer2" else scope_seed)
                    style = "multinomial" if model != MODELS[-1] else "blocked"
                    metrics = external(scope, dataset, ("F_S", reference), rng, style=style)
                reordering = contrast(metrics, "F_S", reference)
            scope_rows.append(dict(**info, comparison="F_S_minus_F_O", **reordering))
    save(output, "order_agreement", order_rows)
    save(output, "surrounding_agreement", scope_rows)
    save(output, "ruverbench_error_transitions", transitions)

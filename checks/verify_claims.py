"""Assert the manuscript's empirical numbers at their displayed precision."""
from decimal import Decimal, ROUND_HALF_UP
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"


def read(name):
    return pd.read_csv(RESULTS / f"{name}.csv")


def rounded(value, digits, multiplier=1):
    return float((Decimal(str(value)) * multiplier).quantize(Decimal(1).scaleb(-digits),
                                                            rounding=ROUND_HALF_UP))


def span(values, expected, *, multiplier=1, digits=1):
    observed = [rounded(f(values), digits, multiplier) for f in (min, max)]
    assert observed == list(expected), (observed, expected)


def signs(frame):
    assert frame.p_raw.between(0, 1).all()
    significant = frame.p_raw.lt(.05)
    effect = frame["effect"] if "effect" in frame else frame["estimate"]
    return int((significant & effect.gt(0)).sum()), int((significant & effect.lt(0)).sum())


def design():
    datasets = read("datasets_source")
    assert datasets[["targets", "fixed_target", "clusters", "records"]].values.tolist() == [
        [3360, 3200, 10, 160], [1615, 1461, 284, 284], [5190, 5190, 519, 1038]]
    assert datasets.scale.tolist() == ["0–10", "binary", "0–4"]
    assert datasets.bootstrap_draws.eq(5000).all()
    order = read("design_source").set_index("condition")
    assert order.to_dict("index") == {
        "OO": {"criteria_shown": "1 2 3 4 5 6", "scores_requested": "1 2 3 4 5 6"},
        "RO": {"criteria_shown": "6 5 4 3 2 1", "scores_requested": "1 2 3 4 5 6"},
        "OR": {"criteria_shown": "1 2 3 4 5 6", "scores_requested": "6 5 4 3 2 1"},
        "RR": {"criteria_shown": "6 5 4 3 2 1", "scores_requested": "6 5 4 3 2 1"},
        "J": {"criteria_shown": "1 2 3 4 5 6", "scores_requested": "1 2 3 4 5 6"},
        "F_O": {"criteria_shown": "1 2 3 4 5 6", "scores_requested": "3"},
        "F_S": {"criteria_shown": "2 1 3 6 5 4", "scores_requested": "3"},
        "F_R": {"criteria_shown": "6 5 4 3 2 1", "scores_requested": "3"},
        "T": {"criteria_shown": "3", "scores_requested": "3"},
    }
    counts = pd.read_csv(ROOT / "data/aeollm2_stats/order_accuracy.csv")
    assert counts.groupby(["model", "condition"]).pair_total.sum().eq(1200).all()
    assert counts.pair_total.eq(120).all() and 16 * 15 // 2 == 120
    ruver = pd.read_csv(ROOT / "data/order/ruverbench.csv.gz").groupby("model").target_count
    assert ruver.apply(lambda n: n.eq(1).sum()).eq(27).all()
    assert ruver.apply(lambda n: n.gt(1).sum()).eq(1588).all()


def order():
    frame = read("figure1_source")
    assert frame.groupby(["dataset", "measure"]).size().eq(6).all()
    assert signs(frame[frame.measure.str.endswith("_excess")]) == (36, 0)
    ruver = frame[frame.dataset.eq("ruverbench")].groupby("measure").estimate
    span(ruver.get_group("criterion_order"), (6.3, 22.7), multiplier=100)
    span(ruver.get_group("score_order"), (4.8, 20.9), multiplier=100)
    assert round(100 * ruver.get_group("repeat").max(), 1) == .5
    axes = read("axis_tests")
    assert axes.assign(larger=axes.estimate.gt(0)).groupby("dataset").larger.sum().to_dict() == {
        "aeollm2": 6, "ruverbench": 0, "helpsteer2": 3}
    flips = read("report_pair_flips").query('metric == "strict_flips"')
    # Intervals for pooled differences are separate from the descriptive question counts.
    excess = flips[flips.estimand.eq("minus_repeat")]
    assert len(excess) == 12 and excess.ci_low.gt(0).all()
    rates = flips[flips.estimand.eq("rate")]
    for comparison, expected in (("repeat", (.2, 5.5)), ("criterion_order", (6.1, 37.8)),
                                 ("score_order", (7.4, 39.0))):
        span(rates[rates.comparison.eq(comparison)].effect, expected, multiplier=100)
    llama = rates[rates.model.eq("llama-3.1-8b-instruct")].set_index("comparison").effect
    assert round(llama["repeat"] * 100, 1) == .2
    assert llama[["criterion_order", "score_order"]].gt(.37).all()
    tau = read("report_ranking_stability").query('model == "llama-3.1-8b-instruct"').set_index("comparison")
    assert tau.kendall_tau_b.round(3).to_dict() == {"repeat": .995, "criterion_order": .227, "score_order": .200}
    agreement = read("order_agreement")
    ruver = agreement[agreement.dataset.eq("ruverbench")]
    assert len(ruver) == 12 and ruver.effect.lt(0).all() and signs(ruver) == (0, 11)
    span(-ruver.effect, (1.3, 9.6), multiplier=100)
    others = agreement[agreement.dataset.ne("ruverbench")]
    assert len(others) == 24 and signs(others) == (4, 1)
    position = read("ruverbench_position_effects").query(
        'population == "multiple_criteria" and group == "later_minus_earlier"')
    criterion = position[position.axis.eq("criterion_order")]
    for outcome, sign, expected in (("covered", 1, (2.4, 5.6)), ("accuracy", -1, (1.7, 4.9))):
        all_labels = criterion[criterion.label.eq("all") & criterion.outcome.eq(outcome)]
        significant = all_labels[all_labels.p_raw.lt(.05) & (sign * all_labels.effect).gt(0)]
        assert len(all_labels) == 6 and len(significant) == 5
        span(sign * significant.effect, expected, multiplier=100)
    accuracy = criterion[criterion.outcome.eq("accuracy")]
    assert signs(accuracy[accuracy.label.eq("0")]) == (0, 5)
    assert signs(accuracy[accuracy.label.eq("1")])[1] == 0
    later = position.query('axis == "score_order" and label == "all"')
    assert signs(later[later.outcome.eq("covered")]) == (0, 2)
    assert signs(later[later.outcome.eq("accuracy")]) == (1, 1)


def question_flips():
    frame = read("report_pair_flips_by_question")
    inputs = pd.read_csv(ROOT / "data/aeollm2_stats/order_accuracy.csv")
    keys = ["model", "question_id"]
    assert len(frame) == 60 and not frame.duplicated(keys).any()
    assert set(zip(frame.model, frame.question_id)) == set(zip(inputs.model, inputs.question_id))
    assert frame.observations_per_rate.eq(480).all()
    for axis in ("criterion_order", "score_order"):
        assert frame[axis + "_flips"].gt(frame.repeat_flips).all()

    rates = read("report_pair_flips").query('metric == "strict_flips" and estimand == "rate"')
    pooled = rates.pivot(index="model", columns="comparison", values="effect")
    assert pooled.shape == (6, 3)
    for comparison in ("repeat", "criterion_order", "score_order"):
        counts = frame[comparison + "_flips"]
        np.testing.assert_allclose(frame[comparison + "_rate"], counts / 480, rtol=0, atol=5.1e-11)
        totals = counts.groupby(frame.model).sum().reindex(pooled.index)
        np.testing.assert_allclose(pooled[comparison], totals / 4800, rtol=0, atol=5.1e-11)


def matched_order():
    pairs = read("matched_order_pairs").set_index("model", verify_integrity=True)
    models = set(read("report_pair_flips").model)
    assert len(pairs) == 6 and set(pairs.index) == models and pairs.pair_observations.eq(2400).all()
    for count, rate in (("strict_flips", "strict_flip_rate"), ("OO_correct", "OO_accuracy"),
                        ("RR_correct", "RR_accuracy")):
        np.testing.assert_allclose(pairs[rate], pairs[count] / 2400, rtol=0, atol=5.1e-11)
    span(pairs.strict_flip_rate, (7.3, 35.9), multiplier=100)
    llama = pairs.loc["llama-3.1-8b-instruct"]
    assert [rounded(llama[c], 1, 100) for c in ("strict_flip_rate", "OO_accuracy", "RR_accuracy")] == [
        35.9, 59.6, 60.7]

    scores = read("matched_order_scores")
    assert len(scores) == 12
    for dataset, n in (("ruverbench", 1588), ("helpsteer2", 5190)):
        rows = scores[scores.dataset.eq(dataset)]
        assert set(rows.model) == models and rows.targets_per_run.eq(n).all() and rows.observations.eq(2 * n).all()
        np.testing.assert_allclose(rows.mean_absolute_change, rows.absolute_change_sum / (2 * n),
                                   rtol=0, atol=5.1e-11)
    changes = scores.groupby("dataset").mean_absolute_change
    span(changes.get_group("ruverbench"), (6.5, 20.3), multiplier=100)
    span(changes.get_group("helpsteer2"), (.21, .45), digits=2)


def surrounding():
    figure = read("figure2_source")
    assert figure.groupby(["dataset", "measure"]).size().eq(6).all()
    raw = figure.groupby(["dataset", "measure"]).estimate
    levels = figure.pivot(index=["dataset", "model"], columns="measure", values="estimate")
    assert len(levels) == 18 and levels.J_raw.gt(levels.F_S_raw).all()
    span(raw.get_group(("ruverbench", "F_S_raw")), (6.6, 13.8), multiplier=100)
    assert round(100 * raw.get_group(("ruverbench", "F_O_matched_repeat")).max(), 1) == .6
    for ds, t_range, j_range, multiplier, digits in (
        ("ruverbench", (11.3, 22.3), (13.6, 29.9), 100, 1),
        ("aeollm2", (.23, .73), (.40, .79), 1, 2),
        ("helpsteer2", (.19, .37), (.20, .44), 1, 2),
    ):
        span(raw.get_group((ds, "T_raw")), t_range, multiplier=multiplier, digits=digits)
        span(raw.get_group((ds, "J_raw")), j_range, multiplier=multiplier, digits=digits)
    ratios = read("reversal_ratios").groupby("dataset").F_S_over_F_R
    for ds, expected in (("aeollm2", (56, 62)), ("ruverbench", (59, 78)), ("helpsteer2", (25, 53))):
        span(ratios.get_group(ds), expected, multiplier=100, digits=0)
    distances = read("score_distances").query('anchor == "matched_runs"')
    excess = distances[distances.measure.str.endswith("_excess")]
    assert len(excess) == 54 and excess.ci_low.gt(0).all()
    gaps = read("paired_gaps").query('anchor == "matched_runs" and measure == "raw"')
    assert signs(gaps[gaps.comparison.eq("T_minus_F_S")]) == (18, 0)
    joint = gaps[gaps.comparison.eq("J_minus_T")]
    assert len(joint) == 18 and joint.estimate.gt(0).sum() == 15 and signs(joint) == (13, 2)


def agreement():
    display = read("agreement_display")
    assert len(display) == 90 and not display.duplicated(["dataset", "model", "comparison"]).any()
    expected = pd.read_csv(ROOT / "checks/agreement_expected.csv")
    pd.testing.assert_frame_equal(display[expected.columns], expected)
    assert display[["effect", "ci_low", "ci_high"]].notna().all().all()
    assert display.bold.eq(display.p_raw.lt(.05)).all()
    frame = read("surrounding_agreement")
    assert frame.groupby("comparison").size().eq(18).all()
    for comparison, expected in (("J_minus_F_O", (5, 1)), ("T_minus_F_O", (10, 0)),
                                 ("T_minus_J", (5, 2)), ("F_S_minus_F_O", (2, 1))):
        assert signs(frame[frame.comparison.eq(comparison)]) == expected
    reordering = frame[frame.comparison.eq("F_S_minus_F_O")]
    assert signs(reordering[reordering.dataset.eq("ruverbench")]) == (2, 0)
    assert signs(reordering[reordering.dataset.eq("helpsteer2")]) == (0, 1)
    ruver = frame[frame.dataset.eq("ruverbench")].set_index(["model", "comparison"])
    gemma = ruver.loc["gemma-3-27b-it"]
    levels = [gemma.loc["T_minus_F_O", "reference_quality"], gemma.loc["T_minus_F_O", "changed_quality"],
              gemma.loc["T_minus_J", "reference_quality"]]
    assert [rounded(value, 1, 100) for value in levels] == [44.9, 61.8, 65.7]
    span(ruver.xs("T_minus_F_O", level="comparison").effect, (3.9, 16.9), multiplier=100)
    assert round(ruver.loc[("gemma-3-27b-it", "J_minus_F_O"), "effect"] * 100, 1) == 20.9
    assert round(ruver.loc[("gemma-3-12b-it", "T_minus_J"), "effect"] * 100, 1) == 11.6
    for condition, expected in (("T_minus_J", [-4.0, -6.7, -1.3]), ("T_minus_F_O", [16.9, 14.1, 19.8])):
        observed = ruver.loc[("gemma-3-27b-it", condition), ["effect", "ci_low", "ci_high"]]
        np.testing.assert_array_equal(np.round(observed.astype(float) * 100, 1), expected)
    rates = read("ruverbench_label_rates").set_index(["model", "human_label", "measure"])
    for model, label, expected in (("qwen3.5-9b", 1, [88.4, 34.8, 78.1]),
                                   ("gemma-3-27b-it", 0, [52.7, 88.0, 61.2])):
        observed = [round(100 * rates.loc[(model, label, c), "estimate"], 1) for c in ("J", "F_O", "T")]
        assert observed == expected


def supplemental_agreement():
    """Reconcile all absolute levels with the paper's paired contrasts."""
    levels = read("agreement_levels")
    keys = ["dataset", "model"]
    assert len(levels) == 198 and not levels.duplicated(keys + ["design", "condition"]).any()
    assert levels.groupby(keys).size().eq(11).all()
    np.testing.assert_allclose(levels.mean_agreement, (levels.run_1 + levels.run_2) / 2, rtol=0, atol=1.1e-10)
    for dataset, n_order, n_scope in (("aeollm2", 1200, 1200), ("ruverbench", 1615, 1461),
                                      ("helpsteer2", 5190, 5190)):
        d = levels[levels.dataset.eq(dataset)]
        assert len(d) == 66 and d.n_per_run.eq(np.where(d.design.eq("order"), n_order, n_scope)).all()
        for r in (1, 2):
            correct = d[f"correct_{r}"]
            if dataset == "helpsteer2":
                assert correct.isna().all() and d[f"run_{r}"].between(-1, 1).all()
            else:
                assert correct.between(0, d.n_per_run).all()
                np.testing.assert_allclose(correct / d.n_per_run, d[f"run_{r}"], atol=5.1e-11, rtol=0)
    computed = levels[levels.source.eq("recomputed")]
    assert computed[keys + ["condition", "correct_1", "correct_2"]].values.tolist() == [
        ["aeollm2", "llama-3.3-70b-instruct", "F_R", 777, 780]]
    wide = levels.pivot(index=keys, columns=["design", "condition"], values="mean_agreement")
    assert wide.shape == (18, 11) and wide.notna().all().all()
    contrasts = pd.concat([read("order_agreement"), read("surrounding_agreement")])
    for name, design, first, second in (
        ("criterion_order", "order", "OO", "RO"), ("score_order", "order", "OO", "OR"),
        ("T_minus_F_O", "scope", "F_O", "T"), ("J_minus_F_O", "scope", "F_O", "J"),
        ("T_minus_J", "scope", "J", "T"), ("F_S_minus_F_O", "fixed_target", "F_O", "F_S"),
    ):
        rows = contrasts[contrasts.comparison.eq(name)].set_index(keys, verify_integrity=True).sort_index()
        assert rows.index.equals(wide.index)
        before, after = wide[design, first], wide[design, second]
        np.testing.assert_allclose(rows.reference_quality, before, rtol=0, atol=1.1e-10)
        np.testing.assert_allclose(rows.changed_quality, after, rtol=0, atol=1.1e-10)
        np.testing.assert_allclose(rows.effect, after - before, rtol=0, atol=1.6e-10)

    alignment = read("order_alignment")
    scores = read("order_score_levels")
    assert len(alignment) == 24 and len(scores) == 18
    for frame in (alignment, scores):
        matched = (frame.OO + frame.RR) / 2
        mismatched = (frame.RO + frame.OR) / 2
        np.testing.assert_allclose(frame.matched, matched, rtol=0, atol=1.1e-10)
        np.testing.assert_allclose(frame.mismatched, mismatched, rtol=0, atol=1.1e-10)
        np.testing.assert_allclose(frame.matched_minus_mismatched, matched - mismatched, rtol=0, atol=1.6e-10)
    assert scores.set_index(keys, verify_integrity=True).sort_index().index.equals(wide.index)
    primary = alignment[alignment.population.eq("all")].set_index(keys, verify_integrity=True).sort_index()
    assert primary.index.equals(wide.index)
    for condition in ("OO", "RO", "OR", "RR"):
        np.testing.assert_allclose(primary[condition], wide["order", condition], rtol=0, atol=5.1e-11)
    for dataset, count, limits, scale, digits in (
        ("aeollm2", 3, (-1.08, 1.90), 100, 2), ("ruverbench", 6, (1.25, 6.11), 100, 2),
        ("helpsteer2", 4, (-.0202, .0058), 1, 4),
    ):
        differences = primary.loc[dataset].matched_minus_mismatched
        assert differences.gt(0).sum() == count
        span(differences, limits, multiplier=scale, digits=digits)
    subset = alignment[alignment.population.eq("multiple_criteria")]
    assert set(subset.model) == set(primary.loc["ruverbench"].index)
    assert subset.dataset.eq("ruverbench").all() and subset.n_per_run.eq(1588).all()
    span(subset.matched_minus_mismatched, (1.28, 6.22), multiplier=100, digits=2)


def bootstrap_pvalues():
    scores = read("score_change_pvalues")
    agreement = read("human_agreement_pvalues")
    for frame, size in ((scores, 90), (agreement, 108)):
        assert len(frame) == size
        assert not frame.duplicated(["dataset", "model", "comparison"]).any()
        assert frame.groupby("comparison").size().eq(18).all()
        assert frame.draws.eq(5000).all()
        expected = (2 * (frame[["draws_le_zero", "draws_ge_zero"]].min(axis=1) + 1)
                    / (frame.draws + 1)).clip(upper=1)
        np.testing.assert_allclose(frame.p_raw, expected, rtol=0, atol=5.1e-11)
    for comparisons, size, bound in (
        (["criterion_order_excess", "score_order_excess"], 36, .001),
        (["F_S_excess"], 18, .001),
        (["T_minus_F_S"], 18, .002),
    ):
        selected = scores[scores.comparison.isin(comparisons)]
        assert len(selected) == size and selected.p_raw.lt(bound).all()
    removal = agreement.query("dataset == 'ruverbench' and comparison == 'T_minus_F_O'")
    assert len(removal) == 6 and removal.p_raw.lt(.01).all()


def sensitivity():
    adjusted = read("multiple_testing")
    keys = ["dataset", "model", "comparison"]
    assert len(adjusted) == 198 and adjusted.family_size.eq(18).all()
    for outcome, counts in (("human_agreement", [42, 24, 30]), ("score_change", [87, 85, 87])):
        source = read(outcome + "_pvalues").set_index(keys, verify_integrity=True).sort_index()
        part = adjusted[adjusted.outcome.eq(outcome)].set_index(keys, verify_integrity=True).sort_index()
        pd.testing.assert_frame_equal(part[["effect", "p_raw"]], source[["effect", "p_raw"]])
        for method, count in zip(("raw", "holm", "bh"), counts, strict=True):
            flags = part[method + "_below_05"]
            assert flags.eq(part["p_" + method].lt(.05)).all() and flags.sum() == count
        assert part.p_raw.le(part.p_bh).all() and part.p_bh.le(part.p_holm).all()
        # Independent rank-by-rank check from the saved counts, before CSV rounding.
        for _, family in source.groupby(level="comparison"):
            assert len(family) == 18
            tail = family[["draws_le_zero", "draws_ge_zero"]].min(axis=1)
            raw = (2 * (tail + 1) / (family.draws + 1)).clip(upper=1).sort_values()
            p = raw.to_list()
            holm = [min(1, max(p[j] * (18 - j) for j in range(i + 1))) for i in range(18)]
            bh = [min(1, min(p[j] * 18 / (j + 1) for j in range(i, 18))) for i in range(18)]
            np.testing.assert_allclose(part.loc[raw.index, "p_holm"], holm, atol=5.1e-11, rtol=0)
            np.testing.assert_allclose(part.loc[raw.index, "p_bh"], bh, atol=5.1e-11, rtol=0)

    decisions = ["raw_below_05", "holm_below_05", "bh_below_05"]
    human = adjusted[adjusted.outcome.eq("human_agreement")]
    displayed = human[human.comparison.ne("F_S_minus_F_O")]
    assert len(displayed) == 90 and displayed[decisions].sum().tolist() == [39, 23, 29]
    reversals = human[human.dataset.eq("ruverbench") & human.comparison.isin(["criterion_order", "score_order"])]
    assert len(reversals) == 12 and reversals.effect.lt(0).all()
    assert reversals[decisions].sum().tolist() == [11, 9, 10]
    removal = human[human.comparison.eq("T_minus_F_O") & human.raw_below_05]
    assert removal.effect.gt(0).all() and removal[decisions].sum().tolist() == [10, 6, 7]
    for key in ("criterion_order_excess", "score_order_excess", "F_S_excess", "T_minus_F_S"):
        score = adjusted[adjusted.comparison.eq(key)]
        assert len(score) == 18 and score.effect.gt(0).all() and score[decisions].all().all()


def request_diagnostics():
    frame = read("request_diagnostics")
    assert len(frame) == 59 and not frame.duplicated(["dataset", "model", "protocol"]).any()
    assert frame.expected_requests.sum() == 695934 and frame.final_invalid.eq(0).all()
    assert frame.expected_requests.eq(frame.valid_requests).all()
    assert frame.first_attempt_valid.isna().equals(frame.retry_used.isna())
    assert frame.first_attempt_valid_rate.isna().equals(frame.first_attempt_valid.isna())
    known = frame.dropna(subset=["first_attempt_valid"])
    assert known.expected_requests.sum() == 578390 and known.first_attempt_valid.sum() == 578387
    np.testing.assert_allclose(known.first_attempt_valid_rate, known.first_attempt_valid / known.expected_requests,
                               atol=5.1e-11, rtol=0)
    assert known.first_attempt_failures.eq(known.retry_used).all()
    assert known.loc[known.retry_used.gt(0), ["dataset", "model", "protocol", "retry_used"]].values.tolist() == [
        ["helpsteer2", "gemma-3-12b-it", "reordering", 3]]
    lengths = frame.dropna(subset=["length_terminated"])
    assert lengths.expected_requests.sum() == 605270 and lengths.length_terminated.eq(0).all()
    order = frame[frame.protocol.eq("order")]
    detail = order.dropna(subset=["first_attempt_valid"])
    assert len(order) == 18 and order.valid_requests.sum() == 94176
    assert len(detail) == 16 and detail.first_attempt_valid.sum() == 83600
    assert detail.first_attempt_valid.eq(detail.expected_requests).all()
    assert frame.loc[frame.length_terminated.isna(), "model"].eq("llama-3.3-70b-instruct").all()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O or PYTHONOPTIMIZE so the checks remain active.")
    for check in (design, order, question_flips, matched_order, surrounding, agreement,
                  supplemental_agreement, bootstrap_pvalues, sensitivity, request_diagnostics):
        check()
    print("Manuscript claim assertions passed")

"""Matched target score differences under changes to surrounding criteria."""
import numpy as np
import pandas as pd

from common import DATASETS, MODELS, SEED, cluster_means, load, save, stats


def distances(frame, pairs):
    columns = {}
    for name, (candidate, reference) in pairs.items():
        c, r = (frame[[f"{key}_1", f"{key}_2"]].to_numpy() for key in (candidate, reference))
        delta = c - r
        raw = np.abs(delta).mean(axis=1)
        repeat = (np.abs(c[:, 0] - c[:, 1]) + np.abs(r[:, 0] - r[:, 1])) / 2
        columns.update({f"{name}_raw": raw, f"{name}_repeat": repeat,
                        f"{name}_excess": raw - repeat, f"{name}_signed": delta.mean(axis=1)})
    return columns


def bootstrap(frame, dataset, values, seed=SEED, **kwargs):
    draws = cluster_means(frame.assign(**values), dataset, list(values), seed, **kwargs)
    return dict(zip(values, draws.T))


def label_rates(frame, model):
    rows = []
    for label in (0, 1):
        mask = frame.label.eq(label)
        values = {name: frame[[f"{name}_1", f"{name}_2"]].mean(axis=1).where(mask, 0)
                  for name in ("J", "F_O", "T")}
        draws = bootstrap(frame, "ruverbench", dict(values, eligible=mask.astype(float)))
        rates = {name: draws[name] / draws["eligible"] for name in values}
        rates.update(F_O_minus_J=rates["F_O"] - rates["J"], T_minus_F_O=rates["T"] - rates["F_O"])
        rows.extend(dict(model=model, human_label=label, eligible_targets=int(mask.sum()),
                         measure=name, **stats(value)) for name, value in rates.items())
    return rows


def run(output):
    all_distances, gaps, errors, ratios, full_scope, reversal = [], [], [], [], [], []
    for dataset in DATASETS:
        for model, all_rows in load("surrounding", dataset, labels=True).groupby("model"):
            info = dict(dataset=dataset, model=model)
            seed = SEED + 100 * DATASETS.index(dataset) + MODELS.index(model)
            for candidate, reference in (("J", "F_O"), ("T", "F_O")):
                values = distances(all_rows, {"distance": (candidate, reference)})
                a, b = (abs(all_rows[f"{key}_1"] - all_rows[f"{key}_2"]) for key in (candidate, reference))
                draws = bootstrap(all_rows, dataset, dict(values, candidate_repeat=a, reference_repeat=b), seed)
                full_scope.append(dict(**info, comparison=f"{candidate}_vs_{reference}", targets=len(all_rows),
                                       clusters=all_rows.cluster_id.nunique(),
                                       raw_distance=draws["distance_raw"][0],
                                       candidate_repeat=draws["candidate_repeat"][0],
                                       reference_repeat=draws["reference_repeat"][0],
                                       repeat_mean=draws["distance_repeat"][0],
                                       **stats(draws["distance_excess"], "excess")))
            frame = all_rows[all_rows.surrounding_active]
            info.update(targets=len(frame), clusters=frame.cluster_id.nunique())
            for anchor in ("matched_runs", "shared_F_O"):
                baseline = "F_O_matched" if anchor == "matched_runs" else "F_O"
                values = distances(frame, {"F_S": ("F_S", baseline), "T": ("T", "F_O"), "J": ("J", "F_O")})
                values["F_O_repeat"] = abs(frame.F_O_1 - frame.F_O_2)
                values["F_O_matched_repeat"] = abs(frame.F_O_matched_1 - frame.F_O_matched_2)
                # The matched-distance analysis sorted the original question IDs as strings.
                sampling_frame = frame.assign(cluster_id=frame.cluster_id.astype(str)) if dataset == "aeollm2" else frame
                draws = bootstrap(sampling_frame, dataset, values)
                all_distances.extend(dict(**info, anchor=anchor, measure=key, **stats(value))
                                     for key, value in draws.items())
                for a, b in (("T", "F_S"), ("J", "T")):
                    for measure in ("raw", "excess"):
                        gaps.append(dict(**info, anchor=anchor, comparison=f"{a}_minus_{b}", measure=measure,
                                         **stats(draws[f"{a}_{measure}"] - draws[f"{b}_{measure}"],
                                                 test=anchor == "matched_runs" and measure == "raw")))
            reference = "F_O_full_reverse" if "F_O_full_reverse_1" in frame and frame.F_O_full_reverse_1.notna().all() else "F_O_matched"
            values = distances(frame, {"F_S": ("F_S", "F_O_matched"), "F_R": ("F_R", reference)})
            draws = bootstrap(frame, dataset, values, SEED if dataset == "aeollm2" else 20261015,
                              style="interleaved")
            reversal.extend(dict(**info, measure=key, **stats(value, test=key == "F_S_excess"))
                            for key, value in draws.items())
            ratios.append(dict(**info, F_S_excess=draws["F_S_excess"][0],
                               F_R_excess=draws["F_R_excess"][0],
                               F_S_over_F_R=draws["F_S_excess"][0]/draws["F_R_excess"][0]))
            if dataset == "ruverbench":
                errors.extend(dict(dataset=dataset, **row) for row in label_rates(frame, model))
    frame = pd.DataFrame(all_distances)
    save(output, "score_distances", frame)
    save(output, "figure2_source", frame[frame.anchor.eq("matched_runs") &
         frame.measure.isin(["F_O_matched_repeat", "F_S_raw", "T_raw", "J_raw"])])
    save(output, "paired_gaps", gaps)
    save(output, "ruverbench_label_rates", errors)
    save(output, "reversal_distances", reversal)
    save(output, "reversal_ratios", ratios)
    save(output, "scope_distances", full_scope)

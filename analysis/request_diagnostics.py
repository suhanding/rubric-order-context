"""Count each scheduled scoring request once and preserve missing diagnostics."""
from itertools import product

import pandas as pd

from common import DATA, DATASETS, MODELS
from rq1_order import CONDITIONS

KEYS = ["dataset", "model", "protocol", "batch"]
COUNTS = ["expected_requests", "valid_requests", "first_attempt_valid", "retry_used", "length_terminated"]
LABELS = dict(zip(DATASETS, ("AEOLLM-2", "RuVerBench", "HelpSteer2"), strict=True))
LARGE = "llama-3.3-70b-instruct"
EARLY = {"qwen3.5-9b", "gemma-3-12b-it"}


def schedule(dataset, model):
    """Yield each distinct set of requests, including shared and separate controls."""
    ae = dataset == "aeollm2"
    order_n = {"aeollm2": 640, "ruverbench": 284, "helpsteer2": 1038}[dataset]
    single_n = {"aeollm2": 3360, "ruverbench": 1461, "helpsteer2": 5190}[dataset]
    yield "order", "E13-B0", CONDITIONS, order_n
    if ae:
        batch = "E9-A3" if model in {"gemma-3-12b-it", "llama-3.1-8b-instruct"} else "E12-A0"
        yield "joint", batch, ("J",), order_n
    # External J reuses OO. The 70B single-score batch shares its original control.
    if model == LARGE:
        yield "combined_single", "E15-A0", ("F_O", "T", "F_R", "F_S"), single_n
        return
    yield "scope", "E16-B0", ("F_O", "T"), single_n
    if ae and model in EARLY:
        yield "fixed_target", "E13-A0", ("F_O_matched", "F_S"), single_n
        yield "full_reversal", "E10-C0", ("F_O_full_reverse", "F_R"), single_n
    else:
        yield "reordering", "E15-A0", ("F_O_matched", "F_S", "F_R"), single_n


def read_counts():
    return pd.read_csv(DATA / "request_diagnostics.csv", dtype={"run": "string", **dict.fromkeys(COUNTS, "Int64")})


def summarize(frame):
    expected = {}
    for dataset, model in product(DATASETS, MODELS):
        for protocol, batch, conditions, n in schedule(dataset, model):
            key = (dataset, model, protocol, batch)
            if protocol == "combined_single" or (protocol == "order" and dataset != "aeollm2" and model == LARGE):
                expected[(*key, "all", "NA")] = n * len(conditions) * 2
            else:
                for condition, run in product(conditions, ("1", "2")):
                    expected[(*key, condition, run)] = n
    records = frame.assign(run=frame.run.fillna("NA")).set_index(
        [*KEYS, "condition", "run"], verify_integrity=True)
    if (not pd.api.types.is_integer_dtype(frame.expected_requests) or records.expected_requests.isna().any()
            or records.expected_requests.to_dict() != expected):
        raise ValueError("Unexpected request schedule or denominator")

    inventory = frame.condition.eq("all")
    missing_attempts = inventory | frame.batch.eq("E13-A0")
    missing_by_field = {"first_attempt_valid": missing_attempts, "retry_used": missing_attempts,
                        "length_terminated": inventory}
    for col in COUNTS[1:]:
        missing = missing_by_field.get(col, False)
        if frame[col].isna().ne(missing).any():
            raise ValueError(f"Unexpected coverage for {col}")
        if (not pd.api.types.is_integer_dtype(frame[col])
                or (frame[col].lt(0) | frame[col].gt(frame.expected_requests)).any()):
            raise ValueError(f"Invalid count for {col}")
    if frame.first_attempt_valid.gt(frame.valid_requests).any():
        raise ValueError("First-attempt successes exceed final successes")
    if (frame.valid_requests - frame.first_attempt_valid).gt(frame.retry_used).any():
        raise ValueError("Recovered requests exceed recorded retries")

    # All rows in each group have identical coverage. Retain NA when no counts exist.
    totals = frame.groupby(KEYS, sort=False)[COUNTS].sum(min_count=1).reset_index()
    totals["first_attempt_failures"] = totals.expected_requests - totals.first_attempt_valid
    totals["first_attempt_valid_rate"] = totals.first_attempt_valid / totals.expected_requests
    totals["final_invalid"] = totals.expected_requests - totals.valid_requests
    return totals


def table(summary):
    lines = ["# Request diagnostics", "",
             "Counts refer to scheduled requests. A retry does not add another request. "
             "NA means the counter was unavailable at this level. The [run counts](../data/request_diagnostics.csv) "
             "and [model summaries](../results/request_diagnostics.csv) give the underlying observations.", "",
             "**First valid** counts requests the original parser accepted on the first recorded attempt. "
             "**Retried** counts requests with at least one retry. **Length** counts requests with a recorded "
             "length termination. These counters cannot distinguish format failures from service errors. "
             "See [definitions and coverage](../data/README.md#request-diagnostics)."]
    sections = [("Order comparisons", ["order"]), ("AEOLLM-2 joint scoring", ["joint"]),
                ("Single-score runs", ["scope", "fixed_target", "full_reversal", "reordering", "combined_single"])]
    for heading, protocols in sections:
        lines.extend(["", "## " + heading, "",
                      "| Dataset | Protocol | Batch | Models | Expected | Final valid | First valid | Retried | Length |",
                      "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
        for protocol in protocols:
            selected = summary[summary.protocol.eq(protocol)]
            for dataset in DATASETS:
                block = selected[selected.dataset.eq(dataset)]
                # Split out inventory-only models so totals always have visible denominators.
                for (batch, inventory), part in block.groupby(["batch", block.length_terminated.isna()]):
                    models = "70B only" if inventory else str(len(part))
                    numbers = part[COUNTS].sum(min_count=1)
                    values = ["NA" if pd.isna(v) else f"{int(v):,}" for v in numbers]
                    lines.append("| " + " | ".join([LABELS[dataset], protocol, batch, models, *values]) + " |")
    lines += ["", "The historical experiment summary reports first-attempt success for all 26,880 "
              "E13-A0 requests. The per-run tables lack first-attempt and retry counters, so those "
              "fields remain NA. The five 70B inventory rows retain only final counts.", "",
              "## Requests with recorded retries", "",
              "The following rows identify the conditions and runs with nonzero retry counts.", "",
              "| Dataset | Model | Protocol | Condition | Run | Retried |",
              "| --- | --- | --- | --- | ---: | ---: |"]
    return lines


def run(results, tables):
    frame = read_counts()
    summary = summarize(frame)
    summary.to_csv(results / "request_diagnostics.csv", index=False, na_rep="NA",
                   float_format="%.10f", lineterminator="\n")
    lines = table(summary)
    for r in frame[frame.retry_used.gt(0)].itertuples():
        lines.append(f"| {LABELS[r.dataset]} | {r.model} | {r.protocol} | {r.condition} | {r.run} | {r.retry_used} |")
    (tables / "request_diagnostics.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

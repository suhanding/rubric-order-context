"""Render synthetic inputs, example replies and their aligned scores."""
import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prompts.build import DATASETS, ORDERS, SINGLES, render
from prompts.inputs import (aeollm2_context, helpsteer2_criteria, helpsteer2_input,
                            ruverbench_criteria, ruverbench_input)
from prompts.parse import parse_response


def synthetic_case(dataset):
    """Use the same illustrative scores for each condition to show the mapping."""
    if dataset == "aeollm2":
        context = aeollm2_context(
            "insight", "分析图书馆延长开放时间的利弊。",
            "晚间开放方便下班后的读者，但需要增加人手。可先在考试周试行，"
            "按每小时到馆人数和新增成本决定是否推广。",
            "示例评分锚点：0 分表示没有分析，5 分表示给出部分理由，10 分表示分析充分且有依据。",
        )
        items = [
            ("读者需求", "解释哪些读者会受益以及原因。"),
            ("成本", "说明增加的成本及其来源。"),
            ("权衡", "结合读者需求和运营成本分析取舍。"),
            ("替代方案", "讨论其他可行方案。"),
            ("验证", "提出可检验建议的指标。"),
            ("局限", "说明试点能否代表日常使用情况。"),
        ]
        criteria = [{"id": f"C{i}", "text": text, "explanation": details, "weight": 1}
                    for i, (text, details) in enumerate(items, 1)]
        values = [8, 6, 9, 2.5, 7, 1]
    elif dataset == "ruverbench":
        context = {"input_text": ruverbench_input(
            "Suggest a balcony herb garden.",
            "Grow basil in a pot with drainage. Place it in daily sunlight and check "
            "the soil each morning. Water when the surface feels dry.")}
        points = ["Names an edible herb.", "Recommends a container with drainage.",
                  "Specifies a watering schedule.", "Mentions daily sunlight.",
                  "Explains when to harvest.", "Suggests how to store spare leaves."]
        criteria = ruverbench_criteria((f"demo::{i}", point) for i, point in enumerate(points))
        values = [True, True, False, True, False, False]
    elif dataset == "helpsteer2":
        context = {"input_text": helpsteer2_input(
            "How can I keep my desk tidy? Give two short tips.",
            "Put pens in a cup. File loose papers at the end of the day.")}
        criteria = helpsteer2_criteria()
        values = [4, 4, 4, 1, 0]
    else:
        raise ValueError(f"Unknown dataset: {dataset}")
    return criteria, context, dict(zip((c["id"] for c in criteria), values, strict=True))


def examples(dataset):
    criteria, context, values = synthetic_case(dataset)
    records = {}
    for condition in (*ORDERS, "J", *SINGLES):
        request = render(dataset, condition, criteria, context, target=2)
        ids = request["score_order"]
        if dataset == "aeollm2" and condition not in ORDERS:
            reply = {context["dimension"]: [values[key] for key in ids]}
        elif condition in SINGLES:
            reply = {"target_id": ids[0], "value": values[ids[0]]}
        else:
            reply = {"scores": {key: values[key] for key in ids}}
        aligned = parse_response(json.dumps(reply), request)
        records[condition] = {**request, "example_response": reply, "aligned_scores": aligned}
    return records


def serialized(dataset):
    return json.dumps(examples(dataset), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", choices=DATASETS, default="ruverbench")
    parser.add_argument("--write-all", action="store_true", help="Regenerate the three JSON fixtures")
    args = parser.parse_args()
    if args.write_all:
        folder = Path(__file__).resolve().parent / "examples"
        folder.mkdir(exist_ok=True)
        for name in DATASETS:
            (folder / f"{name}.json").write_text(serialized(name), encoding="utf-8", newline="\n")
    else:
        sys.stdout.buffer.write(serialized(args.dataset).encode("utf-8"))

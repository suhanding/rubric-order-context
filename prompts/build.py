"""Render the condition templates with caller-supplied text."""
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent
ORDERS = {"OO": (False, False), "RO": (True, False), "OR": (False, True), "RR": (True, True)}
DATASETS = ("aeollm2", "ruverbench", "helpsteer2")


def sequences(size, condition, target=None):
    """Return the zero-based display and requested score sequences."""
    original = tuple(range(size))
    reverse = original[::-1]
    if size < 1:
        raise ValueError("At least one criterion is required")
    if condition in ORDERS:
        show_reversed, score_reversed = ORDERS[condition]
        return reverse if show_reversed else original, reverse if score_reversed else original
    if condition == "J":
        return original, original
    if target is None or not 0 <= target < size:
        raise ValueError("Single-score conditions require a valid target index")
    shown = {
        "F_O": original,
        "F_S": original[:target][::-1] + (target,) + original[target + 1:][::-1],
        "F_R": reverse,
        "T": (target,),
    }
    return shown[condition], (target,)


def render(dataset, condition, criteria, context, target=None):
    """Return system and user messages plus the strict response schema."""
    if dataset not in DATASETS:
        raise ValueError(f"Unknown dataset: {dataset}")
    shown, requested = sequences(len(criteria), condition, target)
    multi = condition in ORDERS or condition == "J"
    ids = [criteria[i]["id"] for i in requested]
    if len({criterion["id"] for criterion in criteria}) != len(criteria):
        raise ValueError("Criterion IDs must be unique")
    if dataset == "aeollm2":
        lines = []
        for pos, i in enumerate(shown, 1):
            item = criteria[i]
            key = f"[{item['id']}] " if multi else ""
            lines.append(f"{pos}. {key}准则：{item['text']}（权重 {item['weight']}）\n"
                         f"   说明：{item['explanation']}")
        criteria_text = "\n".join(lines)
        value = {"type": "number", "minimum": 0, "maximum": 10}
        placeholder = "<0-10分数>"
        system = ("只允许返回严格 JSON 对象。只返回 `scores` 对象；其键必须依次为 "
                  + ", ".join(ids) + "，值为数字分数。不要输出解释或其他文字。") if multi else (
            "只允许返回严格 JSON 对象。请在内部阅读完整准则列表并检查指定准则，"
            f"但只返回 `{context['dimension']}` 中当前指定准则的一个数字分数数组，不要输出解释或其他文字。")
    else:
        criteria_text = "\n\n".join(f"{pos}. [{criteria[i]['id']}] {criteria[i]['text']}"
                                     for pos, i in enumerate(shown, 1))
        is_binary = dataset == "ruverbench"
        value = {"type": "boolean"} if is_binary else {"type": "integer", "minimum": 0, "maximum": 4}
        placeholder = "<boolean>" if is_binary else "<integer 0-4>"
        name = "rubric-coverage" if is_binary else "HelpSteer2 response"
        system = f"You are a careful {name} evaluator. "
        system += ("Return only one strict JSON object whose `scores` keys occur in this exact order: "
                   + ", ".join(ids) + ".") if multi else (
            "Return only the strict JSON object required by the schema.")
    replacements = dict(context, criteria=criteria_text)
    if multi:
        replacements["requested_scores"] = ", ".join(f'"{key}": {placeholder}' for key in ids)
        scores = object_schema({key: value for key in ids})
        schema = object_schema({"scores": scores})
    else:
        replacements.update(target_position=shown.index(target) + 1, target_id=ids[0])
        if dataset == "aeollm2":
            schema = object_schema({context["dimension"]: {"type": "array", "items": value,
                                                           "minItems": 1, "maxItems": 1}})
        else:
            schema = object_schema({"target_id": {"type": "string", "const": ids[0]}, "value": value})
    template = ROOT / f"{dataset}_{'multi' if multi else 'single'}.txt"
    user = Template(template.read_text(encoding="utf-8").rstrip("\n")).substitute(replacements)
    return {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "schema": schema, "score_order": ids}


def object_schema(properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}

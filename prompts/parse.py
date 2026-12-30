"""Validate the requested JSON protocol, then align scores by stable ID.

This example checks the original JSON text. Some historical decoders stripped
wrappers, attempted JSON repair or converted numeric strings to floats. This
validator deliberately skips those recovery steps and rejects duplicate keys.
"""
import json


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _expect_keys(obj, keys):
    if not isinstance(obj, dict) or list(obj) != list(keys):
        raise ValueError(f"Expected exactly these JSON keys in order: {keys}")


def _check_score(dataset, value):
    # JSON booleans must not pass as Python integers. The bounds also exclude
    # non-finite floats, including overflow when decoding an exponent.
    if dataset == "aeollm2":
        if type(value) not in (int, float) or not 0 <= value <= 10:
            raise ValueError("AEOLLM-2 requires a finite number in [0, 10]")
    elif dataset == "ruverbench":
        if type(value) is not bool:
            raise ValueError("RuVerBench requires a boolean")
    elif dataset == "helpsteer2":
        if type(value) is not int or not 0 <= value <= 4:
            raise ValueError("HelpSteer2 requires an integer in [0, 4]")
    else:
        raise ValueError(f"Unknown dataset: {dataset}")


def parse_response(raw, request):
    """Return an ID-to-score dict in canonical order, or just the focal ID.

    Pass the raw response string and its request from build.render. Parsing a
    pre-sorted object would erase evidence of the model's original key order.
    """
    if not isinstance(raw, str):
        raise ValueError("Expected the raw JSON response string")
    payload = json.loads(raw, object_pairs_hook=_unique_object)
    dataset, condition = request["dataset"], request["condition"]
    requested = request["score_order"]
    single = condition in ("F_O", "F_S", "F_R", "T")

    if dataset == "aeollm2" and (condition == "J" or single):
        # J returns one score per displayed criterion. A singleton carries no
        # target ID of its own, so the request identifies the criterion.
        dimension = request["dimension"]
        _expect_keys(payload, [dimension])
        values = payload[dimension]
        ids = requested if single else request["display_order"]
        if not isinstance(values, list) or len(values) != len(ids):
            raise ValueError(f"Expected {len(ids)} scores for {dimension}")
        scores = dict(zip(ids, values))
    elif single:
        _expect_keys(payload, ["target_id", "value"])
        if payload["target_id"] != requested[0]:
            raise ValueError("Response target ID does not match the request")
        scores = {requested[0]: payload["value"]}
    else:
        _expect_keys(payload, ["scores"])
        scores = payload["scores"]
        _expect_keys(scores, requested)

    for value in scores.values():
        _check_score(dataset, value)
    return {key: scores[key] for key in request["canonical_order"] if key in scores}

"""Offline tests for the template, wire format and ID mapping of every condition."""
import json
from pathlib import Path
import unittest

from prompts.build import DATASETS, ORDERS, SINGLES, render, sequences
from prompts.example import examples, serialized, synthetic_case
from prompts.inputs import helpsteer2_criteria, ruverbench_criteria
from prompts.parse import parse_response

FIXTURES = Path(__file__).resolve().parents[1] / "prompts" / "examples"


class PromptTests(unittest.TestCase):
    def test_saved_examples_and_alignment(self):
        for dataset in DATASETS:
            path = FIXTURES / f"{dataset}.json"
            self.assertEqual(path.read_text(encoding="utf-8"), serialized(dataset))
            cases = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(cases), ["OO", "RO", "OR", "RR", "J", "F_O", "F_S", "F_R", "T"])
            _, _, expected = synthetic_case(dataset)
            focal = list(expected)[2]
            for condition, request in cases.items():
                with self.subTest(dataset=dataset, condition=condition):
                    self.assertEqual(request["dataset"], dataset)
                    self.assertEqual(request["condition"], condition)
                    self.assertEqual(request["canonical_order"], list(expected))
                    reply = request["example_response"]
                    scores = parse_response(json.dumps(reply), request)
                    wanted = {focal: expected[focal]} if condition in SINGLES else expected
                    self.assertEqual(list(scores.items()), list(wanted.items()))
                    self.assertEqual(scores, request["aligned_scores"])
                    self.assertEqual(list(reply), request["schema"]["required"])
                    self.assertFalse(request["schema"]["additionalProperties"])

    def test_crossed_orders(self):
        for dataset in DATASETS:
            cases = examples(dataset)
            for condition in ORDERS:
                r = cases[condition]
                ids = r["canonical_order"]
                displayed = ids[::-1] if condition[0] == "R" else ids
                requested = ids[::-1] if condition[1] == "R" else ids
                self.assertEqual(r["display_order"], displayed)
                self.assertEqual(r["score_order"], requested)
                self.assertIn(", ".join(requested), r["messages"][0]["content"])
                user = r["messages"][1]["content"]
                for i, key in enumerate(displayed, 1):
                    self.assertIn(f"{i}. [{key}] ", user)
                self.assertEqual(list(r["example_response"]["scores"]), requested)
                inner = r["schema"]["properties"]["scores"]
                self.assertEqual(inner["required"], requested)
                self.assertEqual(list(inner["properties"]), requested)
                self.assertFalse(inner["additionalProperties"])

    def test_joint_protocols(self):
        for dataset in DATASETS:
            cases = examples(dataset)
            oo, joint = cases["OO"], cases["J"]
            for field in ("display_order", "score_order"):
                self.assertEqual(joint[field], oo[field])
            if dataset == "aeollm2":
                self.assertNotEqual(joint["messages"][0], oo["messages"][0])
                user = joint["messages"][1]["content"]
                self.assertIn("1. 准则：", user)
                self.assertNotIn("[C1]", user)
                self.assertIn("本维度准则数量：6。", user)
                self.assertEqual(joint["schema"]["required"], ["insight"])
                schema = joint["schema"]["properties"]["insight"]
                self.assertEqual((schema["minItems"], schema["maxItems"]), (6, 6))
                self.assertEqual(schema["items"], {"type": "number", "minimum": 0, "maximum": 10})
            else:
                for field in ("messages", "schema"):
                    self.assertEqual(joint[field], oo[field])

    def test_target_positions_and_offsets(self):
        orders = {"F_O": [1, 2, 3, 4, 5, 6], "F_S": [2, 1, 3, 6, 5, 4],
                  "F_R": [6, 5, 4, 3, 2, 1], "T": [3]}
        for dataset in DATASETS:
            cases = examples(dataset)
            ids = cases["OO"]["canonical_order"]
            offsets = []
            for key, order in orders.items():
                r = cases[key]
                user = r["messages"][1]["content"]
                shown = [ids[i-1] for i in order if i <= len(ids)]
                self.assertEqual(r["display_order"], shown)
                self.assertEqual(r["score_order"], [ids[2]])
                pos = shown.index(ids[2]) + 1
                if dataset == "aeollm2":
                    self.assertIn(f"列表第 {pos} 项", user)
                    self.assertNotIn("[C3]", user)
                    self.assertIn("阅读完整准则列表", user)
                    target_line = f"{pos}. 准则：权衡"
                    schema = r["schema"]["properties"]["insight"]
                    self.assertEqual((schema["minItems"], schema["maxItems"]), (1, 1))
                else:
                    self.assertIn(f"display position {pos},", user)
                    target_line = f"{pos}. [{ids[2]}]"
                    self.assertEqual(r["schema"]["properties"]["target_id"]["const"], ids[2])
                if key in ("F_O", "F_S"):
                    offsets.append(user.index(target_line))
            self.assertEqual(offsets[0], offsets[1])

    def test_inputs_and_eligibility(self):
        r = examples("ruverbench")["OO"]["messages"][1]["content"]
        for marker in ("<Question>", "</Question>", "<AI_Response>", "</AI_Response>"):
            self.assertIn(marker, r)
        self.assertEqual(ruverbench_criteria([("demo::1", "a\nb")])[0]["text"], "a b")
        h = examples("helpsteer2")["OO"]["messages"][1]["content"]
        self.assertIn("<BEGIN_PROMPT>", h)
        self.assertIn("<END_CANDIDATE_RESPONSE>", h)
        self.assertEqual([a["id"] for a in helpsteer2_criteria()],
                         ["helpfulness", "correctness", "coherence", "complexity", "verbosity"])
        self.assertEqual(sequences(3, "F_S", 0), ((0, 2, 1), (0,)))
        self.assertEqual(sequences(3, "F_S", 2), ((1, 0, 2), (2,)))
        for args in [(3, "F_S", 1), (2, "F_S", 0), (1, "F_S", 0), (0, "OO"),
                     (3, "T", 3), (3, "F_R", -1), (3, "F_O"), (3, "XX", 0)]:
            with self.assertRaises(ValueError):
                sequences(*args)
        items, context, _ = synthetic_case("aeollm2")
        with self.assertRaises(ValueError):
            render("aeollm2", "OO", [items[0], items[0]], context)


class ResponseTests(unittest.TestCase):
    def test_key_order_and_identity(self):
        for dataset in DATASETS:
            for k, r in examples(dataset).items():
                reply = r["example_response"]
                if "scores" in reply:
                    pairs = list(reply["scores"].items())
                    for bad in (pairs[::-1], pairs[:-1], pairs + [("extra", pairs[0][1])]):
                        with self.subTest(dataset=dataset, condition=k), self.assertRaises(ValueError):
                            parse_response(json.dumps({"scores": dict(bad)}), r)
                elif "target_id" in reply:
                    for bad in (dict(reversed(list(reply.items()))), {**reply, "target_id": "wrong"}):
                        with self.assertRaises(ValueError):
                            parse_response(json.dumps(bad), r)
                else:
                    values = reply["insight"]
                    for bad in ({"insight": values[:-1]}, {"insight": values + [0]},
                                {"wrong_dimension": values}, {"scores": values}):
                        with self.assertRaises(ValueError):
                            parse_response(json.dumps(bad), r)

    def test_strict_json_and_duplicate_keys(self):
        r = examples("aeollm2")["T"]
        for raw in ('{"insight":[7],"insight":[9]}', '{"insight":[1],"extra":0}',
                    '{"insight":[NaN]}', '{"insight":[1e999]}', '{"insight":[9],}',
                    '```json\n{"insight":[7]}\n```', 'null', '{"scores":{"C3":9}}', {}):
            with self.assertRaises(ValueError):
                parse_response(raw, r)
        items, ctx, _ = synthetic_case("aeollm2")
        r = render("aeollm2", "OO", items[:1], ctx)
        self.assertEqual(parse_response('{"scores":{"C1":0}}', r), {"C1": 0})
        with self.assertRaises(ValueError):
            parse_response('{"scores":{"C1":0,"C1":1}}', r)

    def test_types_and_bounds(self):
        invalid = {"aeollm2": [True, "2", -1, 10.1, None], "ruverbench": [0, 1, "true", None],
                   "helpsteer2": [True, -1, 4.5, 5, 1.0, None]}
        for dataset in DATASETS:
            for k, r in examples(dataset).items():
                reply = r["example_response"]
                for value in invalid[dataset]:
                    if "scores" in reply:
                        reply["scores"][r["score_order"][0]] = value
                    elif "insight" in reply:
                        reply["insight"][0] = value
                    else:
                        reply["value"] = value
                    with self.subTest(dataset=dataset, condition=k, value=value), self.assertRaises(ValueError):
                        parse_response(json.dumps(reply), r)


if __name__ == "__main__":
    unittest.main()

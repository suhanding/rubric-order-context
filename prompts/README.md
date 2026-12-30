# Prompts and score alignment

[AEOLLM-2](examples/aeollm2.json) · [RuVerBench](examples/ruverbench.json) · [HelpSteer2](examples/helpsteer2.json)

Each file shows nine conditions for one synthetic case. The task, candidate response, example scores, AEOLLM-2 rubric and scale, and RuVerBench requirements are illustrative. Each condition reuses the same scores so that only their representation and order vary. The files contain no original reports, benchmark examples or model responses.

Run these commands from the repository root with Python 3.12. They use the standard library only.

```bash
python prompts/example.py aeollm2
python prompts/example.py ruverbench
python prompts/example.py helpsteer2
python -m unittest discover -s checks -p "test_prompts.py" -v
```

The script defaults to RuVerBench. Use `python prompts/example.py --write-all` to regenerate the three UTF-8 files.

## Conditions and templates

The first letter in `OO`, `RO`, `OR` and `RR` specifies criterion display order. The second specifies requested score order. `O` denotes the original order and `R` its reverse. Both repeats use the same prompt arguments.

| Conditions | AEOLLM-2 | RuVerBench | HelpSteer2 |
| --- | --- | --- | --- |
| RQ1 order conditions | [multi](aeollm2_multi.txt) | [multi](ruverbench_multi.txt) | [multi](helpsteer2_multi.txt) |
| Joint scoring (`J`) | [joint](aeollm2_joint.txt) | [multi](ruverbench_multi.txt) | [multi](helpsteer2_multi.txt) |
| Single score (`F_O`, `F_S`, `F_R`, `T`) | [single](aeollm2_single.txt) | [single](ruverbench_single.txt) | [single](helpsteer2_single.txt) |

**Relationship between J and (O,O).** Both present the original rubric and request all scores in the original order. On AEOLLM-2 the system instructions, user prompt and response format differ. RQ1 labels criteria with stable IDs. The historical joint runs (E9-A3 and E12-A0) use numbered criteria and associate scores with display positions. The analyses retain the recorded predictions for each condition. On RuVerBench and HelpSteer2, `J` uses the `OO` predictions.

**Single scores.** With the third of six criteria as the target, the conditions in Table 2 give the following positions. The target keeps its identity even when its displayed number changes.

| Condition | Displayed criteria | Target position (one-based) |
| --- | --- | ---: |
| `F_O` | 1 2 **3** 4 5 6 | 3 |
| `F_S` | 2 1 **3** 6 5 4 | 3 |
| `F_R` | 6 5 4 **3** 2 1 | 4 |
| `T` | **3** | 1 |

`F_S` reverses each side separately. The builder rejects ineligible targets with fewer than two criteria on both sides. Use `surrounding_active` in the [numerical records](../data/README.md) to select eligible targets. `T` retains the single-score instructions with a one-item list.

## Rendering and scoring

[inputs.py](inputs.py) prepares the inputs. [build.py](build.py) renders both messages and the response schema. The other fields travel with the request for analysis. Only `messages` and the schema are needed for generation.

- **AEOLLM-2.** Each call covers one dimension of one report. Supply criteria in original order with `id` (`C1`, `C2`, …), `text`, `weight` and `explanation`. `aeollm2_context` combines the task, report and caller-supplied scoring anchors with the recorded dimension strategy. The numerical release uses IDs such as `insight:c3` for `C3` in that dimension.
- **RuVerBench.** `ruverbench_input` wraps the question and response. `ruverbench_criteria` accepts ordered pairs of stable ID and requirement text, replacing embedded line feeds with spaces. The ID combines the case ID and zero-based requirement index.
- **HelpSteer2.** `helpsteer2_input` wraps the prompt and final candidate response. `helpsteer2_criteria` supplies the five fixed attribute descriptions and score anchors used in the runs.

`canonical_order` lists original IDs, `display_order` lists visible IDs and `score_order` lists requested IDs. The `target` argument is a zero-based index in the original list. With a short synthetic rubric, these are examples of valid replies.

| Dataset and task | Example JSON | Alignment |
| --- | --- | --- |
| AEOLLM-2 `OR` | `{"scores":{"C3":9,"C2":6,"C1":8}}` | Check the emitted order, then recover C1=8, C2=6, C3=9. |
| AEOLLM-2 `J` | `{"insight":[8,6,9]}` | One number in [0,10] per displayed criterion, in order. |
| AEOLLM-2 single | `{"insight":[6]}` | The request identifies the one target. |
| RuVerBench `OO` or `J` | `{"scores":{"demo::0":true,"demo::1":false}}` | Stable IDs, boolean values. |
| HelpSteer2 single | `{"target_id":"coherence","value":4}` | Confirm the target ID and an integer in [0,4]. |

For both external datasets all multi-score replies use `scores`, and all single-score replies use `target_id` followed by `value`. AEOLLM-2 scores may be fractional. A dimension array in an analysis file can also result from aligning an ID-keyed RQ1 reply.

```python
from prompts.build import render
from prompts.example import synthetic_case
from prompts.parse import parse_response

criteria, context, _ = synthetic_case("aeollm2")
request = render("aeollm2", "F_R", criteria, context, target=2)
assert parse_response('{"insight":[9]}', request) == {"C3": 9}
```

## Validation and historical decoding

Pass the raw JSON string to [parse_response](parse.py). JSON Schema checks the structure and values. The parser also compares the observed key sequence with the request before aligning scores to their original IDs. Sorting or reserializing a response first can erase order or duplicate-key errors. The strict examples reject malformed JSON, duplicate keys, wrappers, numeric strings, non-finite values and out-of-range scores.

Historical decoders varied. External multi-score runs stripped optional Markdown fences and rejected duplicate keys. The common decoder used by AEOLLM-2 and external single-score runs could strip wrappers and attempt JSON repair after a decoding error. AEOLLM-2 order and joint scoring could convert numeric strings to floats. The later single-score parser checked numeric types directly. The examples illustrate the requested protocol and do not measure first-pass compliance or reconstruct individual raw responses.

The [request diagnostics](../tables/request_diagnostics.md) report acceptance under those historical decoders. The [archived counters](../data/README.md#request-diagnostics) do not identify individual syntax errors, repairs or key-order violations.

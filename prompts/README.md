# Prompt templates

Each dataset has a multi-score and a single-score template. The constructor binds the display order, the requested score sequence and the response schema. Both repeats use the same template and arguments.

| Conditions | Template | Binding |
| --- | --- | --- |
| OO, RO, OR, RR | `*_multi.txt` | Independently reverse the displayed criteria and the requested score sequence. |
| J | `*_multi.txt` | Use the original order for both sequences. |
| F_O | `*_single.txt` | Show the original list and request the target score. |
| F_S | `*_single.txt` | Reverse the criteria before and after the target separately. |
| F_R | `*_single.txt` | Reverse the full list and update the target position. |
| T | `*_single.txt` | Display and request the target alone. |

Supply task and response text and criterion wording from the source dataset. The Chinese templates additionally take dimension-specific strategy and score anchors. The templates show the prompt structure for each condition. Historical multi-score calls used more than one schema, as described in the main README.

The complete synthetic RuVerBench example contains system and user messages, the requested score order and the JSON schema for every condition. Run `python prompts/example.py` to render it.

# Sensitivity to multiple comparisons

Each row summarizes one family of 18 paired-bootstrap tests across six models and three datasets. The counts use p < 0.05 before display rounding. Holm targets the family-wise error rate and Benjamini–Hochberg (BH) targets the false discovery rate. The tests share datasets, so we present BH as a sensitivity check. Neither adjustment changes the paper's original tests or pointwise intervals.

The [individual results](../results/multiple_testing.csv) give each effect, all three p-values and the corresponding decisions. Each count below is split into positive and negative effects in parentheses.

| Outcome | Comparison | Raw (+/−) | Holm (+/−) | BH (+/−) |
| --- | --- | ---: | ---: | ---: |
| Human agreement | `criterion_order` | 7 (1/6) | 4 (0/4) | 7 (1/6) |
| Human agreement | `score_order` | 9 (3/6) | 5 (0/5) | 5 (0/5) |
| Human agreement | `T_minus_F_O` | 10 (10/0) | 6 (6/0) | 7 (7/0) |
| Human agreement | `J_minus_F_O` | 6 (5/1) | 4 (3/1) | 5 (4/1) |
| Human agreement | `T_minus_J` | 7 (5/2) | 4 (3/1) | 5 (3/2) |
| Human agreement | `F_S_minus_F_O` | 3 (2/1) | 1 (1/0) | 1 (1/0) |
| Score change | `criterion_order_excess` | 18 (18/0) | 18 (18/0) | 18 (18/0) |
| Score change | `score_order_excess` | 18 (18/0) | 18 (18/0) | 18 (18/0) |
| Score change | `F_S_excess` | 18 (18/0) | 18 (18/0) | 18 (18/0) |
| Score change | `T_minus_F_S` | 18 (18/0) | 18 (18/0) | 18 (18/0) |
| Score change | `J_minus_T` | 15 (13/2) | 13 (11/2) | 15 (13/2) |

## Results by model

A plus or minus sign gives the effect direction. **H** passes both Holm and BH, **B** passes BH only among the adjustments, and **R** passes only the raw test. A dot means the raw test did not pass. The model columns follow the [checkpoint table](../README.md#inference-settings).

For human agreement, each order reversal is compared with OO. The first five families correspond to Table 3. F_S uses its own original-order control. For score changes, excess subtracts repeat variability. The two gap comparisons use absolute changes from the appropriate F_O control. A positive score-change effect means greater displacement, independently of agreement with people.

### Human agreement

| Comparison | Dataset | Qwen 9B | Qwen 27B | Gemma 12B | Gemma 27B | Llama 8B | Llama 70B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `criterion_order` | AEOLLM-2 | · | · | · | · | · | · |
| `criterion_order` | RuVerBench | −H | −B | −H | −H | · | −H |
| `criterion_order` | HelpSteer2 | −B | · | · | +B | · | · |
| `score_order` | AEOLLM-2 | · | +R | · | · | · | · |
| `score_order` | RuVerBench | −H | −R | −H | −H | −H | −H |
| `score_order` | HelpSteer2 | +R | · | +R | · | · | · |
| `T_minus_F_O` | AEOLLM-2 | +H | · | · | · | · | +R |
| `T_minus_F_O` | RuVerBench | +H | +H | +H | +H | +B | +H |
| `T_minus_F_O` | HelpSteer2 | · | · | · | +R | +R | · |
| `J_minus_F_O` | AEOLLM-2 | · | · | · | · | · | +B |
| `J_minus_F_O` | RuVerBench | +H | +H | · | +H | −H | · |
| `J_minus_F_O` | HelpSteer2 | · | · | · | · | +R | · |
| `T_minus_J` | AEOLLM-2 | +R | · | · | +R | · | · |
| `T_minus_J` | RuVerBench | · | −H | +H | −B | +H | +H |
| `T_minus_J` | HelpSteer2 | · | · | · | · | · | · |
| `F_S_minus_F_O` | AEOLLM-2 | · | · | · | · | · | · |
| `F_S_minus_F_O` | RuVerBench | +H | · | · | · | +R | · |
| `F_S_minus_F_O` | HelpSteer2 | −R | · | · | · | · | · |

### Score change

| Comparison | Dataset | Qwen 9B | Qwen 27B | Gemma 12B | Gemma 27B | Llama 8B | Llama 70B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `criterion_order_excess` | AEOLLM-2 | +H | +H | +H | +H | +H | +H |
| `criterion_order_excess` | RuVerBench | +H | +H | +H | +H | +H | +H |
| `criterion_order_excess` | HelpSteer2 | +H | +H | +H | +H | +H | +H |
| `score_order_excess` | AEOLLM-2 | +H | +H | +H | +H | +H | +H |
| `score_order_excess` | RuVerBench | +H | +H | +H | +H | +H | +H |
| `score_order_excess` | HelpSteer2 | +H | +H | +H | +H | +H | +H |
| `F_S_excess` | AEOLLM-2 | +H | +H | +H | +H | +H | +H |
| `F_S_excess` | RuVerBench | +H | +H | +H | +H | +H | +H |
| `F_S_excess` | HelpSteer2 | +H | +H | +H | +H | +H | +H |
| `T_minus_F_S` | AEOLLM-2 | +H | +H | +H | +H | +H | +H |
| `T_minus_F_S` | RuVerBench | +H | +H | +H | +H | +H | +H |
| `T_minus_F_S` | HelpSteer2 | +H | +H | +H | +H | +H | +H |
| `J_minus_T` | AEOLLM-2 | +B | +H | +H | +H | +H | +H |
| `J_minus_T` | RuVerBench | +H | +B | −H | +H | · | +H |
| `J_minus_T` | HelpSteer2 | +H | · | · | +H | +H | −H |

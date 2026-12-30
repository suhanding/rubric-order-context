# Numerical records

**Data licensing.** The annotation extracts in this directory are subject to their original licenses. See [Sources and terms](#sources-and-terms) for details.

| Dataset | Order targets per model | Surrounding targets per model | Active surrounding targets per model | Resampling unit |
| --- | ---: | ---: | ---: | --- |
| AEOLLM-2 | 3,360 | 3,360 | 3,200 | Question, equal weight for score changes |
| RuVerBench DeepResearch | 1,615 | 1,461 | 1,461 | Answer, stratified by benchmark source |
| HelpSteer2 validation | 5,190 | 5,190 | 5,190 | Prompt with both responses kept together |

`order/<dataset>.csv.gz` has one row per model, response and target. `OO`, `RO`, `OR` and `RR` give criterion order first and score order second, where O means original and R means reversed. The suffix gives repeat 1 or 2. `target_index` is zero-based and `target_count` is the original criterion-list length when these columns are present. The primary RuVerBench score-change comparison uses the 1,588 targets from lists with at least two criteria.

`surrounding/<dataset>.csv.gz` records two runs of J, F_O, F_S, F_R and T. F_S reverses the criteria on each side of the target while keeping the target in place. At least one side must contain two or more criteria. Use rows with `surrounding_active = True` for the matched score-change comparisons, including the comparison of F_S with F_R.

On AEOLLM-2, each model has 3,360 rows. In each run, `F_S_*` and its original-order control `F_O_matched_*` contain scores for the 3,200 eligible targets and are blank for the other 160. J, F_O, F_R and T retain all 3,360 scores. [Report-level agreement](#agreement-levels) uses pair summaries based on complete reports. On RuVerBench and HelpSteer2, every row in the surrounding files is eligible (1,461 and 5,190 targets per model, respectively).

For the [paired gaps](../results/paired_gaps.csv), `matched_runs` uses `F_O_matched` for F_S and the scoring-scope `F_O` for J and T. The `shared_F_O` sensitivity analysis uses the scoring-scope runs for all three.

`model` identifies the scoring model. `cluster_id` is the question, answer or prompt being resampled. `record_id` identifies a scored report, answer or response. `target_id` identifies a criterion or attribute within the record. RuVerBench `source` identifies its public benchmark stratum. HelpSteer2 response and prompt IDs refer to the frozen validation split. Score scales are 0–10 for AEOLLM-2, binary for RuVerBench and 0–4 for HelpSteer2.

## AEOLLM-2 report pairs

Each of ten questions has 16 reports, giving 120 unordered pairs per question and 1,200 distinct pairs overall. We aggregated weighted report scores into pair counts by model, question and run comparison. The analysis starts from these counts. The release contains no report-pair or target-level human labels for AEOLLM-2.

In `aeollm2_stats/`, [order accuracy](aeollm2_stats/order_accuracy.csv) and [surrounding accuracy](aeollm2_stats/surrounding_accuracy.csv) provide `pair_correct` and `pair_total` by run and question. A prediction is correct if the model and human rankings agree on the direction, including a tie on both sides. [Surrounding order accuracy](aeollm2_stats/surrounding_order_accuracy.csv) gives the net change in correct pairs over the two runs of F_S versus its matched original.

The [single-order and repeat counts](aeollm2_stats/order_pairs.csv) also support Kendall τᵦ. The [joint reversal counts](aeollm2_stats/matched_order_pairs.csv) cover the direct comparison of OO with RR. In both files, `strict_flips` counts opposite strict preferences. A tie in either ranking counts as a non-flip and stays in the denominator. Reading from `left` to `right`, `tie_created`, `tie_resolved` and `both_tied` count a new tie, a broken tie and a tie in both rankings.

| Comparison | Rankings compared | Pair observations per question and model |
| --- | --- | ---: |
| Repeat | Run 1 vs. run 2 within each of OO, RO, OR and RR | 480 |
| Criterion order | OO vs. RO and OR vs. RR, each within runs 1 and 2 | 480 |
| Score order | OO vs. OR and RO vs. RR, each within runs 1 and 2 | 480 |
| Both orders | OO vs. RR within run 1 and within run 2 | 240 |

The [per-question rates](../results/report_pair_flips_by_question.csv) divide each of the first three flip counts by 480. The [joint reversal results](../results/matched_order_pairs.csv) pool the last row across ten questions for 2,400 observations per model. The comparisons reuse report pairs. The resampling unit for ranking analyses remains the question.

For the OO to RR counts, we rounded each weighted dimension score to four decimal places and summed the dimension scores with normalized weights. We compared the signs of the resulting score differences within each question. The three outcomes `flipped_to_correct`, `flipped_to_wrong` and `flipped_human_tie` partition strict flips according to which ranking agrees with the human preference (RR, OO or neither because the human ranking ties). The broader `all_to_correct` and `all_to_wrong` counts include changes involving ties. Their difference must equal the RR correct count minus the OO correct count for each run and question.

## Joint reversal on RuVerBench and HelpSteer2

The [score analysis](../analysis/matched_order.py) pairs OO and RR within the same run for every eligible target in `order/`. It takes the absolute difference before averaging over targets and runs. In [the results](../results/matched_order_scores.csv), `mean_absolute_change` is a fraction of changed judgments on binary RuVerBench (1,588 × 2 observations per model) and a distance on the 0–4 scale on HelpSteer2 (5,190 × 2). RuVerBench excludes the 27 single-requirement answers here. The two order contrasts in Table 3 use all 1,615 targets for accuracy.

## Agreement levels

The [absolute levels](../results/agreement_levels.csv) cover six models and three datasets. Each model and dataset has eleven rows for nine conditions because F_O appears in three comparisons. Select by `dataset`, `model`, `design` and `condition`. The `input_condition` column identifies the corresponding score or count field. The same observations may appear in more than one comparison.

| Design | Conditions | Original-order control |
| --- | --- | --- |
| `order` | OO, RO, OR, RR | OO |
| `scope` | F_O, J, T | F_O from the scoring-scope runs |
| `fixed_target` | F_O, F_S | F_O_matched (F_O for AEOLLM-2 Llama-3.3-70B) |
| `full_reversal` | F_O, F_R | Same as `fixed_target`, except for the two AEOLLM-2 models below |

**F_S and F_R.** On AEOLLM-2, Qwen3.5-9B and Gemma-3-12B use two separately collected pairs of original-order runs. F_S uses `F_O_matched` (E13-A0) and F_R uses `F_O_full_reverse` (E10-C0). The latter columns contain all 3,360 scores per run for these two models and are blank for the other four. In all other model–dataset combinations, F_S and F_R share the same original-order runs.

**Scoring scope and reordering.** On all three datasets, Llama-3.3-70B uses the same F_O runs for scoring scope and reordering. Its `F_O` and `F_O_matched` scores agree on every eligible target in both runs. For this model, AEOLLM-2 agreement uses the complete `F_O` counts from [surrounding accuracy](aeollm2_stats/surrounding_accuracy.csv). The other five models use separate F_O runs for scoring scope and reordering. On RuVerBench and HelpSteer2, all six models reuse OO scores for J on the eligible targets.

For each run, `n_per_run` counts 1,200 report pairs for AEOLLM-2, 1,615 requirements for RuVerBench order comparisons or 1,461 for its other designs, and 5,190 attribute ratings for HelpSteer2. The two accuracy measures divide `correct_1` and `correct_2` by this denominator. For HelpSteer2 the correct-count fields are empty. We compute Spearman correlation separately for each attribute over 1,038 responses using average ranks for ties, then average the five correlations. In all cases `mean_agreement` averages the two run estimates.

The [additional AEOLLM-2 inputs](aeollm2_stats/reordering_runs.csv) give two correct-pair counts per condition. The count sources are as follows.

| Source | Meaning |
| --- | --- |
| `archived_questions` | Sum of archived counts over ten questions per run. These include the original order and scope summaries and the two models with separate reversal controls. |
| `archived_runs` | Counts recovered from archived run accuracies on 1,200 pairs and checked against the paired contrasts. |
| `recomputed` | Only Llama-3.3-70B F_R. We recovered 777 and 780 correct pairs from saved target scores and the benchmark weights and judgments. The mean accuracy is 1,557 / 2,400 = 64.875%. No separate archived total was available. |
| `scores_and_labels` | RuVerBench and HelpSteer2 agreement computed directly from the released scores and numeric labels. |

AEOLLM-2 agreement uses complete reports with all 3,360 targets. The released target-level F_S scores cover only the 3,200 eligible targets for the score-change analysis. Reproduction of agreement therefore starts from the pair summaries. For the first five models, the F_S bootstrap still uses the [archived question-level differences](aeollm2_stats/surrounding_order_accuracy.csv). The analysis checks that their sum equals the difference between the corresponding run totals.

### Ties in weighted report totals

The original scoring procedure rounds each dimension score to four decimal places, combines the dimensions with normalized weights and compares the sign of the difference between report totals. It uses exact equality for a tie. Floating-point evaluation can break a mathematical tie by one rounding step.

In a reconstruction of 100 question-level comparisons across five models, two ways of accumulating the four weighted dimensions differed on four net counts. Each entry below is the change in correctly ordered report pairs relative to the corresponding F_O across both runs of a question (240 observations).

| Model | Question | Condition | Archived | Local matrix product | Fused calculation |
| --- | ---: | --- | ---: | ---: | ---: |
| Gemma-3-12B | 6 | F_R | −10 | −12 | −10 |
| Gemma-3-27B | 6 | F_S | −5 | −7 | −5 |
| Gemma-3-27B | 6 | F_R | −16 | −18 | −16 |
| Llama-3.1-8B | 1 | F_S | −5 | −7 | −5 |

The two Gemma-3-27B comparisons share the same control. All changed pair directions in this check involved ties in exact decimal arithmetic after dimension rounding. The largest absolute margin was about 1.78 × 10⁻¹⁵. Starting with the second weighted dimension and accumulating the first, third and fourth via fused multiply-add reproduced all 100 archived differences. The dimensions in index order are comprehensiveness, insight, instruction following and readability. This check establishes numerical sensitivity. The archived environment does not identify the original matrix multiplication kernel.

We retain the archived counts and use the same paired bootstrap as in the paper. Each discrepancy amounts to 2 / 2,400, or 0.083 percentage points, in the model-level difference. Both affected F_S comparisons remain non-significant under either calculation. The reconstruction used author-side records. The repository checks consistency from aggregated counts without distributing human report labels.

## Request diagnostics

The [archived counts](request_diagnostics.csv) cover the runs that supplied the scores. They contain 294 rows by condition and run, plus five rows with only final totals (`condition=all`, `run=NA`). Each row identifies a dataset, model, scoring protocol and experimental batch. The [analysis](../analysis/request_diagnostics.py) checks the full schedule and produces [59 model summaries](../results/request_diagnostics.csv) and [tables by batch](../tables/request_diagnostics.md). Reproduction starts from the counters. The raw responses and service logs are outside the release.

Each scheduled request counts once, even if the client retried it. One order request scores a report dimension on AEOLLM-2, an answer on RuVerBench or a response on HelpSteer2. This gives 640, 284 and 1,038 requests per condition and run, respectively. A single-score request covers one target, giving 3,360, 1,461 and 5,190 requests. The AEOLLM-2 runs include 160 targets later excluded from the fixed-target score-change analysis. Each condition ran twice.

| Protocol | Batch | Requests counted |
| --- | --- | --- |
| `order` | E13-B0 | OO, RO, OR and RR. RuVerBench and HelpSteer2 reuse OO for J. |
| `joint` | E9-A3, E12-A0 | Separate J requests for AEOLLM-2 only. |
| `scope` | E16-B0 | F_O and T for all models except Llama-3.3-70B. |
| `fixed_target`, `full_reversal` | E13-A0, E10-C0 | AEOLLM-2 Qwen3.5-9B and Gemma-3-12B use separate original-order runs for F_S and F_R. |
| `reordering` | E15-A0 | F_S and F_R share one original-order control (`F_O_matched`) for the remaining cases except Llama-3.3-70B. |
| `combined_single` | E15-A0 | Llama-3.3-70B shares F_O across T, F_S and F_R on each dataset. |

**Counter definitions.** `expected_requests` counts scheduled requests and `valid_requests` counts final successes under the [historical decoder](../prompts/README.md#validation-and-historical-decoding). For the five rows with only completion totals, the original export checked completed counts against valid counts. `first_attempt_valid` counts first recorded attempts accepted by that decoder. `retry_used` counts requests that needed at least one retry. `length_terminated` counts requests with a recorded length stop during generation. It cannot detect input truncation.

E9-A3, E10-C0 and E12-A0 summarize client passes for each request. E13, E15 and E16 use the retained result for each request and its internal retry information where available. The counters cannot separate service errors from decoding failures, identify repaired responses or measure strict JSON compliance. The three recorded retries occurred on HelpSteer2 with Gemma-3-12B. All three requests ultimately succeeded.

**Coverage.** All 695,934 scheduled requests have final counts. First-attempt and retry counts cover 578,390 requests, of which 578,387 succeeded on the first recorded attempt. Length counters cover 605,270 requests and record zero length stops. The five completion-only rows account for 90,664 Llama-3.3-70B requests. The 26,880 E13-A0 requests have length counts but lack per-run first-attempt and retry counts. Missing counters and derived rates remain `NA`. To pool rates, sum the numerator and denominator over the same rows with observed counters.

## Sources and terms

The [MIT license](../LICENSE) covers this repository's code and original documentation. The table below identifies the two extracts of human annotations. Keep the source attribution, license link and description of changes with each extract. The study's prediction files, aggregate counts and derived results are separate from those extracts. This repository grants no additional rights over upstream materials.

| Annotation file | Population and fields | Terms for the annotations |
| --- | --- | --- |
| [RuVerBench](ruverbench_labels.csv) | 1,615 rows with `cluster_id`, `target_id`, `label` | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · attribution and noncommercial use |
| [HelpSteer2](helpsteer2_labels.csv.gz) | 5,190 rows with `record_id`, `target_id`, `label` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · attribution |

The IDs allow alignment to the source datasets. The repository excludes benchmark questions, complete task-specific rubrics, reports, candidate responses, raw judge replies, service logs and model weights. The [prompt examples](../prompts/README.md) use synthetic cases. To run inference, obtain the original data and models under the terms of their respective providers.

### AEOLLM-2

The study uses the publicly labeled training subset of the NTCIR-19 Deep Research Evaluation task, with 16 reports for each of ten questions. See Chen et al. (2026), [Overview of the NTCIR-19 Automatic Evaluation of LLMs 2 (AEOLLM-2) Task](https://arxiv.org/abs/2610.11598), and Du et al. (2025), [DeepResearch Bench](https://arxiv.org/abs/2506.11763).

The [order](order/aeollm2.csv.gz) and [surrounding](surrounding/aeollm2.csv.gz) files contain model scores and alignment fields. For ranking evaluation we supply [aggregate pair counts](#aeollm-2-report-pairs) and [run totals](aeollm2_stats/reordering_runs.csv). Human ratings, weights and individual report-pair preferences are omitted. The [THUIR dataset card](https://huggingface.co/datasets/THUIR/AEOLLM) lists MIT for its distribution. Consult the respective sources for separately hosted reports and upstream task materials.

### RuVerBench

THU-KEG, Yangda Peng et al. (2026), [Can LLM-as-a-Judge Reliably Verify Rubrics in Agentic Scenarios?](https://aclanthology.org/2026.emnlp-main.2192/). We used the DeepResearch split at [revision 0af0256](https://github.com/THU-KEG/RuVerBench/tree/0af0256870d6322490c7ab15eb6370779b898a37). We selected the RuVerBench coverage annotation for each requirement across 284 answers, encoded `covered` as 1 or 0 and retained identifiers to join scores to labels. No requirement or answer text is included.

The [RuVerBench data license](https://github.com/THU-KEG/RuVerBench/blob/0af0256870d6322490c7ab15eb6370779b898a37/DATA_LICENSE.md) assigns CC BY-NC 4.0 to the project's own annotations. Its [third-party notices](https://github.com/THU-KEG/RuVerBench/blob/0af0256870d6322490c7ab15eb6370779b898a37/THIRD_PARTY_NOTICES.md) distinguish those annotations from the underlying benchmark content, which retains its original terms. Please cite RuVerBench and the relevant sources below.

| ID prefix | Labels | Original source | Paper |
| --- | ---: | --- | --- |
| `DRB2` | 1,160 | [DeepResearch-Bench-II](https://github.com/imlrz/DeepResearch-Bench-II) | [Li et al., 2026](https://arxiv.org/abs/2601.08536) |
| `RB` | 122 | [ResearcherBench](https://github.com/GAIR-NLP/ResearcherBench) | [Xu et al., 2025](https://arxiv.org/abs/2507.16280) |
| `RR` | 333 | [ResearchRubrics](https://huggingface.co/datasets/ScaleAI/researchrubrics) | [Sharma et al., 2026](https://openreview.net/forum?id=ErnvfmSX0P) |

### HelpSteer2

NVIDIA, Zhilin Wang et al. (2024), [HelpSteer2: Open-source dataset for training top-performing reward models](https://arxiv.org/abs/2406.08673). We used the [validation split at revision b738328](https://huggingface.co/datasets/nvidia/HelpSteer2/tree/b738328cec12d3c34e63655296cef22a893113b3) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We selected the five 0–4 ratings for each of 1,038 responses to 519 prompts, reshaped them to one row per attribute and added stable response IDs. The attributes are helpfulness, correctness, coherence, complexity and verbosity. The [scoring instructions](../prompts/inputs.py) describe the scale anchors used in this study. The extract omits the prompt and response text.

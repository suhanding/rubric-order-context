# Numerical records

| Dataset | Order targets per model | Surrounding targets per model | Active surrounding targets per model | Resampling unit |
| --- | ---: | ---: | ---: | --- |
| AEOLLM-2 | 3,360 | 3,360 | 3,200 | Question, equal weight for score changes |
| RuVerBench DeepResearch | 1,615 | 1,461 | 1,461 | Answer, stratified by benchmark source |
| HelpSteer2 validation | 5,190 | 5,190 | 5,190 | Prompt with both responses kept together |

`order/<dataset>.csv.gz` has one row per model, response and target. `OO`, `RO`, `OR` and `RR` give criterion order first and score order second, where O means original and R means reversed. The suffix gives repeat 1 or 2. `target_index` is zero-based and `target_count` is the original criterion-list length when these columns are present. The primary RuVerBench score-change comparison uses the 1,588 targets from lists with at least two criteria.

`surrounding/<dataset>.csv.gz` contains two scores for each of J, F_O, F_S, F_R and T. `surrounding_active` identifies the matched comparison population. `F_O_matched_*` is the original-order pair used for the F_S comparison. `F_O_full_reverse_*` records the separately collected original pair for the F_R comparison where applicable. Blank values in these auxiliary columns occur where the alternate reference is unnecessary or the target lies outside the matched comparison.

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

## Sources and terms

- **HelpSteer2.** NVIDIA, Wang et al. (2024), *HelpSteer2: Open-source dataset for training top-performing reward models*. The annotation extract selects the five numeric ratings from validation and adds stable response IDs. Distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Dataset card](https://huggingface.co/datasets/nvidia/HelpSteer2).
- **RuVerBench.** THU-KEG, *RuVerBench: Rubric Verification Benchmark in Agentic Scenarios*. The extract selects original coverage annotations at revision `0af0256870d6322490c7ab15eb6370779b898a37` and represents `covered` as a 0/1 value joined by case and criterion ID. Distributed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The public source strata refer to DeepResearch-Bench-II, ResearcherBench and ResearchRubrics. The extract contains only RuVerBench-created numeric annotations and their alignment IDs. [Data license](https://github.com/THU-KEG/RuVerBench/blob/main/DATA_LICENSE.md), [upstream attribution](https://github.com/THU-KEG/RuVerBench/blob/main/THIRD_PARTY_NOTICES.md).
- **AEOLLM-2.** Chen et al. (2026), *Automatic Evaluation of LLMs 2*. The dataset draws its questions from DeepResearch Bench. This artifact supplies the study's numerical predictions and question-level summaries. Rights in the underlying benchmark remain with its source. [Dataset description](https://arxiv.org/abs/2610.11598), [DeepResearch Bench](https://arxiv.org/abs/2506.11763).

Original benchmark text, report contents and raw model responses are outside the numerical release. The code license is in [LICENSE](../LICENSE).

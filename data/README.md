# Numerical records

| Dataset | Order targets per model | Surrounding targets per model | Active surrounding targets per model | Resampling unit |
| --- | ---: | ---: | ---: | --- |
| AEOLLM-2 | 3,360 | 3,360 | 3,200 | Question, equal weight for score changes |
| RuVerBench DeepResearch | 1,615 | 1,461 | 1,461 | Answer, stratified by benchmark source |
| HelpSteer2 validation | 5,190 | 5,190 | 5,190 | Prompt with both responses kept together |

`order/<dataset>.csv.gz` has one row per model, response and target. `OO`, `RO`, `OR` and `RR` give criterion order first and score order second, where O means original and R means reversed. The suffix gives repeat 1 or 2. `target_index` is zero-based and `target_count` is the original criterion-list length when these columns are present. The primary RuVerBench score-change comparison uses the 1,588 targets from lists with at least two criteria.

`surrounding/<dataset>.csv.gz` contains two scores for each of J, F_O, F_S, F_R and T. `surrounding_active` identifies the matched comparison population. `F_O_matched_*` is the original-order pair used for the F_S comparison. `F_O_full_reverse_*` records the separately collected original pair for the F_R comparison where applicable. Blank values in these auxiliary columns occur where the alternate reference is unnecessary or the target lies outside the matched comparison.

`model` identifies the scoring model. `cluster_id` is the question, answer or prompt being resampled. `record_id` identifies a scored report, answer or response. `target_id` identifies a criterion or attribute within the record. RuVerBench `source` identifies its public benchmark stratum. HelpSteer2 response and prompt IDs refer to the frozen validation split. Score scales are 0–10 for AEOLLM-2, binary for RuVerBench and 0–4 for HelpSteer2.

`aeollm2_stats/` provides question-level pair summaries. `order_accuracy.csv` and `surrounding_accuracy.csv` provide `pair_correct` and `pair_total` for each run and question. `surrounding_order_accuracy.csv` gives the net number of correctly ordered pairs over the two runs of F_S versus its matched original. `order_pairs.csv` contains strict flips, newly tied pairs, resolved ties, pairs tied in both runs for the specified pair of conditions. The analysis derives Kendall τᵦ from those counts. Each question has 120 unordered report pairs. The release contains no report-pair or target-level human labels for AEOLLM-2.

## Sources and terms

- **HelpSteer2.** NVIDIA, Wang et al. (2024), *HelpSteer2: Open-source dataset for training top-performing reward models*. The annotation extract selects the five numeric ratings from validation and adds stable response IDs. Distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Dataset card](https://huggingface.co/datasets/nvidia/HelpSteer2).
- **RuVerBench.** THU-KEG, *RuVerBench: Rubric Verification Benchmark in Agentic Scenarios*. The extract selects original coverage annotations at revision `0af0256870d6322490c7ab15eb6370779b898a37` and represents `covered` as a 0/1 value joined by case and criterion ID. Distributed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The public source strata refer to DeepResearch-Bench-II, ResearcherBench and ResearchRubrics. The extract contains only RuVerBench-created numeric annotations and their alignment IDs. [Data license](https://github.com/THU-KEG/RuVerBench/blob/main/DATA_LICENSE.md), [upstream attribution](https://github.com/THU-KEG/RuVerBench/blob/main/THIRD_PARTY_NOTICES.md).
- **AEOLLM-2.** Chen et al. (2026), *Automatic Evaluation of LLMs 2*. The dataset draws its questions from DeepResearch Bench. This artifact supplies the study's numerical predictions and question-level summaries. Rights in the underlying benchmark remain with its source. [Dataset description](https://arxiv.org/abs/2610.11598), [DeepResearch Bench](https://arxiv.org/abs/2506.11763).

Original benchmark text, report contents and raw model responses are outside the numerical release. The code license is in [LICENSE](../LICENSE).

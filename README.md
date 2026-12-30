# Beyond Criterion Position

CPU reproduction artifact for *Beyond Criterion Position: Order and Context Effects in Rubric-Based LLM Evaluation*. The supplied numerical records are sufficient to rebuild the results without models or benchmark downloads.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash analysis/reproduce.sh
```

The command verifies the manifest, recomputes the results, checks the manuscript's numerical assertions, and compares the generated outputs against the release. Pass an empty output directory as the first argument to retain the generated files.

| Manuscript item | Source files | Reproduction |
| --- | --- | --- |
| Tables 1–2, datasets and conditions | [Dataset source](results/datasets_source.csv), [condition source](results/design_source.csv), [prompt construction](prompts/build.py) | `bash analysis/reproduce.sh` |
| RQ1 and Figure 1 | [Figure source](results/figure1_source.csv), [report-pair flips](results/report_pair_flips.csv), [ranking stability](results/report_ranking_stability.csv), [signed position effects](results/ruverbench_position_effects.csv) | `bash analysis/reproduce.sh` |
| RQ1, individual questions and reversal of both orders | [Flips by question](results/report_pair_flips_by_question.csv), [AEOLLM-2 pair outcomes](results/matched_order_pairs.csv), [RuVerBench and HelpSteer2 score changes](results/matched_order_scores.csv) | `bash analysis/reproduce.sh` |
| RQ2 and Figure 2 | [Figure source](results/figure2_source.csv), [paired gaps](results/paired_gaps.csv), [F_S/F_R ratios](results/reversal_ratios.csv) | `bash analysis/reproduce.sh` |
| RQ3 and Table 3 | [90 displayed cells and intervals](results/agreement_display.csv), [order agreement](results/order_agreement.csv), [surrounding agreement, including F_S](results/surrounding_agreement.csv), [RuVerBench label-conditional rates](results/ruverbench_label_rates.csv) | `bash analysis/reproduce.sh` |
| Supplementary comparisons | [Readable tables](tables/agreement_levels.md), [agreement by run](results/agreement_levels.csv), [order alignment](results/order_alignment.csv), [mean scores](results/order_score_levels.csv) | `bash analysis/reproduce.sh` |
| Multiple comparisons | [Holm and BH by model](tables/multiple_testing.md), [individual p-values and decisions](results/multiple_testing.csv) | `bash analysis/reproduce.sh` |
| Request diagnostics | [Coverage and retries](tables/request_diagnostics.md), [model summaries](results/request_diagnostics.csv), [archived counts](data/request_diagnostics.csv) | `bash analysis/reproduce.sh` |
| Numerical claims in the main text | [Claim-to-row index](results/claims.md) | `bash analysis/reproduce.sh` |

## Reading the order comparisons

The first letter in `OO`, `RO`, `OR` and `RR` gives the order of the criteria. The second gives the requested score order. O denotes the original order and R the reverse.

**Reversing one order.** The [question-level results](results/report_pair_flips_by_question.csv) give strict flip counts and rates for each of six models on each of ten AEOLLM-2 questions. For each question, both reversal rates exceed the repeat rate for every model. Each rate pools four comparisons of the same 120 report pairs. The [counting rules](data/README.md#aeollm-2-report-pairs) list those comparisons.

**Reversing both orders.** Comparing `OO` with `RR` keeps the two orders aligned. This descriptive comparison shows how often decisions change under joint reversal. It cannot isolate the effect of a mismatch. [AEOLLM-2](results/matched_order_pairs.csv) measures strict ranking flips. [RuVerBench and HelpSteer2](results/matched_order_scores.csv) measure the fraction of binary judgments that change and the mean absolute score change, respectively.

For example, Llama-3.1-8B reverses its preference in 862 of 2,400 pair observations (35.9%). Counting all transitions, including those involving ties, 460 judgments become correct and 434 become incorrect. That net gain of 26 moves accuracy from 59.6% to 60.7%.

**Matched and mismatched orders.** The [supplementary tables](tables/agreement_levels.md) compare mean human agreement under OO and RR with the mean under RO and OR. On RuVerBench, the matched mean is higher for all six models by 1.25–6.11 percentage points. Excluding single-requirement answers gives a range of 1.28–6.22 points. On AEOLLM-2, three models have higher agreement under matched orders and three have lower agreement. On HelpSteer2, four have higher agreement and two have lower agreement. These descriptive differences summarize the four tested configurations. They do not establish a general penalty for mismatched orders.

For [absolute agreement](results/agreement_levels.csv), choose the F_O control from the same design as the condition of interest. [The data notes](data/README.md#agreement-levels) explain the controls and the reconstructed Llama-3.3-70B F_R value. [The numerical note](data/README.md#ties-in-weighted-report-totals) documents how arithmetic near a tie can affect the AEOLLM-2 counts.

Run `python -m unittest discover -s checks` from the repository root to test the counting rules, agreement measures, multiple comparisons, request coverage, prompt formats and score alignment offline.

## Analysis details

- [Score-change tests](results/score_change_pvalues.csv) and [human-agreement tests](results/human_agreement_pvalues.csv) report two-sided paired-bootstrap p-values. From the 5,000 draws, take the smaller of the counts at or below zero and at or above zero, denoted by `k`. The reported p-value is `min(1, 2 * (k + 1) / 5001)`. Draws within `1e-12` of zero count in both tails. Table 3 marks raw p-values below 0.05 in bold.
- The [sensitivity analysis](tables/multiple_testing.md) applies Holm and Benjamini–Hochberg (BH) separately to each of 11 comparisons. Each family contains the same 18 model–dataset combinations. Both adjustments retain all 18 effects above repeat variability for each of the two order reversals and for surrounding reordering with a fixed target. Agreement results vary more across adjustments. Of the 90 Table 3 entries, 39 meet the raw threshold, 23 pass Holm and 29 pass BH.
- RQ1 uses both repeats of the four criterion order × score order combinations. Each order comparison averages both edges that change only the specified order. The RuVerBench score-change analysis excludes 27 single-criterion targets, leaving 1,588. Table 3 uses all 1,615 RuVerBench targets for its two order contrasts, each against (O,O). See [data documentation](data/README.md).
- RQ2 uses matched targets and repeat-specific differences. The excess subtracts the average within-condition repeat distance across the two conditions. Figure 2 displays the descriptive F_O repeat from the runs matched to F_S. J and T distances use the F_O pair from their scoring-scope comparison.
- For Qwen3.5-9B and Gemma-3-12B on AEOLLM-2, both reorder comparisons use separately collected original-order controls. F_R and F_S each retain their own original pair. The corresponding columns are documented in [data](data/README.md). The additional `shared_F_O` sensitivity in [paired gaps](results/paired_gaps.csv) uses the scoring-scope F_O pair for all three distances.
- All reported confidence intervals are pointwise 95% paired intervals from 5,000 cluster draws. AEOLLM-2 resamples questions, RuVerBench resamples answers within source, and HelpSteer2 resamples prompts. The analysis uses fixed seeds and a fixed draw order for each comparison. The supplementary [axis tests](results/axis_tests.csv) report separate Holm-adjusted sign-flip tests. The bootstrap p-values and confidence intervals reported in the paper are unadjusted.
- Table 3 displays percentage-point changes for AEOLLM-2 and RuVerBench and changes in mean attribute Spearman correlation for HelpSteer2. [The 90 display rows](results/agreement_display.csv) contain unrounded estimates and intervals to the precision of the numerical release. [Surrounding agreement](results/surrounding_agreement.csv) adds all 18 F_S comparisons omitted from Table 3.

## Inference settings

The documented serving runs used vLLM 0.25.1, a 32,768-token context, temperature zero and schema-constrained score-only responses. Qwen models disabled thinking. AEOLLM-2 instructions were in Chinese and the other instructions were in English. The RQ1 generation caps were 256 tokens for AEOLLM-2 and HelpSteer2 and 1,024 for RuVerBench. Single-score caps were 256 for AEOLLM-2 and 128 for both other datasets. Prompts passed tokenizer-native full-payload checks.

**Prompt and output formats.** For RQ1, all three datasets use JSON objects keyed by stable criterion IDs. We verify the requested key order and align scores by ID. For RQ2 and RQ3, joint scoring (`J`) uses the original criterion and score orders. On AEOLLM-2, all six models used a dimension-specific score array in display order for `J`. On RuVerBench and HelpSteer2, `J` uses the same protocol as `(O,O)`. See the [templates, schemas, synthetic examples and validation tests](prompts/README.md).

**Request coverage.** All 94,176 scheduled RQ1 requests produced a valid result. Of these, 83,600 have first-attempt records and all passed the historical parser on the first recorded attempt. The remaining 10,576 have only final counts. The [diagnostic tables](tables/request_diagnostics.md) also show three requests with retries in a separate HelpSteer2 single-score experiment. The [data notes](data/README.md#request-diagnostics) explain which counters were retained and what they measure.

| Model | Model repository | Resolved checkpoint revision |
| --- | --- | --- |
| Qwen3.5-9B | Qwen/Qwen3.5-9B | `c202236235762e1c871ad0ccb60c8ee5ba337b9a` |
| Qwen3.5-27B | Qwen/Qwen3.5-27B | `fc05daec18b0a78c049392ed2e771dde82bdf654` |
| Gemma-3-12B | google/gemma-3-12b-it | `96b6f1eccf38110c56df3a15bffe176da04bfd80` |
| Gemma-3-27B | google/gemma-3-27b-it | `005ad3404e59d6023443cb575daa05336842228a` |
| Llama-3.1-8B | meta-llama/Llama-3.1-8B-Instruct | `0e9e39f249a16976918f6564b8830bc894c89659` |
| Llama-3.3-70B | meta-llama/Llama-3.3-70B-Instruct | `6f6073b423013f6a7d4d9f39144961bfbfbc386b` |

The listed revisions for Gemma-3-12B and Llama-3.1-8B come from other runs because their AEOLLM-2 `J` runs did not record checkpoint revisions.

The [data documentation](data/README.md) describes the numerical schemas, sources and licenses.

# Beyond Criterion Position: Order and Context Effects in Rubric-Based LLM Evaluation

**Suhan Ding, Hanpei Fang, and Tetsuya Sakai** · Waseda University

WSDM 2027 short paper · Hong Kong, China · [BibTeX](citation.bib) · [Citation metadata](CITATION.cff)

We study how an LLM judge scores an answer when we change the order of the criteria, the order of the requested scores, or which criteria the judge sees and scores. Across six models and three datasets, reversing either order changes scores more than repeating the same prompt. On AEOLLM-2, reversing the requested score order flips up to 39% of report-pair preferences.

This repository reproduces the analysis from saved numerical scores, annotation extracts and aggregate counts. After setup, it runs offline on a CPU. The [prompt examples](prompts/README.md) illustrate all nine conditions with synthetic inputs. Running the judges again would require the original benchmark inputs and model checkpoints.

The included annotation extracts have [dataset-specific licenses](data/README.md#sources-and-terms). The RuVerBench labels are for **noncommercial use only**.

## Reproduce the results

Use Python 3.12 and Bash from the repository root. On Linux or macOS, run the following commands.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash analysis/reproduce.sh
```

On Windows, use Git Bash with `python` pointing to Python 3.12.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
bash analysis/reproduce.sh
```

The script verifies [file checksums](manifest.json), rebuilds the results, checks the paper's numerical claims and compares the outputs with the committed files. A successful run ends with `All regenerated CSVs, figures, and tables match the release`.

To keep the 28 CSVs, six tables, two paper figures (PDF) and two supplementary figures (SVG), run `bash analysis/reproduce.sh rebuilt` with a new or empty directory. The [plotting script](analysis/make_figures.py) draws all four figures from the rebuilt CSVs. To run the offline unit tests, use `python -m unittest discover -s checks`.

## Find a result

| Question | Paper and outputs | Numerical records |
| --- | --- | --- |
| What did each judge see and score? | [Table 1. Datasets](tables/datasets.md) · [Table 2. Conditions](tables/design.md) · [Prompts](prompts/README.md) | [Datasets](results/datasets_source.csv) · [Conditions](results/design_source.csv) |
| RQ1. How does order affect scores and rankings? | [Figure 1](figures/order_repeat.pdf) · [Flips by question](figures/report_pair_flips_by_question.svg) | [Figure 1 data](results/figure1_source.csv) · [By question](results/report_pair_flips_by_question.csv) · [Pair flips](results/report_pair_flips.csv) · [Ranking stability](results/report_ranking_stability.csv) · [Position effects](results/ruverbench_position_effects.csv) |
| RQ2. What changes when surrounding criteria change? | [Figure 2](figures/surrounding.pdf) · [Reversal ratios](results/reversal_ratios.csv) | [Figure data](results/figure2_source.csv) · [Paired gaps](results/paired_gaps.csv) |
| RQ3. How do scores agree with human judgments? | [Table 3](tables/agreement.tex) · [90 estimates and intervals](results/agreement_display.csv) | [Order](results/order_agreement.csv) · [Scoring scope and surrounding criteria](results/surrounding_agreement.csv) · [Label-specific rates](results/ruverbench_label_rates.csv) |

The [claim index](results/claims.md) gives the row filters for the paper's numerical statements. See the [data guide](data/README.md) for populations, score scales, resampling units and [terms of reuse](data/README.md#sources-and-terms).

### Supplementary analyses

- The [order alignment figure](figures/order_alignment.svg) compares matched and mismatched orders. The [agreement tables](tables/agreement_levels.md) give absolute values for all four settings. See also [per-run agreement](results/agreement_levels.csv), [alignment contrasts](results/order_alignment.csv) and [mean scores](results/order_score_levels.csv).
- [Multiple comparisons](tables/multiple_testing.md) show which results pass Holm or Benjamini–Hochberg adjustment. The [198 individual tests](results/multiple_testing.csv) include the original and adjusted p-values.
- [Request diagnostics](tables/request_diagnostics.md) summarize [archived counts](data/request_diagnostics.csv) by [model and scoring protocol](results/request_diagnostics.csv), including coverage gaps.

## Reading the order comparisons

The first letter in `OO`, `RO`, `OR` and `RR` gives the order of the criteria. The second gives the requested score order. O denotes the original order and R the reverse.

**Reversing one order.** On all ten AEOLLM-2 questions, each of the six judges flips more report-pair preferences when we reverse either order than when we repeat the same prompt. A flip occurs when the judge strictly prefers one report in a pair and then strictly prefers the other. Each rate pools [four comparisons of the same 120 pairs](data/README.md#aeollm-2-report-pairs).

![AEOLLM-2 strict flip rates by question for six judges. Triangles show repeats, circles show criterion-order reversals and squares show score-order reversals.](figures/report_pair_flips_by_question.svg)

The horizontal axis retains the original question IDs. The three means in each panel follow the legend order. For example, reversing the requested score order flips 39.0% of preferences for Llama-3.1-8B [across all ten questions](results/report_pair_flips.csv) and 48.5% [on question 5](results/report_pair_flips_by_question.csv).

**Reversing both orders.** Comparing `OO` with `RR` keeps the two orders aligned. This descriptive comparison shows how often decisions change under joint reversal. It cannot isolate the effect of a mismatch. [AEOLLM-2](results/matched_order_pairs.csv) measures strict ranking flips. [RuVerBench and HelpSteer2](results/matched_order_scores.csv) measure the fraction of binary judgments that change and the mean absolute score change, respectively.

For example, Llama-3.1-8B reverses its preference in 862 of 2,400 pair observations (35.9%). Counting all transitions, including those involving ties, 460 judgments become correct and 434 become incorrect. That net gain of 26 moves accuracy from 59.6% to 60.7%.

**Matched and mismatched orders.** We compare mean agreement with human judgments under matched orders (`OO` and `RR`) with that under mismatched orders (`RO` and `OR`). On RuVerBench, agreement is higher under matched orders for all six models, by 1.25–6.11 percentage points. Excluding answers with only one requirement gives a similar range of 1.28–6.22 points.

On AEOLLM-2, three models show higher agreement under matched orders and three show lower agreement. On HelpSteer2, four models show higher agreement and two show lower agreement.

![Matched minus mismatched agreement for six judges. All six differences are positive on RuVerBench. The direction varies by judge on AEOLLM-2 and HelpSteer2.](figures/order_alignment.svg)

These [descriptive comparisons](results/order_alignment.csv) cover the [four tested order configurations](tables/agreement_levels.md). They do not establish a general penalty for mismatched orders.

For [absolute agreement](results/agreement_levels.csv), choose the F_O control from the same design as the condition of interest. [The data notes](data/README.md#agreement-levels) explain the controls and the reconstructed Llama-3.3-70B F_R value. [The numerical note](data/README.md#ties-in-weighted-report-totals) documents how arithmetic near a tie can affect the AEOLLM-2 counts.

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

## Citation

Please cite the paper when using the analysis or results. For a reproducible reference to the software, also record the commit used (`git rev-parse HEAD` in a Git checkout).

Suhan Ding, Hanpei Fang, and Tetsuya Sakai. 2027. **Beyond Criterion Position: Order and Context Effects in Rubric-Based LLM Evaluation**. In *Proceedings of the Twentieth ACM International Conference on Web Search and Data Mining* (WSDM '27). Association for Computing Machinery, New York, NY, USA, 5 pages. DOI `10.1145/3862322.3877496`.

[Download BibTeX](citation.bib) · [CITATION.cff](CITATION.cff) · [Dataset citations](data/README.md#sources-and-terms)

## License

The code and original documentation in this repository are released under the [MIT License](LICENSE).

The numerical annotation extracts retain their original licenses. [HelpSteer2 ratings](data/README.md#helpsteer2) are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and [RuVerBench coverage labels](data/README.md#ruverbench) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). For [AEOLLM-2](data/README.md#aeollm-2), we provide model predictions and aggregate statistics only.

See the [data documentation](data/README.md#sources-and-terms) for attribution, modifications, and dataset-specific terms. Reuse of the original datasets and models remains subject to their respective licenses.

## Acknowledgments

This work was supported by Waseda University’s Global Research Center (GRC) Support Program (Project No. GRC-kojin-2504) and JST SPRING (Grant Number JPMJSP2128).

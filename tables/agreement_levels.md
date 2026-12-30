# Human agreement by condition

Each entry averages two runs. Matched averages OO and RR. Mismatched averages RO and OR. The last column gives matched minus mismatched, calculated before display rounding.

The last table for each dataset places each original-order control beside its comparison. Use the first F_O for J and T, the second for F_S and the third for F_R. Repeated controls can refer to the same runs. See the [counting rules](../data/README.md#agreement-levels).

## AEOLLM-2

Pair accuracy (%). Differences are in percentage points.

### Order comparisons (1,200 pairs per run)

| Model | OO | RO | OR | RR | Matched | Mismatched | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 80.67 | 78.54 | 79.79 | 79.38 | 80.02 | 79.17 | +0.85 |
| Qwen3.5-27B | 79.67 | 79.96 | 81.92 | 80.79 | 80.23 | 80.94 | -0.71 |
| Gemma-3-12B | 73.46 | 73.58 | 73.63 | 76.29 | 74.88 | 73.60 | +1.27 |
| Gemma-3-27B | 75.71 | 76.88 | 76.08 | 75.08 | 75.40 | 76.48 | -1.08 |
| Llama-3.1-8B | 59.58 | 59.92 | 56.54 | 60.67 | 60.13 | 58.23 | +1.90 |
| Llama-3.3-70B | 70.29 | 71.42 | 69.17 | 69.21 | 69.75 | 70.29 | -0.54 |

### Scoring scope and reordering (1,200 pairs per run)

| Model | F_O (scope) | J | T | F_O (for F_S) | F_S | F_O (for F_R) | F_R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 78.29 | 79.75 | 81.75 | 78.46 | 78.96 | 78.46 | 77.58 |
| Qwen3.5-27B | 81.04 | 81.63 | 82.00 | 81.25 | 81.21 | 81.25 | 80.67 |
| Gemma-3-12B | 73.63 | 74.92 | 73.00 | 74.67 | 74.00 | 73.58 | 75.13 |
| Gemma-3-27B | 75.25 | 74.13 | 79.17 | 74.96 | 76.46 | 74.96 | 77.58 |
| Llama-3.1-8B | 68.13 | 63.88 | 64.46 | 67.46 | 67.29 | 67.46 | 67.21 |
| Llama-3.3-70B | 67.58 | 73.63 | 72.46 | 67.58 | 65.71 | 67.58 | 64.88† |

† Llama-3.3-70B F_R uses a reconstruction from saved scores (777 and 780 correct pairs). No independent archived total was available.

## RuVerBench

Label accuracy (%). Differences are in percentage points.

### Order comparisons (1,615 requirements per run)

| Model | OO | RO | OR | RR | Matched | Mismatched | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 85.29 | 76.19 | 81.73 | 84.21 | 84.75 | 78.96 | +5.79 |
| Qwen3.5-27B | 88.73 | 86.90 | 87.43 | 88.11 | 88.42 | 87.17 | +1.25 |
| Gemma-3-12B | 59.69 | 52.76 | 52.48 | 57.77 | 58.73 | 52.62 | +6.11 |
| Gemma-3-27B | 65.67 | 60.56 | 61.11 | 64.21 | 64.94 | 60.84 | +4.10 |
| Llama-3.1-8B | 55.33 | 54.06 | 49.44 | 57.71 | 56.52 | 51.75 | +4.77 |
| Llama-3.3-70B | 75.60 | 71.98 | 66.04 | 72.66 | 74.13 | 69.01 | +5.12 |

### Multiple requirements only (1,588 requirements per run)

| Model | OO | RO | OR | RR | Matched | Mismatched | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 85.17 | 75.91 | 81.55 | 84.07 | 84.62 | 78.73 | +5.89 |
| Qwen3.5-27B | 88.92 | 87.06 | 87.59 | 88.29 | 88.60 | 87.33 | +1.28 |
| Gemma-3-12B | 59.38 | 52.33 | 52.05 | 57.43 | 58.41 | 52.19 | +6.22 |
| Gemma-3-27B | 65.46 | 60.26 | 60.83 | 63.98 | 64.72 | 60.55 | +4.17 |
| Llama-3.1-8B | 55.01 | 53.75 | 49.02 | 57.46 | 56.23 | 51.39 | +4.85 |
| Llama-3.3-70B | 75.57 | 71.88 | 65.84 | 72.58 | 74.07 | 68.86 | +5.21 |

### Scoring scope and reordering (1,461 requirements per run)

| Model | F_O (scope) | J | T | F_O (for F_S) | F_S | F_O (for F_R) | F_R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 72.28 | 85.73 | 86.79 | 72.52 | 76.11 | 72.52 | 72.83 |
| Qwen3.5-27B | 80.22 | 89.87 | 85.39 | 80.22 | 80.90 | 80.22 | 79.64 |
| Gemma-3-12B | 58.83 | 59.34 | 70.94 | 58.45 | 58.11 | 58.45 | 56.95 |
| Gemma-3-27B | 44.87 | 65.74 | 61.77 | 44.87 | 46.30 | 44.87 | 45.52 |
| Llama-3.1-8B | 62.39 | 54.89 | 66.29 | 62.59 | 64.58 | 62.59 | 60.54 |
| Llama-3.3-70B | 77.24 | 76.80 | 83.57 | 77.24 | 78.85 | 77.24 | 77.52 |

## HelpSteer2

Mean attribute Spearman correlation.

### Order comparisons (5,190 attribute ratings per run)

| Model | OO | RO | OR | RR | Matched | Mismatched | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 0.3802 | 0.3598 | 0.4053 | 0.3965 | 0.3883 | 0.3825 | +0.0058 |
| Qwen3.5-27B | 0.4299 | 0.4229 | 0.4280 | 0.4254 | 0.4276 | 0.4255 | +0.0022 |
| Gemma-3-12B | 0.3661 | 0.3806 | 0.3862 | 0.3926 | 0.3794 | 0.3834 | -0.0040 |
| Gemma-3-27B | 0.3495 | 0.3733 | 0.3673 | 0.3507 | 0.3501 | 0.3703 | -0.0202 |
| Llama-3.1-8B | 0.2864 | 0.2666 | 0.2770 | 0.2648 | 0.2756 | 0.2718 | +0.0038 |
| Llama-3.3-70B | 0.4028 | 0.3905 | 0.4189 | 0.4069 | 0.4049 | 0.4047 | +0.0002 |

### Scoring scope and reordering (5,190 attribute ratings per run)

| Model | F_O (scope) | J | T | F_O (for F_S) | F_S | F_O (for F_R) | F_R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5-9B | 0.3827 | 0.3802 | 0.3907 | 0.3819 | 0.3697 | 0.3819 | 0.3734 |
| Qwen3.5-27B | 0.4233 | 0.4299 | 0.4167 | 0.4214 | 0.4228 | 0.4214 | 0.4201 |
| Gemma-3-12B | 0.3495 | 0.3661 | 0.3485 | 0.3499 | 0.3500 | 0.3499 | 0.3734 |
| Gemma-3-27B | 0.3392 | 0.3495 | 0.3587 | 0.3392 | 0.3425 | 0.3392 | 0.3629 |
| Llama-3.1-8B | 0.2569 | 0.2864 | 0.2847 | 0.2578 | 0.2585 | 0.2578 | 0.2648 |
| Llama-3.3-70B | 0.4044 | 0.4028 | 0.3906 | 0.4044 | 0.4069 | 0.4044 | 0.4044 |

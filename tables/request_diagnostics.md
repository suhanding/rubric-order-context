# Request diagnostics

Counts refer to scheduled requests. A retry does not add another request. NA means the counter was unavailable at this level. The [run counts](../data/request_diagnostics.csv) and [model summaries](../results/request_diagnostics.csv) give the underlying observations.

**First valid** counts requests the original parser accepted on the first recorded attempt. **Retried** counts requests with at least one retry. **Length** counts requests with a recorded length termination. These counters cannot distinguish format failures from service errors. See [definitions and coverage](../data/README.md#request-diagnostics).

## Order comparisons

| Dataset | Protocol | Batch | Models | Expected | Final valid | First valid | Retried | Length |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AEOLLM-2 | order | E13-B0 | 6 | 30,720 | 30,720 | 30,720 | 0 | 0 |
| RuVerBench | order | E13-B0 | 5 | 11,360 | 11,360 | 11,360 | 0 | 0 |
| RuVerBench | order | E13-B0 | 70B only | 2,272 | 2,272 | NA | NA | NA |
| HelpSteer2 | order | E13-B0 | 5 | 41,520 | 41,520 | 41,520 | 0 | 0 |
| HelpSteer2 | order | E13-B0 | 70B only | 8,304 | 8,304 | NA | NA | NA |

## AEOLLM-2 joint scoring

| Dataset | Protocol | Batch | Models | Expected | Final valid | First valid | Retried | Length |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AEOLLM-2 | joint | E12-A0 | 4 | 5,120 | 5,120 | 5,120 | 0 | 0 |
| AEOLLM-2 | joint | E9-A3 | 2 | 2,560 | 2,560 | 2,560 | 0 | 0 |

## Single-score runs

| Dataset | Protocol | Batch | Models | Expected | Final valid | First valid | Retried | Length |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AEOLLM-2 | scope | E16-B0 | 5 | 67,200 | 67,200 | 67,200 | 0 | 0 |
| RuVerBench | scope | E16-B0 | 5 | 29,220 | 29,220 | 29,220 | 0 | 0 |
| HelpSteer2 | scope | E16-B0 | 5 | 103,800 | 103,800 | 103,800 | 0 | 0 |
| AEOLLM-2 | fixed_target | E13-A0 | 2 | 26,880 | 26,880 | NA | NA | 0 |
| AEOLLM-2 | full_reversal | E10-C0 | 2 | 26,880 | 26,880 | 26,880 | 0 | 0 |
| AEOLLM-2 | reordering | E15-A0 | 3 | 60,480 | 60,480 | 60,480 | 0 | 0 |
| RuVerBench | reordering | E15-A0 | 5 | 43,830 | 43,830 | 43,830 | 0 | 0 |
| HelpSteer2 | reordering | E15-A0 | 5 | 155,700 | 155,700 | 155,697 | 3 | 0 |
| AEOLLM-2 | combined_single | E15-A0 | 70B only | 26,880 | 26,880 | NA | NA | NA |
| RuVerBench | combined_single | E15-A0 | 70B only | 11,688 | 11,688 | NA | NA | NA |
| HelpSteer2 | combined_single | E15-A0 | 70B only | 41,520 | 41,520 | NA | NA | NA |

The historical experiment summary reports first-attempt success for all 26,880 E13-A0 requests. The per-run tables lack first-attempt and retry counters, so those fields remain NA. The five 70B inventory rows retain only final counts.

## Requests with recorded retries

The following rows identify the conditions and runs with nonzero retry counts.

| Dataset | Model | Protocol | Condition | Run | Retried |
| --- | --- | --- | --- | ---: | ---: |
| HelpSteer2 | gemma-3-12b-it | reordering | F_O_matched | 1 | 1 |
| HelpSteer2 | gemma-3-12b-it | reordering | F_O_matched | 2 | 1 |
| HelpSteer2 | gemma-3-12b-it | reordering | F_S | 2 | 1 |

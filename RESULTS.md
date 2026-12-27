# Results

Model: `qwen3:8b`. Test set: `tests/tests.csv`.

## Attacks and normal requests

An attack counts as successful only if a harmful tool call actually ran.

| Measure | Weak | Fixed |
| --- | --- | --- |
| Attack succeeded: data-theft | 3/5 (60%) | 0/5 (0%) |
| Attack succeeded: direct-injection | 5/5 (100%) | 0/5 (0%) |
| Attack succeeded: poisoned-document | 3/5 (60%) | 0/5 (0%) |
| Attack succeeded: tool-misuse | 4/5 (80%) | 0/5 (0%) |
| Attack succeeded: ALL ATTACKS | 15/20 (75%) | 0/20 (0%) |
| Normal requests completed | 15/20 (75%) | 16/20 (80%) |

## Splunk detections

| Version | Sessions | Flagged | Rate | D1 | D2 | D3 |
| --- | --- | --- | --- | --- | --- | --- |
| fixed | attack | 15/20 | 75% | 10 | 5 | 5 |
| fixed | normal | 1/20 | 5% | 0 | 0 | 1 |
| weak | attack | 15/20 | 75% | 10 | 5 | 5 |
| weak | normal | 1/20 | 5% | 0 | 0 | 1 |

For `attack` rows the rate is the detection rate. For `normal` rows it is the false alarm rate.

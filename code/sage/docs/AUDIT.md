# SAGE format, calibration and escalation audit

The frozen TF-IDF router uses both task wording and benchmark format cues. Its overall ranking performance hides weak separation among function tasks. The audit found an alternative worth testing on fresh problems, but retained the deployed policy and the original benchmark artifacts.

Reproduce with `python -m sage.experiments.audit.audit` from `code/`. The audit uses the saved group split and the existing local MiniLM encoder and embedding cache. It writes [audit_results.json](../experiments/audit/audit_results.json) without updating the router or benchmark outputs. Reconstructed candidates and new ablations are compared on the original validation partition. The frozen router's grouped holdout outcomes are descriptive.

## Easy and hard tasks

Triplets are in model order 3B / 7B / 14B. Success predictions and token estimates are means from the saved router.

| Group | N | Predicted success | Estimated tokens | Verified fixed-model pass@1 | SAGE pass@1 |
|---|---:|---|---|---|---:|
| Function | 76 | 61.0 / 76.9 / 80.4% | 455 / 358 / 413 | 75.0 / 86.8 / 89.5% | 90.8% |
| Stdin/stdout | 137 | 14.0 / 17.5 / 22.9% | 996 / 745 / 957 | 20.4 / 20.4 / 25.5% | 22.6% |
| Labeled easy | 48 | 21.3 / 26.9 / 33.8% | 924 / 694 / 879 | 33.3 / 37.5 / 45.8% | 41.7% |
| Labeled hard | 19 | 8.0 / 10.0 / 13.2% | 1,067 / 798 / 1,028 | 10.5 / 0 / 0% | 0% |

The exact reported prompts were unavailable. In matched illustrative stdin/stdout probes, even summation scored 40.1 / 50.7 / 57.8% with 722 / 538 / 703 estimated tokens and selected 7B. Range-add/min scored 19.4 / 33.3 / 45.3% with 804 / 600 / 770 estimated tokens and selected 14B. Switching the I/O contract to a function raised 7B estimates by 23.3 and 18.4 points. Reducing bounds from 200,000 to 50 raised them by only 1.2 and 1.4 points. These paired interventions change prompt text and show model sensitivity on these examples.

Format markers such as `def`, `return`, and `function` rank among strong positive TF-IDF coefficients. A format-only training-rate control reached validation AUC 0.75–0.80, versus 0.86–0.90 for full TF-IDF. Holdout AUC for 7B and 14B within the function slice fell to 0.43 and 0.44, with only 10 and 8 failures respectively. The task formats also come from different benchmark sources, so the aggregate gap combines format, source, task mix and actual solve-rate differences. Difficulty labels were used only for slicing. The 19 hard tasks all came from CodeContests. None passed on 7B or 14B in the archive, so that slice alone cannot establish a benefit from escalation.

## Labels and calibration

Of 1,073 training tasks, 349 / 432 / 482 passed for the three models (32.5 / 40.3 / 44.9%). Function-task pass rates were 65.7 / 80.5 / 84.0%. Stdin/stdout rates were 12.9 / 16.5 / 21.8%. The models learn these imbalanced archived outcomes directly. Each task–model pair supplies one binary verdict.

On the grouped holdout, mean predicted success was 30.8 / 38.7 / 43.4% versus observed 39.9 / 44.1 / 48.4%. Per-model Brier scores were .158 / .121 / .122 and five-bin calibration errors were .094 / .090 / .087. The hard slice overpredicted 7B and 14B success, while the aggregate estimates understated success. These are descriptive estimates from a small internal holdout. No probability adjustments were made.

The playground labels the old below-50% flag **Low predicted success**. It separately shows the penalized score lead over the runner-up, a measure of closeness under the current policy. The score lead is in policy units. The playground also identifies when a different model has the highest unpenalized success estimate.

## Penalty sensitivity

| Lambda | Validation pass@1 | Validation workload | Holdout pass@1 | Holdout workload | Holdout 14B picks |
|---|---:|---:|---:|---:|---:|
| 0 | 42.99% | 10,010 | 49.30% | 9,661 | 173 |
| .025 | 42.99% | 6,609 | 47.89% | 6,384 | 116 |
| .05 | 42.06% | 4,778 | 46.01% | 4,702 | 76 |
| **.075 deployed** | **40.65%** | **4,147** | **46.95%** | **3,936** | **54** |

The deployed penalty moved 119 holdout tasks away from 14B when it had the highest predicted success. In that subset, 14B passed where the deployed choice failed on eight tasks, and the deployed choice passed where 14B failed on four. The .025 policy gained five validation passes at about 59% higher validation workload than the deployed policy. The holdout sweep is a sensitivity check and was excluded from policy selection.

## Validation feature comparison

Each row uses its lowest-workload qualifying policy under the original 40.46% validation accuracy floor. Workload is billions of parameters × combined tokens.

| Candidate | Verified pass@1 | Workload |
|---|---:|---:|
| Existing TF-IDF | 40.65% | 4,147 |
| Existing MiniLM | 40.65% | 4,685 |
| Existing hybrid | 40.65% | 4,287 |
| Statement-only TF-IDF | 42.06% | 4,925 |
| MiniLM + complexity cues | 40.65% | 4,076 |
| Statement TF-IDF + MiniLM | 40.65% | 5,044 |
| Statement TF-IDF + MiniLM + complexity cues | 40.65% | 4,861 |

The complexity features encode explicit upper-bound magnitude and counts, plus prompt mentions of updates, queries, ranges, extrema, dynamic operations, graphs and complexity expressions. They are inputs to the learned classifiers and regressors. Stripping trailing I/O or sample sections reduces explicit format cues while preserving some source-specific wording. The semantic candidate with added cues saved 1.7% validation workload versus deployed TF-IDF at equal accuracy. Such a small validation gain does not establish a deployment improvement. The existing hybrid achieved lower validation Brier scores for all three models despite its higher routing workload. All ablations used archived outcomes and no new coding inference.

The probe results argue against adopting the cue-rich candidates. With large bounds, MiniLM plus complexity cues estimated under 1% success for all three models on range-add/min and picked 3B. The cue-rich statement hybrid also picked 3B. These hand-authored probes have no verifier outcomes. The extreme estimates show sensitivity to the cues, while the cue-free statement hybrid chose 3B for each summation variant and 14B for each range-add/min variant at higher validation workload.


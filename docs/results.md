# Benchmark and results

| Source | Tasks |
|---|---:|
| APPS | 600 |
| MBPP | 387 |
| CodeContests | 350 |
| HumanEval+ | 163 |

The dataset has 550 function tasks and 950 stdin/stdout tasks. See the [dataset manifest](https://github.com/prateek071011/UCS-503P/blob/main/code/coding-benchmark/dataset/dataset_manifest.json) and [attribution](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/DATA_ATTRIBUTION.md).

| Strategy | Verified pass@1 | Solved | Mean workload proxy |
|---|---:|---:|---:|
| 3B | 39.91% | 85 | 2,328 |
| 7B | 44.13% | 94 | 4,279 |
| 14B | 48.36% | 103 | 10,594 |
| **SAGE** | **46.95%** | **100** | **3,936** |
| Compute-matched random | 41.55% expected | — | 3,936 expected |
| Observed oracle | 54.46% | 116 | 2,652 |

![Accuracy–workload trade-off](code/sage/outputs/tradeoff.png)

Workload is billions of parameters multiplied by total tokens. SAGE used 5.78% fewer tokens than 14B and exceeded the random baseline by 5.40 percentage points. The oracle sees archived outcomes and establishes an observed upper bound. The workload proxy has no FLOPs, energy or cost units.

## Experiment journey

The original grouped TF-IDF, MiniLM, and hybrid candidates each recorded 40.65% validation pass@1 at qualifying policies. TF-IDF had the lowest mean validation workload at 4,147 versus 4,685 and 4,287. The earlier semantic logistic/KNN comparison used a different, 225-problem test split. Its selected logistic policy recorded 46.22% there.

The statement-normalization and complexity study selected statement-only TF-IDF at 45.07% grouped holdout pass@1 with 53.21% workload savings. Its stability gate was missed and the candidate stayed experimental. The audit also studied format sensitivity, numerical bounds, calibration, allocation, and resource-penalty sensitivity. See the [experiment registry](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/experiments/README.md).

## Limitations and future work

Benchmark source and problem format are confounded, and the grouped holdout was previously inspected. Format normalization improved invariance to tested edits while reducing paraphrase agreement. Fresh cross-source evaluation, stronger calibration and more varied paraphrase tests would help validate generalization. Archived generation times came from different machines and are separate from measured router latency.


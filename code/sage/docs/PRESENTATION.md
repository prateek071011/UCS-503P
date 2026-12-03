# SAGE presentation summary

SAGE routed 213 grouped holdout coding problems at **46.95% verified pass@1**, within **1.41 percentage points** of always using Qwen2.5-Coder 14B. It used **62.85% less workload** by the parameter–token proxy, averaged **5.78% fewer recorded tokens**, and outscored 7B by **2.82 points**.

## How it works

- Join the three Qwen2.5-Coder models' archived test verdicts, tokens and generation times for all 1,500 problems. Group normalized duplicates and likely near-duplicates before splitting. The train, validation and test sets contain 1,073, 214 and 213 problems respectively.
- Compare TF-IDF, MiniLM and a hybrid of lexical, semantic and structural features. Each estimates per-model success with logistic regression and token usage with Ridge regression. Fit using training rows and select using validation outcomes only.
- Choose the policy with the lowest observed validation workload that comes within 3 points of validation 14B and beats validation 7B by at least one solved problem. TF-IDF, MiniLM and hybrid each had a qualifying policy at 40.65% validation pass@1. Their lowest workloads were 4,147, 4,685 and 4,287 respectively.
- The chosen policy maximizes predicted success minus 0.075 × predicted workload divided by mean training workload. It serves predictions in a local dashboard without generating solutions.

## Grouped holdout comparison

| Strategy | Verified pass@1 | Workload proxy | Mean tokens | Recorded generation |
|---|---:|---:|---:|---:|
| Qwen2.5-Coder 3B | 39.91% | 2,328 | 776 | 5.08 s |
| Qwen2.5-Coder 7B | 44.13% | 4,279 | 611 | 3.39 s |
| Qwen2.5-Coder 14B | 48.36% | 10,594 | 757 | 30.72 s |
| **SAGE** | **46.95%** | **3,936** | **713** | **7.10 s** |
| Compute-matched random, expected | 41.55% | 3,936 | 772 | 10.07 s |
| Observed oracle | 54.46% | 2,652 | 728 | 4.93 s |

SAGE picked 3B for 82 problems, 7B for 77 and 14B for 54. Warm router latency was **1.73 ms median** and **8.69 ms p95** on the experiment machine. The random comparator mixes 3B and 14B independently of the prompt. The oracle chooses using known checker outcomes.

On the original 225-problem split, the three fixed-model metrics and the saved semantic router's reported accuracy and workload were reproduced. The semantic router scored 46.22% at 6,114 workload and selected 14B 111 times. Those figures come from another split. The previously reported 45.78% TF-IDF result lacks a reproducible original artifact.

## What to show

1. Open Benchmark comparison and show the [accuracy–workload chart](../outputs/tradeoff.png).
2. Route a palindrome prompt in Live routing. Explain why each displayed probability and workload is a prediction.
3. Load the palindrome example in Paraphrase testing. Then compare the grouped results: only **1 of 5** tasks kept the same routing decision across all three phrasings.

## Limits

The benchmark had been inspected during earlier work, and duplicate grouping is heuristic. The grouped result estimates performance within this corpus. Live probabilities have no independent calibration guarantee. The paraphrase set is small and manually authored. Workload is billions of parameters × total tokens, a proxy without measured FLOPs or monetary units. Generation times were recorded on different machines, so the 7.10 s and 30.72 s figures do not establish a hardware-controlled speedup.


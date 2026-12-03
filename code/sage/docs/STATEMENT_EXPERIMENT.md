# SAGE statement-feature experiment

This experiment compares task-statement features with the deployed TF-IDF router. It reads the existing benchmark outcomes and grouped split, and writes a separate candidate, embedding cache, and report under `code/sage/experiments/statement/outputs`.

From `code/`, run `python -m sage.experiments.statement.statement_experiment` from `code/` with the cached MiniLM encoder and the dependencies described in [the SAGE README](../README.md).

## Protocol

- Normalize headings, sample blocks, Markdown, and pure I/O wrapper instructions. Keep explicit constraints, input semantics, operations, and algorithmic requirements. The normalizer uses heuristics and can retain dataset-specific wording or miss atypical section headings.
- Fit per-model logistic classifiers and Ridge token regressors on the original 1,073 training problems. Compare statement TF-IDF, statement MiniLM, their hybrid, and the hybrid with explicit bounds and operation features. Reuse the original MiniLM cache for matching statement text and locally cache the remaining embeddings.
- Search the original fixed policy grid on the 214-problem validation partition. Apply the original 40.46% accuracy floor and a workload cap of half the validation 14B workload. Within those limits, prefer higher validation accuracy, then greater stability across eight development tasks, then lower validation workload.
- Freeze the candidate before scoring it on the 213-problem benchmark holdout and the 24 final probe tasks. The probe set has eight tasks per difficulty level. Each task has two wordings crossed with function-based and stdin/stdout contracts, plus a cosmetic edit. The structured contracts carry the same JSON payload and expected result, and the cosmetic edit varies Markdown and inequality symbols. Probe difficulty is descriptive and supplies no correctness labels or expected model choices.
- Only enable an opt-in dashboard alternative if the frozen candidate passed the validation constraints, reached at least 44.5% holdout pass@1 and 50% workload savings versus 14B, and produced unanimous routes on at least four more final tasks than deployed TF-IDF.

The benchmark holdout was used in prior investigations. It estimates performance on the existing corpus and offers limited evidence about generalization. The workload proxy is billions of parameters × recorded total tokens. Live token use and success probabilities are estimates.


## Results

| Router | Validation pass@1 | Validation workload | Validation Brier, 3B / 7B / 14B | Final tasks unanimous | Final format / wording / cosmetic agreement |
|---|---:|---:|---|---:|---|
| Deployed TF-IDF | 40.65% | 4,147 | .140 / .138 / .116 | 18/24 | 97.9% / 81.3% / 87.5% |
| Statement TF-IDF | 42.52% | 4,981 | .145 / .138 / .116 | 16/24 | 100% / 66.7% / 100% |
| Statement MiniLM | 40.65% | 4,760 | .153 / .136 / .121 | 14/24 | 100% / 58.3% / 100% |
| Statement hybrid | 40.65% | 4,998 | .146 / .132 / .111 | 13/24 | 100% / 54.2% / 100% |
| Statement hybrid + complexity | 41.12% | 5,164 | .142 / .130 / .109 | 13/24 | 100% / 54.2% / 100% |

All four statement candidates had zero probability drift on the controlled I/O and cosmetic edits. The deployed probabilities moved by a mean absolute 8.79 percentage points across matched I/O forms and 1.04 points across cosmetic edits. The controlled edits canonicalize to identical text under the statement normalizer. The result establishes invariance for those edits and leaves other formatting families untested. Changes in wording still changed the selected models. Only 2/8 hard probe tasks were unanimous for the plain hybrid, versus 8/8 for the deployed router. Unanimity is a stability measure without correctness labels.

The accuracy-first validation rule selected **statement TF-IDF with penalty .05**. On the grouped holdout it achieved **45.07% verified pass@1** and **53.21% mean workload savings versus 14B**. Deployed SAGE achieved **46.95% and 62.85%** respectively. The candidate used 4,956 workload units per task against 3,936 for deployed SAGE. Its holdout Brier scores (.1583/.1214/.1217) were close to the deployed scores (.1580/.1212/.1217). Only this frozen experimental candidate received benchmark holdout scoring.

The cue-rich hybrid improved validation Brier for 7B and 14B relative to the plain statement hybrid but required more validation workload and did not improve final paraphrase agreement. The original six-probe separation did not generalize as greater routing stability on this larger probe set.

**Dashboard decision.** The selected candidate met the benchmark targets but missed the stability gate, so the dashboard remains on the deployed TF-IDF router. The experimental model and [per-task results](../experiments/statement/outputs/results.json) are saved separately. The original router and benchmark report had matching file hashes before and after the experiment.

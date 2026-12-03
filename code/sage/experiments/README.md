# Experiment registry

This registry links existing runs to their shared implementations. Run file-based commands from the repository root. Run `python -m sage.experiments...` commands from `code/`. See [reproduction modes](../docs/REPRODUCIBILITY.md) before rerunning anything that writes an artifact.

## Grouped architecture and policy comparison

| Candidate | Success model | Resource model | Lowest-workload qualifying validation result |
|---|---|---|---|
| TF-IDF | Logistic regression | Ridge on raw total tokens | 40.65% pass@1, 4,147 workload |
| MiniLM | Logistic regression on normalized sentence embeddings | Ridge on raw total tokens | 40.65%, 4,685 |
| Hybrid | Logistic regression on TF-IDF, MiniLM and scaled prompt structure | Ridge on raw total tokens | 40.65%, 4,287 |

- **Implementation and run configuration.** [train.py](../train.py), [router.py](../router.py), [all validation trials](../outputs/validation.json), [split](../outputs/split.json). TF-IDF uses word 1–2-grams, min_df 2, up to 24,000 features and sublinear term frequency. The encoder is all-MiniLM-L6-v2. Structural features include lengths, newlines, assertions, digits, code punctuation and format keywords, standardized and weighted by .25. Logistic regression uses C=2 and max_iter=500. Ridge uses alpha=12 and LSQR. The grouped partition seed is 2026.
- **Policy trials.** Penalty, tolerance and confidence policies were compared using the recorded validation outcomes. The selected TF-IDF penalty is λ=.075. The frozen router was evaluated on the 213-problem grouped holdout against the three fixed models, compute-matched random and observed oracle. [Holdout results](../outputs/results.json) and [CSV](../outputs/comparison.csv) include workload, tokens, allocations, warm latency and original paraphrase results. [Replay JSON](../outputs/research.json) supports per-source performance and predicted-versus-recorded token plots.
- **Reproduction status.** The saved router, cached embeddings, complete validation table, split, and test report are present. Run `python code/sage/train.py` in a disposable checkout with the original MiniLM encoder cached to rerun model fitting. `python code/sage/research_export.py` rebuilds the per-task replay from the frozen router and archived outcomes without fitting.

## Original semantic experiment

- **Objective.** Compare MiniLM logistic scoring and cosine-weighted KNN under a workload penalty. Source-stratified original split of 1,050/225/225 with normalized exact duplicate groups, seed 42. Logistic C=2 and max_iter=1000. Ridge alpha=10 on log1p(workload). KNN uses 15 neighbors and positive cosine weights plus .001. The validation penalty grid has 41 points from 0 to 1, with a 14B-minus-2pp accuracy floor.
- **Artifacts.** [Original experiment](semantic/sage_semantic_experiment.py), [saved results](semantic/sage_semantic_results.json), [router](semantic/sage_semantic_router.joblib), and [local demo](semantic/sage_semantic_demo.py). Logistic scoring with λ=.025 won. Original test pass@1 was 46.22% with workload 6,114. The saved [historical replay](../outputs/results.json) matched the semantic router and all three fixed models on that split.
- **Reproduction status.** The legacy script accepts the byte-identical extracted dataset by default or explicit `--zip`. Run it from a scratch working directory with the same MiniLM cache. It writes run results into its working directory. The historical 45.78% TF-IDF result has no verified saved artifact or original complete run record. The legacy script's semantic flag defaults true and does not expose a working lexical switch. A complete persisted KNN sweep is also unavailable.

## Grouped format, complexity and calibration audit

- **Objective.** Inspect training imbalance, easy/hard and function/stdin slices, probability calibration, vocabulary, numeric constraint sensitivity and 14B escalation. Reuse the frozen split and router. Reconstruct the existing semantic and hybrid candidates on training rows, then compare statement TF-IDF, semantic + explicit cues, and statement hybrid with and without cues on validation.
- **Artifacts and command.** [Audit code](audit/audit.py), [results](audit/audit_results.json), [interpretation](../docs/AUDIT.md). From `code/`, run `python -m sage.experiments.audit.audit` with the original MiniLM cache. It writes only the audit output. Calibration includes Brier, five-bin ECE and AUC. The saved penalty sensitivity uses validation and descriptive grouped-holdout scoring only.
- **Finding.** On controlled probes, formatting moved predictions more than numeric-bound changes. Cue-rich semantic alternatives sometimes assigned very low success across all models. Hard-label slices were small. The deployed policy stayed in place.

## Statement normalization and explicit complexity

- **Objective.** Evaluate statement TF-IDF, statement MiniLM, statement hybrid, and statement hybrid + bounds and operation cues, keeping the original grouped split. Shared per-model logistic C=2/max_iter=500 and Ridge alpha=12/LSQR. Fit text vocabulary and cue standardization on training. Use the original policy grid, a validation workload cap of half of 14B, and eight separate development tasks for stability tie-breaking.
- **Artifacts and command.** [Experiment](statement/statement_experiment.py), [normalizer](statement/statement_router.py), [32 probes](statement/statement_tasks.tsv), [complete report](statement/outputs/results.json), [candidate](statement/outputs/candidate.joblib), [analysis](../docs/STATEMENT_EXPERIMENT.md). From `code/`, run `python -m sage.experiments.statement.statement_experiment` with the local encoder and caches. It writes only the statement output directory. The 24 final tasks contain eight easy, eight medium and eight hard cases.
- **Finding.** Statement-only TF-IDF won validation, then recorded 45.07% holdout pass@1 and 53.21% workload savings. The statement hybrid achieved 13/24 unanimous probes compared with 18/24 for deployed TF-IDF. The candidate missed the stability gate and was kept separate.

Historical mentions of 1.5B refer to evaluator setup or examples. No completed Qwen 1.5B fine-tuning run with training and evaluation artifacts was located.


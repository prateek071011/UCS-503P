# Architecture and methodology

```mermaid
flowchart LR
  A[Prompt] --> B[TF-IDF]
  B --> C[Logistic success estimators]
  B --> D[Ridge token estimators]
  C --> E[Workload-adjusted scoring]
  D --> E
  E --> F[Select 3B, 7B or 14B]
```

## Offline fitting

The benchmark contains one archived checker verdict and resource record per task/model combination. Normalized exact duplicates and near-duplicates are grouped before splitting so linked tasks stay in one partition. The source-stratified grouped split used seed 2026 and contains 1,073 training, 214 validation, and 213 holdout problems.

The deployed TF-IDF vectorizer uses unigrams and bigrams, smoothed inverse document frequency, sublinear term frequency, and L₂ normalization. For each model, a logistic regressor predicts pass probability and Ridge predicts total tokens. Candidate policies were chosen on validation. SAGE used the lowest observed validation workload among policies within three percentage points of 14B and at least one solved task above 7B.

## Online routing

For model m and prompt vector x, compute `p = sigmoid(w·x + b)` and `tokens = max(1, β·x + a)`. Select the model maximizing:

```text
p − 0.075 × (parameter count in billions × predicted tokens) / mean training workload
```

Live probabilities and costs are predictions. Verified pass@1 comes from replaying archived checker outcomes. The local site runs neither the coding models nor their generated solutions.


# Methodology

SAGE selects among three fixed Qwen2.5-Coder sizes before generation. A live prediction uses the user prompt alone.

## Benchmark and split

The dataset contains 1,500 coding problems and the outcomes contain a checker verdict, total tokens and recorded generation time per problem/model pair. See the [dataset manifest](../../coding-benchmark/dataset/dataset_manifest.json) and [source notices](DATA_ATTRIBUTION.md). The archive includes 550 function tasks and 950 stdin/stdout tasks.

Group normalized prompt duplicates and likely near-duplicates. Character 3–5-gram similarity ≥ .83 forms an edge, as does lexical similarity ≥ .30 combined with MiniLM cosine ≥ .90 when the local encoder is available. Connected components stay in one partition. Source-stratified grouped splitting used seed 2026 and produced 1,073/214/213 tasks for train/validation/holdout. The older semantic split used exact-normalized groups and seed 42.

## Features, predictions and routing

For term frequency $f>0$, training document count $N$ and document frequency $d$, the TF-IDF component before L₂ normalization is $(1+\ln f)(1+\ln((1+N)/(1+d)))$. Absent terms have zero weight. Features come from word unigrams and bigrams.

For model $m$, compute $p_m=\sigma(w_m^\top x+b_m)$ and $\hat{T}_m=\max(1,a_m+\beta_m^\top x)$. Logistic regression fits the binary pass labels and Ridge minimizes squared token error with L₂ coefficient regularization. Mean training workload across all model/task pairs defines $\bar C$. Select $\operatorname{argmax}_m[p_m-0.075(B_m\hat{T}_m/\bar C)]$ for deployed routing.

## Selection and interpretation

Among validation policies within three points of 14B and at least one solved task above 7B, choose the lowest observed workload. Evaluate the selected policy using the frozen archive. Random routing is prompt-independent with matched expected workload. The oracle sees saved outcomes and uses the cheapest passing model when there is one.

Verified pass@1 comes from checker outcomes. Predicted probabilities and token estimates come from the models. Workload is billions of parameters multiplied by total tokens. Archived generation time and warm router overhead are measured at different stages and must be reported separately. The internal holdout was previously inspected.


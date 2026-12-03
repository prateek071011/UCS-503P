# SAGE — Smart Adaptive Gating Engine

**Smarter Routing. Smaller Computational Footprint.**

**UCS503P · Software Engineering · Thapar Institute of Engineering and Technology, Patiala**  
**Faculty:** Ms. Paramveer Sidhu  
**Team:** Krishna Gautam (1024030733), Prateek Yadav (1024031149), Harshvardhan (1024030744)

[Project proposal](project-proposal/main.pdf) · [Prototype report](project-report-prototype-stage/SE_MidSem_Report.pdf) · [Final EST report](project-report-final/SAGE_EST_Report.pdf) · [Journals](docs/academic.md) · [MkDocs source](docs/index.md)

SAGE uses a lightweight TF-IDF router to choose among Qwen2.5-Coder 3B, 7B and 14B. It estimates the chance of a verified pass and the total tokens for each model, then selects the best predicted trade-off. The live playground runs model selection only. Benchmark replay uses archived checker outcomes.

| Verified pass@1 | Workload proxy reduction vs 14B | Relative accuracy retained | Median warm router latency |
|---:|---:|---:|---:|
| **46.95%** | **62.85%** | **97.09%**¹ | **1.73 ms** |

[Methodology](code/sage/docs/METHODOLOGY.md) · [Experiment registry](code/sage/experiments/README.md) · [Reproducibility](code/sage/docs/REPRODUCIBILITY.md) · [Benchmark results](code/sage/outputs/results.json)

![SAGE research site on desktop](assets/screenshots/sage-desktop.png)

## Run locally

From the repository root with Python 3.12 on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r code/sage/requirements.txt
.\code\start_sage.bat
```

Open [the research site](http://127.0.0.1:8765/) or [the playground](http://127.0.0.1:8765/playground). The equivalent manual command in the virtual environment is `.\.venv\Scripts\python.exe code/sage/server.py --port 8765`. If the port is occupied, run `.\code\start_sage.bat --port 8766` and open [port 8766](http://127.0.0.1:8766/).

Runtime stack includes Python, NumPy, SciPy, scikit-learn, Joblib, a local HTTP server, and a buildless JavaScript/SVG frontend. MiniLM and Matplotlib support offline experiments and exports.

## How SAGE works

```mermaid
flowchart LR
    P[Task prompt] --> X[TF-IDF]
    X --> L[Logistic success models]
    X --> R[Ridge token models]
    L --> S[Resource-aware score]
    R --> S
    S --> M[Select 3B, 7B or 14B]
```

For each model $m$, SAGE estimates success as $p_m=\sigma(w_m^\top x+b_m)$ and tokens as $\hat{T}_m=\max(1,\beta_m^\top x+a_m)$. It chooses the model with the highest score $p_m-0.075\,B_m\hat{T}_m/\bar C$, where $B_m$ is the parameter count in billions and $\bar C$ is the training workload scale.

The 1,500-task dataset combines **APPS (600), MBPP (387), CodeContests (350), and HumanEval+ (163)**. Normalized duplicates and likely near-duplicates share a group. The source-stratified split has 1,073 training, 214 validation, and 213 grouped holdout problems. Each selected model is evaluated against its original checker verdict.

## Grouped holdout results

| Method | Verified pass@1 | Solved | Mean workload proxy |
|---|---:|---:|---:|
| Qwen2.5-Coder 3B | 39.91% | 85 | 2,328 |
| Qwen2.5-Coder 7B | 44.13% | 94 | 4,279 |
| Qwen2.5-Coder 14B | 48.36% | 103 | 10,594 |
| **SAGE** | **46.95%** | **100** | **3,936** |
| Compute-matched random | 41.55% expected | — | 3,936 expected |
| Observed oracle | 54.46% | 116 | 2,652 |

SAGE used **5.78% fewer tokens** than 14B, finished **1.41 percentage points** behind it, and led the compute-matched random baseline by **5.40 points**. Warm router latency was **1.73 ms median** and **8.69 ms p95**. The workload proxy is billions of parameters × total tokens. The oracle uses known outcomes to select the cheapest passing model whenever one exists. It is an observed upper bound on pass@1.

¹ Relative retention is 100 ÷ 103 = 97.0874%, rounded to 97.09%. The existing dashboard displays 97.08% using the rounded pass rates 46.95 ÷ 48.36.

![Verified accuracy versus mean workload on the grouped holdout](code/sage/outputs/tradeoff.png)

## What the experiments showed

- **Original architecture comparison.** Qualifying TF-IDF, MiniLM and hybrid policies each reached 40.65% validation pass@1. Their lowest mean workloads were 4,147, 4,685 and 4,287 respectively. TF-IDF was selected using validation only.
- **Statement and complexity features.** The selected statement-only TF-IDF candidate achieved 45.07% holdout pass@1 and 53.21% workload savings versus 14B. Normalization removed drift on tested formatting edits, while paraphrase agreement fell. The candidate stayed experimental.
- **Limitations.** Predicted pass probabilities are estimates. Format and benchmark source are confounded, and the grouped holdout was previously inspected. Fresh tasks and stronger calibration tests would improve the evidence. Workload does not measure FLOPs, energy or cost. Archived generation times came from different machines and are separate from router latency.

## Repository layout

```text
.github/workflows/               MkDocs build and opt-in Pages publication
assets/                           Dashboard screenshots and TIET template assets
code/coding-benchmark/             Benchmark, evaluator and archived outcomes
code/sage/                        Router, backend, frontend, experiments and tests
code/start_sage.bat                Windows launcher
docs/                             MkDocs project documentation
journals/                         Individual student journals
project-proposal/                 Proposal source and PDF
project-report-prototype-stage/    Mid-semester source and PDF
project-report-final/              EST source, PDF and earlier source revision
```

See the [artifact and redistribution notes](code/sage/docs/DATA_ATTRIBUTION.md) before publishing a copy of the benchmark. Original project materials remain in the academic folders.


The course layout follows the [TIET UCS503P template](https://github.com/tiet-ucs503/ucs503p-202627odd-template). Start MkDocs separately with `python -m pip install ".[docs]"` and `python -m mkdocs serve`. The interactive dashboard runs on the SAGE HTTP backend. Academic references remain in the [final report](project-report-final/SAGE_EST_Report.tex) and [dataset attribution](code/sage/docs/DATA_ATTRIBUTION.md).

## Third-party datasets

See [Third-party dataset notices](THIRD_PARTY_NOTICES.md) for the benchmark sources, their publisher-stated terms, and open redistribution checks.

# SAGE — Smart Adaptive Gating Engine

![TIET logo](assets/tiet-logo.svg){ width="76" }

**UCS503P · Software Engineering · TIET Patiala**

SAGE selects a Qwen2.5-Coder model for each coding prompt by balancing estimated success and parameter–token workload. The project tests whether resource-aware routing can preserve most of the largest model's accuracy at lower workload.

On 213 grouped holdout tasks, SAGE solved **100** problems (**46.95% pass@1**) and cut the workload proxy by **62.85%** relative to 14B. The exact solved-count retention was **97.09%**. Median warm routing overhead was **1.73 ms**.

![SAGE interactive research dashboard](assets/screenshots/sage-desktop.png)

This MkDocs site describes the academic project. The separate local research dashboard supports live routing, interactive plots, paraphrase testing, and archived benchmark replay. [Run the dashboard](usage.md).


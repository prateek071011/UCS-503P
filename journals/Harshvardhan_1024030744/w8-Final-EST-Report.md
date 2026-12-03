# Week 8: Preparing the Final EST Report

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Objectives

- Bring the SAGE router architecture, evaluation setup, benchmark results, and working dashboard into one final report.
- Explain the benchmark comparison using verified pass counts, absolute pass rates, relative retention, and the parameter–token workload proxy.
- Keep the final LaTeX source, compiled PDF, earlier source revision, and dashboard screenshots available for review.

## Methodology and Work Completed

1. **Document the system and evaluation setup.** The final EST report brings together the router architecture, data split, and scoring rule. These details provide the context for interpreting how routing decisions were made and how solutions were evaluated.
2. **Present the benchmark evidence.** The report includes the benchmark tables and an Oracle discussion. The results section anchors the main claim to 100 verified passes out of 213 tasks for SAGE and 103 passes for the 14B comparison. It reports solved-count retention and workload savings alongside the absolute pass rate.
3. **Include evidence of the working dashboard.** The report includes screenshots of the dashboard, and the images used in the report are kept with the shared project assets.
4. **File the report artifacts.** The final LaTeX source and compiled PDF are filed together, and the earlier source revision is retained. These files let reviewers read the submitted report, inspect its source, and compare it with the earlier revision.

## Results

| Metric | Value | Interpretation |
| --- | ---: | --- |
| SAGE verified passes | 100 of 213 | Number of benchmark tasks that passed for SAGE. |
| SAGE absolute pass rate | 46.95% | 100 divided by 213. |
| 14B verified passes | 103 of 213 | Number of benchmark tasks that passed for the 14B comparison. |
| 14B absolute pass rate | 48.36% | 103 divided by the shared benchmark total of 213. |
| SAGE relative solved-count retention | 97.09% | 100 SAGE passes divided by 103 passes for 14B. |
| Reported parameter–token workload saving | 62.85% | Reduction in the reported workload proxy. |

The 14B pass rate is calculated from the reported counts. Percentages are shown to two decimal places.

## Analysis

On the 213-task benchmark, SAGE recorded three fewer verified passes than 14B, a gap of 1.41 percentage points in absolute pass rate. The two pass-rate figures describe how much of the benchmark each approach solved. The 97.09% retention figure answers a different question by comparing the number of tasks solved by SAGE with the number solved by 14B.

The 62.85% figure measures savings in the parameter–token workload proxy. Paired with the verified pass counts, it describes the report's central trade-off on this benchmark. The Oracle discussion supplies a hindsight comparison for interpreting the benchmark tables, while the dashboard screenshots document the working interface.

## Limitations

- The pass counts and percentages describe the evaluated benchmark and its scoring rule. Performance on new tasks or under a different scoring rule requires further evaluation.
- Solved-count retention compares totals. Determining how many tasks both approaches passed requires a task-by-task comparison.
- The parameter–token figure is a workload proxy. Claims about elapsed time, hardware cost, or energy use require measurements of those outcomes.
- The week entry records the reported 62.85% saving. Reproducing it requires the underlying workload values and the reference used in the report.

## Learning Outcomes

- A results section is easier to review when each percentage has a clear denominator and each workload claim names the quantity it measures.
- Connecting architecture diagrams, figures, and benchmark results to the same saved implementation makes the report traceable.
- Keeping the LaTeX source, compiled PDF, and shared figures accessible helps reviewers inspect the report and reproduce its layout.

## Proposed Next Steps

1. Cross-check the final benchmark table against the saved results and document the reference workload and calculation used for the 62.85% saving.
2. Compare the task-level SAGE and 14B verdicts to separate shared passes from tasks solved by only one approach.
3. Rebuild the PDF from the final LaTeX source and shared assets, then check that figures, captions, and table references render as intended.
4. Record the implementation revision and benchmark output used for the final report so readers can trace the figures and results to the same version.

**Project evidence** · [SAGE_EST_Report.tex](https://github.com/prateek071011/UCS-503P/blob/main/project-report-final/SAGE_EST_Report.tex) · [SAGE_EST_Report.pdf](https://github.com/prateek071011/UCS-503P/blob/main/project-report-final/SAGE_EST_Report.pdf) · [results.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/results.json)

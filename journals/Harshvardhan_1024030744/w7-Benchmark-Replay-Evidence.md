# Week 7: Preparing Benchmark Replay Evidence

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The replay export ties a holdout prompt to the frozen routing decision and the archived outcomes for all three Qwen sizes. For each selected problem, the replay view can show predicted success and estimated tokens beside the recorded checker verdict, tokens, and workload. The export checks that the individual records reproduce the saved SAGE pass rate, workload, and allocation totals.

The comparison evidence also distinguishes three evaluation questions. The fixed-model rows show what happens if every task goes to one size. The compute-matched random row tests selection without prompt information at the same expected workload. The Oracle row shows what hindsight can achieve by choosing the cheapest observed passing model when one exists.

## Learning Outcomes

A per-task replay makes aggregate numbers traceable. A live route, a recorded outcome, and a hindsight choice need separate labels even when they appear on the same page.

**Project evidence** · [research_export.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/research_export.py) · [research.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/research.json) · [comparison.csv](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/comparison.csv)


# Week 7: Preparing Benchmark Replay Evidence

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Objectives

- Make the saved SAGE benchmark results traceable from aggregate metrics to individual holdout problems.
- Show the frozen router's selection and predictions alongside the archived outcomes for all three Qwen sizes.
- Explain what the fixed-model, compute-matched random, and Oracle comparisons measure.

## Methodology and Work Completed

1. **Link the prompt, route, and outcomes.** For each selected holdout problem, the replay export ties the prompt to the frozen routing decision and the archived outcomes for all three Qwen sizes. This lets a reviewer see what SAGE chose and inspect the recorded results for the other sizes on the same problem.
2. **Show predictions and measurements side by side.** The replay view can display predicted success and estimated tokens alongside the recorded checker verdict, tokens, and workload. The route identifies the selected size, the predictions describe what SAGE expected, and the recorded fields show how the benchmark run turned out.
3. **Check the aggregate totals.** The export checks that recomputing from the individual records reproduces the saved SAGE pass rate, workload, and allocation totals. The pass rate summarizes checker passes, and the allocation totals summarize how often SAGE chose each size.
4. **Document the comparison policies.** The fixed-model rows send every task to one Qwen size. The compute-matched random row selects without using prompt information at the same expected workload as SAGE. The Oracle uses archived outcomes to select the cheapest observed passing model for a task when one exists.

## Results and Comparison Evidence

| Evaluation row | How the model size is selected | What the row shows |
| --- | --- | --- |
| SAGE replay | Use the frozen routing decision for each holdout prompt. | The export checks the saved pass rate, workload, and allocation totals against the task records. |
| Fixed Qwen size, one row per size | Send every task to the same size. | The benchmark outcome for using that size across the holdout set. |
| Compute-matched random | Select without prompt information at the same expected workload as SAGE. | A baseline for assessing whether prompt-aware selection adds value at a comparable compute budget. |
| Oracle | Choose the cheapest observed passing model for each task with an archived pass. | The outcome achievable with hindsight among the three archived Qwen outcomes. |

The source journal describes the replay checks and comparison rows. It does not state the numerical pass rates, workload totals, or allocations. A numerical comparison requires the saved benchmark outputs. The pass rate percentage uses the number of tasks with a passing checker verdict divided by the number of evaluated tasks, multiplied by 100.

## Analysis

The replay supports two levels of review. At the task level, a reviewer can compare the selected size and its predicted success with the recorded verdict, then inspect the recorded outcomes for the other sizes. At the benchmark level, the checks tie the reported SAGE totals back to the individual records. A task where SAGE selected a failing size and another size passed would be a useful case to investigate.

Each comparison answers a different question. The fixed-size rows show the trade-off of using a single size throughout. The compute-matched random row helps assess the value of using prompt information under the same expected workload. The Oracle shows how much improvement might be available within the archived outcomes if the passing sizes and their costs were known in advance.

## Limitations

- The replay reflects the archived holdout prompts, model outcomes, and checker verdicts. Claims about fresh runs or new prompts require additional evaluation.
- The random comparison matches expected workload. The realized workload of an individual random run can vary.
- The Oracle depends on observed passes among the three archived sizes. A task with no archived pass offers it no passing choice.
- The aggregate checks establish agreement between the export records and the saved SAGE summary. Evaluating the accuracy of predicted success or estimated tokens would require a separate comparison with the recorded outcomes.

## Learning Outcomes

- A per-task replay makes aggregate metrics traceable when each prompt, decision, and result can be read together.
- A live routing choice, a recorded benchmark outcome, and a hindsight choice need distinct labels in the replay view. Each uses information available at a different point in the evaluation.
- Expected workload, recorded workload, and checker pass rate answer different questions. Reading them together makes the benchmark comparisons easier to interpret.

## Proposed Next Steps

1. Add the pass-rate percentages, workload values, and model allocation counts from the saved outputs. Check the figures against the replay records and report the denominator and workload unit with the table.
2. Select a few illustrative holdout problems, if present in the archive, where SAGE chose the cheapest passing size, chose a more expensive passing size, or chose a failing size when another size passed.
3. Compare predicted success with checker verdicts and estimated tokens with recorded tokens by model size to identify recurring discrepancies.
4. Quantify variation in pass rate and realized workload across repeated random selections, then test whether the comparison holds on a fresh holdout set.

**Project evidence** · [research_export.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/research_export.py) · [research.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/research.json) · [comparison.csv](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/comparison.csv)

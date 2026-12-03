# Week 6: Preparing and Evaluating Prompt Robustness Probes

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Objectives

- Measure how consistently the router selects the same option when the same coding task is presented with different wording or formatting.
- Examine whether statement normalization reduces sensitivity to controlled format edits while preserving task constraints.
- Compare the statement-only TF-IDF candidate with the deployed router on the final task set and assess the candidate against the overall stability requirement.

## Methodology and Work Completed

1. **Prepare paired prompt variants.** The saved probe set includes alternate wordings, function and stdin/stdout wrappers, and cosmetic edits. These variants represent different presentations of the same underlying task. The coding requirements are intended to stay equivalent across variants so the comparison isolates changes in presentation.
2. **Keep development and final tasks separate.** Eight development tasks were kept separate from the 24 final tasks. The reported results use the 24 final tasks as the denominator for both routers.
3. **Normalize task statements.** Statement normalization removed selected wrappers while retaining task constraints. This allowed the experiment to examine how much routing changed when those format cues were removed.
4. **Measure agreement at the task level.** A task counted as stable for a router when that router selected the same option across every saved variant of the task. Agreement was measured independently for each router. The stability rate is the number of stable final tasks divided by 24.

## Results

| Router | Final tasks with full agreement | Final tasks with a route change | Full agreement rate |
| --- | ---: | ---: | ---: |
| Statement-only TF-IDF candidate | 16 of 24 | 8 of 24 | 66.7% |
| Deployed router | 18 of 24 | 6 of 24 | 75.0% |

Percentages are rounded to one decimal place. A route change means at least one variant produced a different selection within that task.

## Analysis

The deployed router recorded full agreement on two more final tasks than the statement-only candidate, a gap of 8.3 percentage points. These totals describe the two routers' overall stability. Identifying which tasks favored each router would require comparing the results task by task.

Normalization helped on the controlled format edits. That observation and the aggregate comparison address different questions. The format probes examine what happens when selected presentation cues change, while the aggregate measure requires consistent routing across every tested variant of a task. The candidate missed the overall stability requirement and remained experimental.

## Limitations

- The final results summarize 24 tasks and the variants saved for them. Each task accounts for about 4.2 percentage points, so a small number of tasks can noticeably move the reported rate.
- Full agreement gives each task a single outcome. One changed selection and several changed selections both count as a task with a route change. The aggregate counts also leave open which edit types contributed most and how much normalization helped within each type.
- The journal records the outcome against the stability requirement. The numeric cutoff is unspecified in this entry.
- The probes measure routing consistency. Correctness would require running the selected options against the coding tasks' tests and recording whether they pass.

## Learning Outcomes

- Paired prompts make it possible to study sensitivity to wording and format while holding the task requirements fixed.
- Repeatable routing establishes consistency of selection. The selected option's ability to solve the task is a separate question.
- A gain on controlled format edits can coexist with an unmet overall stability requirement. Reporting both findings shows where normalization helped and how the candidate performed across the full probe set.

## Proposed Next Steps

1. Compare per-task selections from both routers and group route changes by edit type, including wording, wrapper format, and cosmetic edits. Record which variant triggered each change.
2. Evaluate the statement-only candidate with and without normalization on the same probes. Report the agreement counts for each edit type alongside the overall counts.
3. Run the selected options against the task tests and report pass rates separately from routing stability. Review cases where a route change coincides with a change in test outcome.
4. Confirm and record the numeric stability requirement before evaluating a revised candidate on a fresh holdout set. Keep that set separate from development and retain the per-task results for review.

**Project evidence** · [statement_tasks.tsv](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/experiments/statement/statement_tasks.tsv) · [STATEMENT_EXPERIMENT.md](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/STATEMENT_EXPERIMENT.md)

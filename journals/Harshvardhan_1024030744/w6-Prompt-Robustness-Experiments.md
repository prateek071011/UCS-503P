# Week 6: Preparing and Evaluating Prompt Robustness Probes

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The follow-up experiment used paired prompt variants to examine how much a route changes with wording or format. The saved probe set includes alternate wordings, function and stdin/stdout wrappers, and cosmetic edits. Eight development tasks were kept separate from the 24 final tasks. Statement normalization removed selected wrappers while retaining task constraints.

The statement-only TF-IDF candidate agreed across all variants for 16 of 24 final tasks, while the deployed router agreed for 18 of 24. Normalization helped on the controlled format edits, but the candidate missed the overall stability requirement and remained experimental.

## Learning Outcomes

Stable routing does not establish correctness. These probes record which option the router selects under equivalent wording, not which option would pass the coding task.

**Project evidence** · [statement_tasks.tsv](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/experiments/statement/statement_tasks.tsv) · [STATEMENT_EXPERIMENT.md](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/STATEMENT_EXPERIMENT.md)


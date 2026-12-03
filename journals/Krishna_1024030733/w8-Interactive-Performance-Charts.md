# Week 8: Connecting the Performance Lab to Saved Results

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The performance page connects its charts to the saved benchmark and validation records. The lambda control steps through the existing TF-IDF penalty trials and updates the accuracy, workload, and allocation display. Moving it reads a saved trial. It does not rerun a model or change the deployed penalty.

The charts distinguish verified holdout pass@1 from validation results. The accuracy–workload plot includes fixed models, SAGE, the compute-matched random mixture, and the observed Oracle. The allocation view shows where the 213 tasks went, while the predicted-versus-recorded token plot lets visitors inspect estimator error by model.

## Learning Outcomes

Charts can make a comparison easier to audit when they use saved values and label the population and units. The holdout Pareto view and the validation slider answer different questions.

**Project evidence** · [dashboard.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/dashboard.js) · [charts-ui.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/charts-ui.js) · [validation.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/validation.json)


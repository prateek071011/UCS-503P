# Week 8: Connecting the Performance Lab to Saved Results

## Work Completed

During Week 8, the focus was on integrating the performance lab with previously saved benchmark and validation results. The performance page was connected to the existing records to provide interactive visualizations of model accuracy, computational workload, and routing behaviour.

A lambda control was implemented to navigate through the existing TF-IDF penalty trials. Changing its value updates the displayed accuracy, workload, and model allocation using saved trial results. This allows users to compare different configurations without retraining models or modifying the deployed penalty.

The dashboard includes several visualizations to evaluate the routing system. These distinguish verified holdout pass@1 results from validation results. The accuracy-workload chart compares fixed models, SAGE, a compute-matched random mixture, and the observed Oracle. An allocation chart illustrates how the 213 benchmark tasks were distributed across models, while a predicted-versus-recorded token chart helps identify estimation errors for individual models.

## Learning Outcomes

This week provided practical experience in integrating saved experimental results with interactive dashboards and data visualizations. It demonstrated how interactive controls can help users explore different configurations without repeatedly executing expensive model evaluations.

It also highlighted the importance of distinguishing validation and holdout results to avoid misleading comparisons. Additionally, I learned that effective visualizations should clearly communicate measurement units, evaluation populations, and the source of recorded values.

**Project Evidence**

- [dashboard.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/dashboard.js)
- [charts-ui.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/charts-ui.js)
- [validation.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/validation.json)

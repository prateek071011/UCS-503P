# Week 7: Building the Research Dashboard Frontend

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The frontend work turned the SAGE workflows into two pages. The research page shows how a prompt flows through feature extraction, prediction, and scoring. The playground gives visitors a place to route one prompt, try equivalent phrasings, or inspect a benchmark task.

The playground sends requests to the existing backend and renders the selected model, estimated pass probabilities, token estimates, and measured routing time. It presents low estimated success separately from a close policy decision. The interface also separates live predictions from archived verdicts, so the user can tell which fields come from actual benchmark checks.

## Learning Outcomes

A frontend for an experiment needs to explain where each number comes from. Designing for narrow screens also means checking long labels, tables, and task controls after real data loads.

**Project evidence** · [index.html](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/index.html) · [playground.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/playground.js) · [dashboard.css](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/dashboard.css)


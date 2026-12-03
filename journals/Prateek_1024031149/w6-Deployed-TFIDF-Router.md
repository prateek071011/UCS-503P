# Week 6: Building the Deployed TF-IDF Router

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The router builds on the evaluator work from the earlier weeks. Training joins each problem and model tag to its archived checker verdict and total tokens. A training-only TF-IDF vocabulary represents the prompt. Three logistic regressions estimate each Qwen model's chance of passing, and three Ridge regressions estimate total tokens.

The selector subtracts a normalized workload penalty from each predicted success probability and chooses the highest-scoring model. Validation selected the deployed coefficient of 0.075. The fitted components and policy are saved together in the Joblib artifact. The runtime only needs the prompt and the saved router to return a decision.

## Learning Outcomes

The archive makes it possible to learn both success and token use from completed runs. A predicted probability remains separate from an archived pass verdict.

**Project evidence** · [train.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/train.py) · [router.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/router.py) · [router.joblib](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/router.joblib)


# Week 6: Building the MiniLM and Hybrid Router Candidates

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The work moved from researching MiniLM to fitting semantic and hybrid router candidates. The semantic candidate used normalized MiniLM embeddings. The hybrid added TF-IDF and standardized prompt-structure features. Each candidate fitted a separate logistic model for each Qwen size's pass probability and a Ridge model for its total tokens.

The candidates reused the same grouped split and archived checker outcomes as TF-IDF. This let us compare the feature choices under the same conditions. MiniLM and hybrid both reached 40.65% at their qualifying validation policies, with mean workloads of about 4,685 and 4,287 respectively. The TF-IDF policy had lower workload at that pass rate, so the two alternatives stayed experimental.

## Learning Outcomes

Combining feature types can help a model represent more of the prompt, but the routing decision still has to justify its workload on validation.

**Project evidence** · [train.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/train.py) · [validation.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/validation.json)


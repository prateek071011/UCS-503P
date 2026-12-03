# Week 6: Building the MiniLM and Hybrid Router Candidates

## Work Completed

During Week 6, the focus shifted from researching MiniLM to implementing and evaluating semantic and hybrid routing candidates. Building on the TF-IDF baseline, the work explored whether semantic information and additional prompt characteristics could improve the router's predictions of model performance and computational cost.

The semantic candidate used normalized MiniLM embeddings to capture the contextual meaning of prompts, while the hybrid candidate combined MiniLM embeddings with TF-IDF and standardized prompt-structure features. This allowed the models to consider semantic meaning, word frequencies, and structural characteristics together.

For each Qwen model size, separate Logistic Regression models estimated the probability of passing the checker, while Ridge Regression models predicted total token consumption. Both candidates reused the same grouped train-validation split and archived checker outcomes as the TF-IDF baseline to ensure a fair comparison.

During validation, both candidates achieved a qualifying pass rate of **40.65%**. MiniLM recorded a mean workload of approximately **4,685 tokens**, while the hybrid candidate recorded approximately **4,287 tokens**. However, TF-IDF achieved the same pass rate with a lower workload, so both alternatives remained experimental rather than replacing the baseline.

## Learning Outcomes

This week provided practical experience in semantic feature extraction, hybrid modelling, and workload-aware routing. It demonstrated that combining different feature types can improve prompt representation, but richer features do not necessarily guarantee better results. Model selection must consider both validation performance and computational efficiency.

It also highlighted the importance of consistent data splits and validation conditions when comparing machine-learning approaches.

**Project Evidence**

- [train.py – Model training and candidate implementation](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/train.py)
- [validation.json – Validation results and policy comparisons](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/validation.json)

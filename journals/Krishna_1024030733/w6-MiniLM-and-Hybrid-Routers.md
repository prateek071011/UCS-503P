# Week 6: Building the MiniLM and Hybrid Router Candidates

## Work Completed

During Week 6, the focus shifted from researching MiniLM to implementing semantic and hybrid routing candidates. The semantic candidate used normalized MiniLM embeddings to capture the contextual meaning of prompts, while the hybrid candidate combined MiniLM embeddings with TF-IDF and standardized prompt-structure features.

For both candidates, separate models were trained for each Qwen model size. Logistic Regression estimated the probability of passing the checker, while Ridge Regression predicted total token consumption. These predictions were used to evaluate routing decisions based on quality and computational workload.

Both candidates reused the same grouped train-validation split and archived checker outcomes as the TF-IDF baseline, ensuring a fair comparison.

During validation, MiniLM and the hybrid candidate both achieved a qualifying pass rate of **40.65%**, with mean workloads of approximately **4,685 and 4,287 tokens**, respectively. However, the TF-IDF policy achieved the same pass rate with a lower workload. Therefore, both alternatives remained experimental rather than replacing the existing baseline.

## Learning Outcomes

This week demonstrated how combining semantic, lexical, and structural features can improve prompt representation. It also highlighted that richer features do not necessarily produce better routing decisions. Model selection must consider both validation performance and computational efficiency.

**Project Evidence** · [train.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/train.py) · [validation.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/validation.json)

# Week 6: Building the Deployed TF-IDF Router

## Work Completed

During Week 6, I focused on developing the machine learning-based router using the benchmark evaluation results collected during the earlier weeks. The objective was to select a suitable coding LLM while balancing accuracy and computational requirements.

### Training Data and Feature Extraction

Prepared the training dataset by combining coding prompts, archived pass/fail results and total token consumption for Qwen2.5-Coder 3B, 7B and 14B.

Implemented **TF-IDF (Term Frequency–Inverse Document Frequency)** to convert coding prompts into numerical feature vectors.

Used unigram and bigram features to capture important programming-related words and phrases. The TF-IDF vocabulary was fitted only on the training dataset to prevent data leakage.

### Success and Token Prediction

Implemented two machine learning techniques:

* **Logistic Regression:** Trained three independent classifiers to predict the probability of successful code execution for each Qwen model.
* **Ridge Regression:** Trained three regression models to estimate the total token consumption of each coding model.

These predictions allowed the router to compare the expected correctness and computational requirements of different models.

### Resource-Aware Model Selection

Implemented a scoring mechanism that balances predicted success probability against estimated computational workload.

The workload proxy was calculated as:

**Workload = Model Parameter Count × Predicted Total Tokens**

Evaluated different workload penalty coefficients using the validation dataset and selected **0.075** for the deployed routing policy.

The model with the highest final routing score is selected for the given prompt.

### Router Deployment

Saved the trained TF-IDF vectorizer, prediction models and routing policy using **Joblib**.

The resulting routing pipeline was:

**Coding Prompt → TF-IDF → Success and Token Prediction → Resource-Aware Scoring → Model Selection**

The router can make model selection decisions without retraining or running actual LLM inference through Ollama.

## Learning Outcomes

* Understood how TF-IDF represents textual coding prompts.
* Gained practical experience with Logistic Regression and Ridge Regression.
* Learned how to balance predicted accuracy and computational efficiency.
* Understood the difference between predicted success and actual execution results.

## Outcome

By the end of Week 6:

* The TF-IDF-based routing pipeline was implemented.
* Success probability and token prediction models were trained.
* The resource-aware routing policy was finalized.
* The trained router was saved as a reusable Joblib artifact.

**Project Evidence:** [train.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/train.py) · [router.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/router.py) · [router.joblib](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/outputs/router.joblib)

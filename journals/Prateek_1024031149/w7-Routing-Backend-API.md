# Week 7: Building the Local Routing Backend

## Work Completed

During Week 7, I focused on developing the backend for integrating the trained TF-IDF router with the SAGE research website. The objective was to make the routing system accessible through API endpoints without requiring actual LLM inference.

### Backend Development and Router Integration

Developed a local Python backend that loads the trained **Joblib router artifact** during server startup.

The backend was designed to:

* Accept coding prompts from the frontend.
* Process prompts using the trained routing pipeline.
* Return the selected coding model.
* Provide model-specific success probabilities and estimated token consumption.
* Measure the time required to make routing decisions.

Loading the trained router at startup eliminates the need to reload or retrain the machine learning models for every request.

### API Endpoint Development

Implemented API endpoints to support different application functionalities:

* **Routing API (`/api/route`):** Accepts a coding prompt and returns the selected model, predicted success probabilities, estimated resource requirements and routing latency.
* **Paraphrase API (`/api/paraphrases`):** Processes multiple variations of a coding prompt and checks whether the router consistently selects the same model.
* **Results APIs:** Provide access to saved benchmark results and validation reports for performance visualization.

Both routing and paraphrase endpoints use the same trained router to maintain consistent prediction behaviour.

### Frontend Integration and Input Validation

Configured the backend to serve the research dashboard, interactive playground and static frontend files.

Established a clear separation between live routing predictions and previously recorded benchmark results.

Implemented input validation to handle:

* Empty coding prompts.
* Invalid JSON requests.
* Unsupported paraphrase list sizes.

### Key Observation

The backend established the following application workflow:

**User Prompt → Backend API → Trained Router → Model Selection → Frontend Display**

The system performs intelligent model selection without launching Ollama or generating actual coding solutions, keeping the routing process lightweight.

## Learning Outcomes

* Gained practical experience in Python backend development and API integration.
* Learned how to integrate trained machine learning models into a web application.
* Understood the importance of input validation and consistent prediction logic.
* Learned how to separate live predictions from archived experimental results.

## Outcome

By the end of Week 7:

* The local routing backend was implemented.
* The trained TF-IDF router was integrated with the backend.
* Routing and paraphrase API endpoints were developed.
* Archived benchmark results were made accessible to the frontend.
* Input validation and error handling were implemented.

**Project Evidence:** [server.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/server.py) · [router.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/router.py) · [smoke.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/tests/smoke.py)

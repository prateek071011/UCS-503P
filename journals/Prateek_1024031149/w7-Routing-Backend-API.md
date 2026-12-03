# Week 7: Building the Local Routing Backend

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The backend loads the saved TF-IDF router at startup. The live route endpoint accepts a prompt and returns the model choice, per-model estimates, and measured selector latency. The paraphrase endpoint accepts a list of prompts, calls the same router for each one, and reports whether the choices agree.

The server also maps the research and playground pages, static scripts, and result URLs to repository files. That allows the frontend to request the saved benchmark and validation reports and keep those views distinct from live predictions. Input checks cover empty prompts, invalid JSON, and paraphrase lists outside the supported size.

## Learning Outcomes

Loading one frozen artifact and sharing its prediction logic across endpoints keeps the demo consistent. The web backend does model selection without launching a coding model.

**Project evidence** · [server.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/server.py) · [router.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/router.py) · [smoke.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/tests/smoke.py)


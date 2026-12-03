# Week 8: Integrating and Testing the Windows Demo

> **Team confirmation:** This is a proposed individual assignment based on the completed team artifacts. Confirm the student's specific share of the work and the week before submission.

## Work Completed

The launcher and backend were tested together after repository organization. An artifact error on port 8766 came from an older server process that still looked for the homepage in its previous location. The fix was to replace the stale process, use source-relative artifact paths, check the required files at startup, and bind the Windows port exclusively.

The launch checks exercised the dashboard files, result downloads, route and paraphrase APIs, and replay data. Artifact hashes matched across the relocation, and four fixed prompts produced the same saved predictions apart from measured latency. These checks tied the frontend and launcher back to the same deployed router rather than to a newly trained model.

## Learning Outcomes

Checking an occupied port and the resolved path can explain a failure before any model or output files need to be touched.

**Project evidence** · [start_sage.bat](https://github.com/prateek071011/UCS-503P/blob/main/code/start_sage.bat) · [smoke.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/tests/smoke.py) · [est-integrity.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/est-integrity.json)


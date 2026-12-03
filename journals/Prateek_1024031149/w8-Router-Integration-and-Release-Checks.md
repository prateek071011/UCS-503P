# Week 8: Integrating and Testing the Windows Demo

## Work Completed

During Week 8, I focused on final application integration, debugging and testing the SAGE routing system after reorganizing the project repository. The objective was to ensure that the complete application could run reliably on Windows using the existing trained router and experimental artifacts.

### Windows Launcher and Backend Debugging

Worked on integrating the Windows batch launcher with the Python backend to simplify application startup.

Encountered an artifact-loading error while accessing the application on port 8766. The issue was traced to an older server process that was still attempting to access files from their previous locations.

Resolved the issue by:

* Replacing the outdated server process.
* Updating file paths relative to the source directory.
* Implementing required file checks during server startup.
* Configuring exclusive port binding to prevent conflicting server processes.

These changes improved the reliability of the application after repository reorganization.

### Application Integration and Testing

Tested the integrated frontend, backend and Windows launcher to verify the functionality of the complete system.

The testing process covered:

* Research dashboard and frontend file loading.
* Live model selection through the routing API.
* Paraphrase testing and routing consistency.
* Archived benchmark replay functionality.
* Experimental result downloads.
* Loading of the trained router and supporting artifacts.

Used automated smoke tests to verify that the main application components were functioning correctly.

### Model and Artifact Integrity Verification

Verified that repository reorganization did not affect the trained router or existing experimental results.

Compared artifact hashes before and after relocation to confirm that the saved files remained unchanged.

Additionally, tested four fixed coding prompts and confirmed that the routing predictions remained identical, apart from measured routing latency.

This ensured that the final application continued using the original deployed router without requiring retraining.

### Key Observation

Application failures can result from incorrect file paths or conflicting server processes rather than problems with the trained machine learning model.

Systematic debugging and integration testing helped resolve these issues without modifying the existing research artifacts.

## Learning Outcomes

* Gained practical experience in application integration and Windows-based deployment.
* Learned how to identify and resolve port conflicts and file path errors.
* Understood the importance of automated smoke testing.
* Learned how artifact hashing helps maintain experimental integrity and reproducibility.

## Outcome

By the end of Week 8:

* The Windows launcher and backend were successfully integrated.
* Server startup and artifact-loading issues were resolved.
* Core application functionalities were tested.
* Trained model and experimental artifact integrity were verified.
* The SAGE application was prepared for the final project demonstration.

**Project Evidence:** [start_sage.bat](https://github.com/prateek071011/UCS-503P/blob/main/code/start_sage.bat) · [smoke.py](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/tests/smoke.py) · [est-integrity.json](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/est-integrity.json)

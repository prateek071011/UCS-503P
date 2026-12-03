# Testing and reproducibility

Run the API and launcher smoke test from the repository root:

```powershell
python code/sage/tests/smoke.py --launcher
```

It checks the static site and reports, rejects a duplicate Windows listener, compares frozen prediction payloads with four saved prompts, and exercises live routing and paraphrase endpoints. The deployment uses the saved TF-IDF Joblib model. The [integrity record](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/est-integrity.json) records digests across the EST move.

To reproduce historical experiments, first read the [technical reproducibility guide](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/docs/REPRODUCIBILITY.md). Those commands require saved artifacts and, for some runs, cached MiniLM weights. Use a scratch checkout to protect submitted results. The documentation build and the dashboard do not rerun experiments.

The GitHub workflow runs strict MkDocs validation on pull requests and pushes to `main` or `master`. Publication requires a manual workflow dispatch with the publish option and GitHub Pages configured to use GitHub Actions.


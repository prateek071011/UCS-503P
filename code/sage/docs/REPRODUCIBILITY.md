# Reproducibility

Use Python 3.12 and the pinned [runtime requirements](../requirements.txt). Start the site from the repository root with `.\code\start_sage.bat` or `python code/sage/server.py --port 8765`. Run `python code/sage/tests/smoke.py --launcher` to check the Windows launcher, pages, static assets, reports and live endpoints.

## Frozen evaluation

The [integrity manifest](integrity.json) records SHA-256 digests from before and after repository organization and four pre-move prediction snapshots. The smoke script compares the full prediction payloads excluding measured wall-clock latency. The router uses standard scikit-learn estimators serialized with Joblib. Load artifacts from a trusted checkout.

The website uses the saved [holdout](../outputs/results.json), [validation](../outputs/validation.json), [audit](../experiments/audit/audit_results.json), [statement](../experiments/statement/outputs/results.json) and [replay](../outputs/research.json) reports. The replay can be regenerated with `python code/sage/research_export.py`. The exporter validates aggregate checks against the frozen report before writing. This reads the saved router and archive without model training or generation.

## Historical reruns

For researcher-initiated reruns, install `python -m pip install -r code/sage/experiments/requirements.txt` and provide a locally cached `sentence-transformers/all-MiniLM-L6-v2`. The recorded environment used sentence-transformers 6.3.0 with PyTorch 2.15.0+cpu. The optional dependency file excludes a platform-specific PyTorch pin. A missing MiniLM checkpoint changes the original training candidates and the grouping path. Use a disposable copy for commands that replace outputs.

| Operation | Command (module commands run from `code/`) |
|---|---|
| Grouped architecture, policy and holdout rerun | `python code/sage/train.py` |
| Static presentation chart export | `python code/sage/charts.py` |
| Calibration and complexity audit rerun | `python -m sage.experiments.audit.audit` |
| Statement experiment rerun | `python -m sage.experiments.statement.statement_experiment` |
| Inspect the original semantic router | `python code/sage/experiments/semantic/sage_semantic_demo.py` |

For a legacy rerun in PowerShell, start at the repository root and use an absolute script path from a scratch directory so the original artifact filenames stay separate. The script reads the extracted dataset and outcomes by default. The old ZIP is optional through `--zip`.

```powershell
$sageLegacyScript = (Resolve-Path code/sage/experiments/semantic/sage_semantic_experiment.py).Path
$sageScratch = New-Item -ItemType Directory (Join-Path ([IO.Path]::GetTempPath()) ("sage-semantic-" + [Guid]::NewGuid()))
$env:HF_HUB_OFFLINE = "1"
Push-Location $sageScratch.FullName
try { python $sageLegacyScript } finally { Pop-Location }
```

Refer to the [experiment registry](../experiments/README.md) for configurations, exact results and known historical gaps.

## Organization verification

- Windows launcher and live API smoke tests passed. A fresh Python 3.12 environment installed the pinned runtime dependencies and passed the manual-server smoke test.
- Chrome checks passed for charts, controls, links, downloads, live routing, paraphrase testing and replay at desktop and mobile widths. See the [performance lab](../../../assets/screenshots/sage-performance.png) and [mobile site](../../../assets/screenshots/sage-mobile.png).
- SHA-256 matched for all 20 baseline files recorded in the integrity manifest. Four fixed prompts produced identical selected models, estimates, probabilities and policy diagnostics. No models were trained during organization.
- The benchmark ZIP contains seven files, each byte-identical to its extracted counterpart. The local ZIP was retained and ignored. The largest shareable file is the 14,451,672-byte benchmark JSONL. The inspected working tree has no file over 50 MB.
- The text scan found no matches for common private-key or credential patterns and no machine-specific user-directory paths. Email-like strings occur in the existing proposal and benchmark records. Review those materials and source permissions before public redistribution. See [dataset attribution and redistribution](DATA_ATTRIBUTION.md).


# SAGE implementation

SAGE selects among Qwen2.5-Coder 3B, 7B and 14B using a user prompt. The research dashboard displays predicted success, estimated workload and archived verified benchmark outcomes.

## Install and serve

From the repository root with Python 3.12:

```powershell
python -m pip install -r code/sage/requirements.txt
.\code\start_sage.bat --port 8766
```

The launcher prefers the root virtual environment, then one under `code/`, then the Python on PATH. The manual command is `python code/sage/server.py --port 8766`. The server resolves files from its own location, verifies required artifacts at startup, and binds to loopback. Visit the [local site](http://127.0.0.1:8766/) or [playground](http://127.0.0.1:8766/playground). The [root README](../../README.md) describes the separate MkDocs site.

## Local API

| Endpoint | Purpose |
|---|---|
| `POST /api/route` | Accepts a JSON object with a `prompt` string. Returns selection, per-model predictions and measured router time. |
| `POST /api/paraphrases` | Accepts a `prompts` array of 2–12 strings. Returns each route and selection unanimity. |
| `GET /api/results`, `/api/validation` | Saved holdout and validation results. |
| `GET /api/research` | Archived holdout replay with predictions and verified outcomes. |
| `GET /api/audit`, `/api/statement`, `/api/split` | Saved diagnostic and split evidence. |
| `GET /comparison.csv`, `/tradeoff.png`, `/resources.png` | Downloads and presentation charts. |

```powershell
Invoke-RestMethod http://127.0.0.1:8766/api/route -Method Post -ContentType 'application/json' -Body (@{prompt='Write a function that checks a palindrome.'} | ConvertTo-Json)
```

## Testing and reproduction

- Run `python code/sage/tests/smoke.py --launcher` for launcher, endpoint and frozen prediction checks.
- Run `python code/sage/train.py` in a scratch checkout to rerun grouped router fitting and policy selection. The [optional dependencies](experiments/requirements.txt) and the original cached MiniLM encoder are needed to reproduce semantic and hybrid runs.
- Run `python code/sage/research_export.py` in a scratch checkout to rebuild the holdout replay from the saved router and archive without fitting.
- See [methodology](docs/METHODOLOGY.md), the [experiment registry](experiments/README.md), [reproducibility](docs/REPRODUCIBILITY.md), the [format audit](docs/AUDIT.md), the [statement experiment](docs/STATEMENT_EXPERIMENT.md), and [dataset attribution](docs/DATA_ATTRIBUTION.md).


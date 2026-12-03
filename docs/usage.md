# Installation and usage

From the repository root on Windows with Python 3.12:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r code/sage/requirements.txt
.\code\start_sage.bat --port 8766
```

Open [the research dashboard](http://127.0.0.1:8766/) or [the playground](http://127.0.0.1:8766/playground). To start manually, run `.\.venv\Scripts\python.exe code/sage/server.py --port 8766`. Stop an earlier instance before starting another on the same port.

The playground can route one prompt, compare paraphrases, or replay archived holdout tasks. `POST /api/route` accepts a JSON object with a `prompt` string. `POST /api/paraphrases` accepts a `prompts` array. `GET /api/results`, `/api/validation`, and `/api/research` expose saved outcomes and replay data.

## Build or preview this documentation

```powershell
python -m pip install ".[docs]"
python -m mkdocs build --strict
python -m mkdocs serve
```

With Make, use `make docbuild` or `make docs`. MkDocs defaults to port 8000. These commands build or serve the static academic documentation locally.


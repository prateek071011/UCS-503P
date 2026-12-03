"""Exercise the local dashboard, reports and live routing API."""
import json
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import joblib

HERE = Path(__file__).resolve().parents[1]


def fetch(base, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        return response.read()


def main():
    command = [sys.executable, str(HERE / "server.py"), "--port", "0"]
    if len(sys.argv) > 1 and sys.argv[1] == "--launcher":
        command = ["cmd.exe", "/c", "start_sage.bat", "--port", "0"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True, cwd=HERE.parent) as process:
        try:
            url_line = process.stdout.readline().strip()
            assert url_line.startswith("SAGE dashboard at "), url_line
            base = url_line.split()[-1]
            if sys.platform == "win32":
                port = base.rsplit(":", 1)[1]
                duplicate = subprocess.run(
                    [sys.executable, str(HERE / "server.py"), "--port", port],
                    cwd=HERE.parent, capture_output=True, text=True, timeout=30,
                )
                assert duplicate.returncode != 0 and "Could not listen" in duplicate.stderr, duplicate.stderr
            html = fetch(base, "/")
            for section in ("overview", "architecture", "methodology", "benchmark", "experiments", "reliability"):
                assert f'id="{section}"'.encode() in html
            playground = fetch(base, "/playground")
            for section in ("playground", "paraphrases", "replay"):
                assert f'id="{section}"'.encode() in playground
            assert b"routing-form" in playground
            assert b"policyExplorer" in fetch(base, "/dashboard.js")
            assert b"ResizeObserver" in fetch(base, "/charts-ui.js")
            assert b"/api/paraphrases" in fetch(base, "/playground.js")
            assert b"--mint" in fetch(base, "/dashboard.css")
            assert fetch(base, "/tradeoff.png").startswith(b"\x89PNG")
            assert fetch(base, "/resources.png").startswith(b"\x89PNG")
            assert b"verified_accuracy_pct" in fetch(base, "/comparison.csv")
            validation = json.loads(fetch(base, "/api/validation"))
            report = json.loads(fetch(base, "/api/results"))
            assert validation["selected"] == report["selected"]
            research = json.loads(fetch(base, "/api/research"))
            assert len(research["replay"]) == report["counts"]["test"]
            outcomes = sum(r["passed"][r["selected"]] for r in research["replay"])
            assert abs(outcomes / len(research["replay"]) - report["test"]["SAGE"]["accuracy"]) < 1e-10
            assert json.loads(fetch(base, "/api/audit"))["groups"]["all"]["n"] == len(research["replay"])
            assert json.loads(fetch(base, "/api/statement"))["final_count"] > 0
            assert len(json.loads(fetch(base, "/api/split"))["test"]) == len(research["replay"])
            prompts = report["paraphrases"][0]["prompts"]
            live = json.loads(fetch(base, "/api/route", {"prompt": prompts[0]}))
            saved = report["paraphrases"][0]["routes"][0]
            assert live["selected"] == saved["selected"]
            for row, expected, size in zip(live["models"], saved["models"], (3, 7, 14)):
                assert 0 <= row["probability"] <= 1
                assert row["tokens"] >= 1
                assert abs(row["probability"] - expected["probability"]) < 1e-5
                assert abs(row["compute"] - size * row["tokens"]) < 1e-5
            assert live["router_ms"] > 0
            assert live["highest_predicted_success_model"] == max(
                live["models"], key=lambda m: m["probability"]
            )["model"]
            if report["selected"]["policy"][0] == "penalty":
                scale = joblib.load(HERE / "outputs/router.joblib")["scale"]
                scores = sorted(
                    (row["probability"] - report["selected"]["policy"][1] * row["compute"] / scale
                     for row in live["models"]),
                    reverse=True,
                )
                assert abs(live["policy_score_margin"] - (scores[0] - scores[1])) < 1e-9
            integrity = json.loads((HERE / "docs/integrity.json").read_text())
            for example in integrity["predictions_before_move"]:
                prediction = json.loads(fetch(base, "/api/route", {"prompt": example["prompt"]}))
                prediction.pop("router_ms")
                assert prediction == example["result"], example["prompt"]
            pair = json.loads(fetch(base, "/api/paraphrases", {"prompts": prompts}))
            assert pair["unanimous"] == (len({r["selected"] for r in pair["routes"]}) == 1)
            assert len(pair["routes"]) == len(prompts)
            try:
                fetch(base, "/api/route", {"prompt": "  "})
            except HTTPError as error:
                assert error.code == 400
            else:
                raise AssertionError("Empty prompt was accepted.")
            print(f"SAGE smoke passed · {live['selected']} · {live['router_ms']:.2f} ms")
        finally:
            if command[0] == "cmd.exe":
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
            else:
                process.terminate()


if __name__ == "__main__":
    main()


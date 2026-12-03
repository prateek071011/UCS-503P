"""Build the site’s per-problem evidence from the frozen router and archive."""
import json

import joblib
import numpy as np

from router import PARAMETERS, features, predict, select
from train import OUT, ROOT, read_data, score


def main():
    root = ROOT / "coding-benchmark"
    dataset = (root / "dataset/coding_benchmark.jsonl").read_bytes()
    ids, prompts, sources, y, tokens, seconds = read_data(dataset, (root / "result/combined_results.json").read_bytes())
    search = {key: i for i, key in enumerate(ids)}
    split = json.loads((OUT / "split.json").read_text())
    test = np.array([search[row["id"]] for row in split["test"]])
    bundle = joblib.load(OUT / "router.joblib")
    assert not bundle["encoder"], "This export corresponds to deployed TF-IDF."
    p, t = predict(bundle, features(bundle, [prompts[i] for i in test]))
    picks = select(p, t, bundle["policy"], bundle["scale"])
    archived = json.loads((OUT / "results.json").read_text())
    replay = score(y[test], tokens[test], seconds[test], np.eye(3)[picks])
    assert np.isclose(replay["accuracy"], archived["test"]["SAGE"]["accuracy"])
    assert np.isclose(replay["compute"], archived["test"]["SAGE"]["compute"])
    assert np.array_equal(replay["selection_counts"], archived["test"]["SAGE"]["selection_counts"])
    rows = [
        {"id": ids[i], "source": sources[i], "prompt": prompts[i], "selected": int(picks[j]),
         "probability": p[j].tolist(), "estimate": t[j].tolist(),
         "passed": y[i].tolist(), "tokens": tokens[i].tolist(), "seconds": seconds[i].tolist()}
        for j, i in enumerate(test)
    ]
    manifest = json.loads((root / "dataset/dataset_manifest.json").read_text())
    payload = {
        "dataset": {key: manifest[key] for key in ("total_problems", "source_counts", "task_type_counts")},
        "scale": bundle["scale"],
        "parameters": PARAMETERS.tolist(),
        "replay": rows,
    }
    (OUT / "research.json").write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(f"Exported {len(rows)} archived tasks without generation.")
    

if __name__ == "__main__":
    main()


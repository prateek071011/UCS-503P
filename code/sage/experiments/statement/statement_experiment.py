"""Bounded statement-feature experiment. Original SAGE artifacts are read-only."""
import csv
import hashlib
import json
from time import perf_counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

from sage.experiments.audit.audit import calibration, complexity
from sage.router import ENCODER, PARAMETERS, description, features, load_encoder, predict, select
from .statement_router import matrix, statement
from sage.train import OUT, POLICIES, ROOT, read_data, score

HERE = Path(__file__).resolve().parent
EXP = HERE / "outputs"
KINDS = {
    "Statement TF-IDF": (True, False, False),
    "Statement MiniLM": (False, True, False),
    "Statement hybrid": (True, True, False),
    "Statement hybrid + complexity": (True, True, True),
}
VARIANTS = ("function", "stdin", "paraphrase_function", "paraphrase_stdin", "cosmetic")


def read_tasks():
    with (HERE / "statement_tasks.tsv").open(encoding="utf-8", newline="") as f:
        tasks = list(csv.DictReader(f, delimiter="\t"))
    assert len({task["id"] for task in tasks}) == len(tasks)
    return tasks


def render(task):
    a, b, limits = (task[k] for k in ("statement", "paraphrase", "constraints"))
    function = "Implement solve(payload) for the task described above.\nReturn the result as a JSON-compatible value."
    stdin = "Input:\nRead payload as one JSON value from stdin.\nOutput:\nWrite the result as one JSON value."
    return [f"{body}\n\nConstraints:\n{limits}\n\n{contract}"
            for body, contract in ((a, function), (a, stdin), (b, function), (b, stdin))] + [
                f"### Problem statement:\n\n**{a}**\n\n### Constraints:\n- {limits.replace('<=', '≤')}\n\n{function}"
            ]


def embeddings(encoder, prompts, cleaned, split, tasks):
    sample = [statement(p) for task in tasks for p in render(task)]
    old_text = [description(x) for x in prompts]
    old_hash = hashlib.sha256(json.dumps([ENCODER, str(encoder.max_seq_length), old_text]).encode()).hexdigest()
    prior = OUT / f"embeddings-{old_hash[:16]}.npy"
    old = np.load(prior, allow_pickle=False) if prior.exists() else None
    lookup = {" ".join(p.split()): x for p, x in zip(old_text, old)} if old is not None else {}
    relevant = [cleaned[i] for i in split] + sample
    missing = list(dict.fromkeys(p for p in relevant if p not in lookup))
    key = hashlib.sha256(json.dumps([ENCODER, encoder.max_seq_length, missing]).encode()).hexdigest()[:16]
    path = EXP / f"embeddings-{key}.npy"
    print(f"MiniLM reuse: {len(relevant) - sum(p not in lookup for p in relevant)} rows; encode {len(missing)} unique texts", flush=True)
    if missing:
        if not path.is_file():
            np.save(path, encoder.encode(missing, normalize_embeddings=True, batch_size=32, show_progress_bar=False))
        lookup.update(zip(missing, np.load(path, allow_pickle=False)))
    benchmark = np.vstack([lookup[cleaned[i]] for i in split])
    return benchmark, np.vstack([lookup[p] for p in sample])


def fit_bundle(name, texts, vectors, tr_count, y, t):
    lexical, semantic, cue = KINDS[name]
    train_text = texts[:tr_count]
    b = {"architecture": name, "encoder": semantic, "vectorizer": None, "cue_scaler": None,
         "scale": float((t * PARAMETERS).mean())}
    if lexical:
        b["vectorizer"] = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=24000, sublinear_tf=True).fit(train_text)
    if cue:
        b["cue_scaler"] = StandardScaler().fit(complexity(train_text))
    x = matrix(b, train_text, vectors[:tr_count] if semantic else None)
    b["classifiers"] = [LogisticRegression(C=2, max_iter=500).fit(x, y[:, j]) for j in range(3)]
    b["regressors"] = [Ridge(alpha=12, solver="lsqr").fit(x, t[:, j]) for j in range(3)]
    return b


def consistency(p, t, tasks, policy, scale):
    n = len(VARIANTS)
    choice = select(p, t, policy, scale).reshape(-1, n)
    probability = p.reshape(-1, n, 3)
    token = t.reshape(-1, n, 3)
    rows = []
    for task, c, prob, tok in zip(tasks, choice, probability, token):
        rows.append({"id": task["id"], "difficulty": task["difficulty"],
                     "selected_billions": PARAMETERS[c].tolist(),
                     "probability": prob.tolist(), "estimated_tokens": tok.tolist(),
                     "mean_format_probability_drift": float(abs(prob[[0, 2]] - prob[[1, 3]]).mean()),
                     "mean_cosmetic_probability_drift": float(abs(prob[0] - prob[4]).mean()),
                     "format_agreement": float((c[[0, 2]] == c[[1, 3]]).mean()),
                     "paraphrase_agreement": float((c[:2] == c[2:4]).mean()),
                     "cosmetic_agreement": bool(c[0] == c[4]),
                     "unanimous": bool((c == c[0]).all())})
    metrics = ["format_agreement", "paraphrase_agreement", "cosmetic_agreement", "unanimous",
               "mean_format_probability_drift", "mean_cosmetic_probability_drift"]
    return {"n": len(rows), **{k: float(np.mean([r[k] for r in rows])) for k in metrics}, "tasks": rows}


def main():
    EXP.mkdir(exist_ok=True)
    source = ROOT / "coding-benchmark"
    dataset = (source / "dataset/coding_benchmark.jsonl").read_bytes()
    ids, prompts, _, y, t, seconds = read_data(dataset, (source / "result/combined_results.json").read_bytes())
    names = {name: i for i, name in enumerate(ids)}
    partitions = json.loads((OUT / "split.json").read_text())
    tr, va, te = [np.array([names[k["id"]] for k in partitions[s]]) for s in ("train", "validation", "test")]
    original = json.loads((OUT / "validation.json").read_text())
    # Use the original validation floor and cap validation workload at half of fixed 14B.
    floor, cap = original["target"], float((t[va, 2] * 14).mean() / 2)
    tasks = read_tasks()
    dev = [r for r in tasks if r["split"] == "dev"]
    final = [r for r in tasks if r["split"] == "final"]
    tasks = dev + final
    combined = np.r_[tr, va, te]
    cleaned = [statement(p) for p in prompts]
    ordered = [cleaned[i] for i in combined]
    encoder = load_encoder()
    vectors, probe_vectors = embeddings(encoder, prompts, cleaned, combined, tasks)
    n = len(VARIANTS) * len(dev)
    dev_prompts = [p for task in dev for p in render(task)]
    dev_clean = [statement(p) for p in dev_prompts]
    live = joblib.load(OUT / "router.joblib")
    original_p, original_t = predict(live, features(live, [prompts[i] for i in va]))
    base_dev = predict(live, features(live, dev_prompts))
    candidate_rows, bundles = {}, {}
    for kind in KINDS:
        bundle = bundles[kind] = fit_bundle(kind, ordered, vectors, len(tr), y[tr], t[tr])
        use_embeddings = bundle["encoder"]
        ends = slice(len(tr), len(tr) + len(va))
        p, tok = predict(bundle, matrix(bundle, ordered[ends], vectors[ends] if use_embeddings else None))
        dp, dt = predict(bundle, matrix(bundle, dev_clean, probe_vectors[:n] if use_embeddings else None))
        trials = []
        for policy in POLICIES:
            val = score(y[va], t[va], seconds[va], np.eye(3)[select(p, tok, policy, bundle["scale"])])
            dev_eval = consistency(dp, dt, dev, policy, bundle["scale"])
            stability = float(np.mean([dev_eval[k] for k in ("format_agreement", "paraphrase_agreement", "cosmetic_agreement")]))
            trials.append({"policy": policy, **val, "dev_stability": stability})
        feasible = [r for r in trials if r["accuracy"] >= floor - 1e-12 and r["compute"] <= cap]
        rank = lambda r: (-r["accuracy"], -r["dev_stability"], r["compute"])
        picked = min(feasible or trials, key=rank)
        bundle["policy"] = picked["policy"]
        candidate_rows[kind] = {
            "selected": picked, "eligible": bool(feasible), "validation_calibration": calibration(y[va], p),
            "dev": consistency(dp, dt, dev, bundle["policy"], bundle["scale"]), "trials": trials,
        }
        print(f"Validation: {kind} {picked}", flush=True)
    eligible = [k for k, v in candidate_rows.items() if v["eligible"]]
    winner = min(eligible or list(KINDS), key=lambda k: rank(candidate_rows[k]["selected"]))
    alternative = bundles[winner]
    joblib.dump(alternative, EXP / "candidate.joblib", compress=3)
    print(f"Frozen before final scoring: {winner}", flush=True)
    test_start = len(tr) + len(va)
    start = perf_counter()
    final_prompts = [p for task in final for p in render(task)]
    final_cleaned = [statement(p) for p in final_prompts]
    baseline_p, baseline_t = predict(live, features(live, [prompts[i] for i in te]))
    alt_p, alt_t = predict(alternative, matrix(alternative, ordered[test_start:],
                                              vectors[test_start:] if alternative["encoder"] else None))
    def benchmark(bundle, p, tok):
        return {**score(y[te], t[te], seconds[te], np.eye(3)[select(p, tok, bundle["policy"], bundle["scale"])]),
                "calibration": calibration(y[te], p)}
    test = {"deployed": benchmark(live, baseline_p, baseline_t), "candidate": benchmark(alternative, alt_p, alt_t),
            "fixed_14b": score(y[te], t[te], seconds[te], np.tile(np.eye(3)[2], (len(te), 1)))}
    final_probes = {"deployed": consistency(*predict(live, features(live, final_prompts)), final, live["policy"], live["scale"])}
    for kind, bundle in bundles.items():
        final_probes[kind] = consistency(*predict(bundle, matrix(bundle, final_cleaned, probe_vectors[n:] if bundle["encoder"] else None)),
                                         final, bundle["policy"], bundle["scale"])
    savings = 1 - test["candidate"]["compute"] / test["fixed_14b"]["compute"]
    agreement_gain = final_probes[winner]["unanimous"] - final_probes["deployed"]["unanimous"]
    # Gate an opt-in dashboard alternative; do not swap to another candidate after this check.
    qualifies = bool(eligible and test["candidate"]["accuracy"] >= .445 and savings >= .50
                     and agreement_gain >= 4 / len(final) - 1e-12)
    report = {"winner": winner, "validation_floor": floor, "validation_workload_cap": cap,
              "dev_count": len(dev), "final_count": len(final), "variants": VARIANTS,
              "baseline_validation": {**original["selected"], "calibration": calibration(y[va], original_p),
                                      "dev": consistency(*base_dev, dev, live["policy"], live["scale"])},
              "candidates": candidate_rows, "holdout_count": len(te), "holdout": test,
              "holdout_workload_savings": savings, "final_probes": final_probes,
              "dashboard_qualified": qualifies, "final_scoring_seconds": perf_counter() - start}
    (EXP / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(f"Holdout candidate: {test['candidate']['accuracy']:.2%}; workload savings {savings:.2%}; enable: {qualifies}", flush=True)


if __name__ == "__main__":
    main()


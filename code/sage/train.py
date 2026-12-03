"""Train against archived outcomes; split and select before scoring the holdout."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
from time import perf_counter

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

import joblib
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.preprocessing import StandardScaler

if __package__:
    from .router import ENCODER, MODELS, PARAMETERS, description, features, load_encoder, predict, route, select, structure
else:
    from router import ENCODER, MODELS, PARAMETERS, description, features, load_encoder, predict, route, select, structure

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "outputs"
TAGS = [f"qwen2.5-coder:{size}b" for size in PARAMETERS]
POLICIES = (
    [("penalty", x) for x in (0, .01, .025, .05, .075, .1, .15, .22, .32)]
    + [("tolerance", x) for x in (.015, .03, .05, .075, .1, .15)]
    + [("confidence", x) for x in (.45, .55, .65)]
)


def read_data(dataset, results):
    data = [json.loads(line) for line in dataset.splitlines()]
    ids = [d["problem_id"] for d in data]
    rows = [r for r in json.loads(results)["results"] if r["model"] in TAGS]
    records = {(r["problem_id"], r["model"]): r for r in rows}
    if len(set(ids)) != len(ids) or len(rows) != len(records):
        raise ValueError("Duplicate dataset IDs or model outcomes")
    grid = [[records[i, m] for m in TAGS] for i in ids]
    y = np.array([[bool(r["results"]["passed"]) for r in row] for row in grid])
    tokens, seconds = [
        np.array([[r["run_meta"][key] for r in row] for row in grid], dtype=float)
        for key in ("total_tokens", "generation_time_s")
    ]
    if not np.isfinite(tokens).all() or not np.isfinite(seconds).all() or (tokens < 0).any() or (seconds < 0).any():
        raise ValueError("Invalid resource measurements")
    return ids, [d["prompt"] for d in data], np.array([d["source"] for d in data]), y, tokens, seconds


def cached_embeddings(encoder, prompts):
    key = hashlib.sha256(json.dumps([ENCODER, str(encoder.max_seq_length), prompts]).encode()).hexdigest()
    cache = OUT / f"embeddings-{key[:16]}.npy"
    if not cache.exists():
        vectors = encoder.encode(prompts, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
        with cache.with_suffix(".tmp").open("wb") as temp:
            np.save(temp, vectors)
        cache.with_suffix(".tmp").replace(cache)
    return np.load(cache, allow_pickle=False)


def group_prompts(prompts, semantic):
    normalized = [" ".join(description(p).casefold().split()) for p in prompts]
    vectors = HashingVectorizer(analyzer="char", ngram_range=(3, 5), n_features=2**18).transform(normalized)
    similarity = (vectors @ vectors.T).toarray()
    related = similarity >= .83
    if semantic is not None:
        related |= (similarity >= .30) & (semantic @ semantic.T >= .90)
    parents = list(range(len(prompts)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    exact = {}
    for i, prompt in enumerate(normalized):
        parents[root(i)] = root(exact.setdefault(prompt, i))
    for i, j in zip(*np.where(np.triu(related, k=1))):
        parents[root(int(i))] = root(int(j))
    return np.array([root(i) for i in range(len(prompts))])


def train_bundle(kind, prompts, tr, y, tokens, semantic):
    bundle = {"architecture": kind, "encoder": kind in {"MiniLM", "Hybrid"}, "vectorizer": None, "scaler": None}
    training_prompts = [prompts[i] for i in tr]
    if kind != "MiniLM":
        bundle["vectorizer"] = TfidfVectorizer(ngram_range=(1, 2), max_features=24000, min_df=2, sublinear_tf=True).fit(training_prompts)
    if kind == "Hybrid":
        bundle["scaler"] = StandardScaler().fit(structure(training_prompts))
    x = features(bundle, training_prompts, semantic[tr] if bundle["encoder"] else None)
    bundle["classifiers"] = [LogisticRegression(C=2, max_iter=500).fit(x, y[tr, j]) for j in range(3)]
    bundle["regressors"] = [Ridge(alpha=12, solver="lsqr").fit(x, tokens[tr, j]) for j in range(3)]
    bundle["scale"] = float((tokens[tr] * PARAMETERS).mean())
    return bundle


def score(y, tokens, seconds, weight):
    n = len(y)
    return {
        "accuracy": float((y * weight).sum() / n),
        "tokens": float((tokens * weight).sum() / n),
        "compute": float((tokens * PARAMETERS * weight).sum() / n),
        "recorded_seconds": float((seconds * weight).sum() / n),
        "selection_counts": weight.sum(axis=0).tolist(),
    }


def historical(encoder):
    """Replay the prior split using the byte-identical extracted archive files."""
    semantic = HERE / "experiments/semantic"
    saved = semantic / "sage_semantic_router.joblib"
    claimed = semantic / "sage_semantic_results.json"
    benchmark = ROOT / "coding-benchmark"
    ids, prompts, source, y, tokens, seconds = read_data(
        (benchmark / "dataset/coding_benchmark.jsonl").read_bytes(),
        (benchmark / "result/combined_results.json").read_bytes(),
    )
    groups = {}
    for i, prompt in enumerate(prompts):
        groups.setdefault(" ".join(prompt.lower().split()), []).append(i)
    groups = list(groups.values())
    strata = np.array([source[g[0]] for g in groups])
    _, tmp = train_test_split(np.arange(len(groups)), test_size=.3, random_state=42, stratify=strata)
    _, te = train_test_split(tmp, test_size=.5, random_state=42, stratify=strata[tmp])
    te = [i for j in te for i in groups[j]]
    strategies = {tag: score(y[te], tokens[te], seconds[te], np.tile(np.eye(3)[j], (len(te), 1))) for j, tag in enumerate(TAGS)}
    if encoder is not None and saved.exists():
        old = joblib.load(saved)
        embeds = encoder.encode([prompts[i] for i in te], normalize_embeddings=True, batch_size=32)
        if old["policy"] == "logistic":
            p = np.column_stack([m.predict_proba(embeds)[:, 1] for m in old["classifiers"]])
            c = np.column_stack([np.expm1(m.predict(embeds)) for m in old["regressors"]])
        else:
            from sklearn.metrics.pairwise import cosine_similarity

            sims = cosine_similarity(embeds, old["train_vectors"])
            near = np.argsort(sims, axis=1)[:, -15:]
            weights = np.maximum(np.take_along_axis(sims, near, axis=1), 0) + .001
            weights /= weights.sum(axis=1, keepdims=True)
            p = (old["train_pass"][near] * weights[:, :, None]).sum(axis=1)
            c = (old["train_cost"][near] * weights[:, :, None]).sum(axis=1)
        strategies["SAGE"] = score(y[te], tokens[te], seconds[te], np.eye(3)[(p - old["lambda"] * c / old["scale"]).argmax(axis=1)])
    previous = json.loads(claimed.read_text())["test"] if claimed.exists() else {}
    return {"problems": len(te), "strategies": strategies, "matches_reported_accuracy_and_compute": {
        name: round(row["accuracy"] * 100, 2) == previous[name]["pass_pct"]
        and round(row["compute"], 2) == previous[name]["compute_proxy"]
        for name, row in strategies.items() if name in previous
    }, "tfidf_status": "Reported only; original fitted artifact or experiment output unavailable."}


def main():
    OUT.mkdir(exist_ok=True)
    base = ROOT / "coding-benchmark"
    ids, prompts, source, y, tokens, seconds = read_data(
        (base / "dataset/coding_benchmark.jsonl").read_bytes(),
        (base / "result/combined_results.json").read_bytes(),
    )
    encoder = None
    embeddings = None
    try:
        encoder = load_encoder()
        embeddings = cached_embeddings(encoder, [description(p) for p in prompts])
    except (ImportError, OSError) as error:
        print(f"Cached MiniLM unavailable. Running lexical candidates only. {error}", flush=True)
        encoder = None
    groups = group_prompts(prompts, embeddings)
    splitter = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=2026)
    folds = [held for _, held in splitter.split(ids, source, groups)]
    tr, va, te = np.sort(np.concatenate(folds[2:])), folds[1], folds[0]
    assert not (set(groups[tr]) & set(groups[va]) or set(groups[tr]) & set(groups[te]) or set(groups[va]) & set(groups[te]))
    target = max(y[va, 2].mean() - .03, y[va, 1].mean() + 1 / len(va))
    bundles, trials = {}, []
    kinds = ["TF-IDF", "MiniLM", "Hybrid"] if embeddings is not None else ["TF-IDF"]
    for kind in kinds:
        bundle = bundles[kind] = train_bundle(kind, prompts, tr, y, tokens, embeddings)
        x = features(bundle, [prompts[i] for i in va], embeddings[va] if bundle["encoder"] else None)
        p, t = predict(bundle, x)
        for policy in POLICIES:
            picks = select(p, t, policy, bundle["scale"])
            trials.append({"architecture": kind, "policy": policy, **score(y[va], tokens[va], seconds[va], np.eye(3)[picks])})
        print(f"Validated {kind}", flush=True)
    feasible = [r for r in trials if r["accuracy"] + 1e-12 >= target]
    best = min(feasible, key=lambda r: (r["compute"], -r["accuracy"])) if feasible else min(trials, key=lambda r: (-r["accuracy"], r["compute"]))
    bundle = bundles[best["architecture"]]
    bundle["policy"] = best["policy"]
    joblib.dump(bundle, OUT / "router.tmp", compress=3)
    (OUT / "router.tmp").replace(OUT / "router.joblib")
    (OUT / "validation.json").write_text(json.dumps({"target": target, "selected": best, "trials": trials}, indent=2))
    print(f"Saved selected router: {best}", flush=True)
    selected_encoder = encoder if bundle["encoder"] else None
    route(bundle, prompts[tr[0]], selected_encoder)
    outcomes = [route(bundle, prompts[i], selected_encoder) for i in te]
    picks = np.array([MODELS.index(r["selected"]) for r in outcomes])
    yt, tt, st = y[te], tokens[te], seconds[te]
    result = {}
    for j, name in enumerate(MODELS):
        result[name] = score(yt, tt, st, np.tile(np.eye(3)[j], (len(te), 1)))
    result["SAGE"] = score(yt, tt, st, np.eye(3)[picks])
    c = tt * PARAMETERS
    # Independent stochastic policy with exactly matched expected holdout workload.
    order = c.mean(axis=0).argsort()
    lo, hi = order[[0, -1]]
    mix = (result["SAGE"]["compute"] - c[:, lo].mean()) / (c[:, hi].mean() - c[:, lo].mean())
    mix = float(np.clip(mix, 0, 1))
    random = np.zeros(3)
    random[[lo, hi]] = [1 - mix, mix]
    result["Compute-matched random (expected)"] = score(yt, tt, st, np.tile(random, (len(te), 1)))
    oracle = np.where(yt.any(axis=1, keepdims=True) & ~yt, np.inf, c).argmin(axis=1)
    result["Oracle (observed upper bound)"] = score(yt, tt, st, np.eye(3)[oracle])
    paraphrases = []
    for prompts_group in json.loads((HERE / "paraphrases.json").read_text()):
        routes = [route(bundle, prompt, selected_encoder) for prompt in prompts_group]
        paraphrases.append({"prompts": prompts_group, "routes": routes, "unanimous": len({r["selected"] for r in routes}) == 1})
    model_latency = [r["router_ms"] for r in outcomes]
    report = {
        "models": MODELS, "seed": 2026, "counts": {"train": len(tr), "validation": len(va), "test": len(te)},
        "group_count": len(set(groups)), "largest_group": int(np.bincount(groups).max()),
        "validation_constraint_met": bool(feasible), "validation_target": target,
        "selected": best, "test": result, "random_mixture": random.tolist(),
        "compute_savings": 1 - result["SAGE"]["compute"] / result[MODELS[2]]["compute"],
        "token_savings": 1 - result["SAGE"]["tokens"] / result[MODELS[2]]["tokens"],
        "router_ms_median": float(np.median(model_latency)), "router_ms_p95": float(np.quantile(model_latency, .95)),
        "paraphrases": paraphrases, "historical": historical(encoder),
        "notes": ["Previously inspected data; this new grouped holdout is an internal estimate.",
                  "Workload is billions of parameters multiplied by recorded total tokens.",
                  "Recorded generation times are from different machines."],
    }
    split = {label: [{"id": ids[i], "group": ids[groups[i]]} for i in indexes]
             for label, indexes in (("train", tr), ("validation", va), ("test", te))}
    (OUT / "split.json").write_text(json.dumps(split, indent=2))
    (OUT / "results.json").write_text(json.dumps(report, indent=2))
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["strategy", "verified_accuracy_pct", "total_tokens_mean", "compute_proxy_mean",
                     "recorded_generation_seconds_mean", "3B_count", "7B_count", "14B_count"])
    for name, row in result.items():
        writer.writerow([name, 100 * row["accuracy"], row["tokens"], row["compute"], row["recorded_seconds"], *row["selection_counts"]])
    (OUT / "comparison.csv").write_text(output.getvalue(), newline="")
    print(json.dumps({k: report[k] for k in ("counts", "test", "compute_savings", "historical")}, indent=2))


if __name__ == "__main__":
    main()


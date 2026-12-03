"""Isolated diagnostic of the frozen router and validation-only feature ablations."""
import hashlib
import json
import re
from collections import Counter

import joblib
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from pathlib import Path

from sage.train import OUT, POLICIES, ROOT, read_data, score, train_bundle
from sage.router import ENCODER, PARAMETERS, description, features, load_encoder, predict, select

LAMBDAS = [0, .025, .05, .075, .1, .15]
NUM = r"(?:\d+\s*\*\s*)?10\s*(?:\^|\*\*)\s*\{?\d+\}?|\d[\d,]*"
BOUND = re.compile(rf"(?:<=|≤|<)\s*\$?\s*({NUM})")
HINTS = (
    r"\b(?:updates?|modif(?:y|ies|ications?))\b",
    r"\b(?:queries|query|operations?)\b",
    r"\b(?:ranges?|intervals?|subarrays?)\b",
    r"\b(?:minimum|maximum|min|max)\b",
    r"\b(?:online|dynamic|interleaved)\b",
    r"\b(?:graph|vertices|edges|tree|segment tree)\b",
    r"\b(?:complexity|logarithmic|quadratic)\b|O\s*\(",
)
EASY = "Given an array of n signed integers, find the sum of all even elements."
HARD = ("Maintain an array of n signed integers under q interleaved operations. "
        "Each update adds a signed integer to every element in an inclusive range [l, r]. "
        "Each query asks for the minimum element in an inclusive range [l, r] after all prior updates.")
PAIR = "Input:\nThe input gives n and the operation data if applicable.\nOutput:\nPrint the requested result(s)."


def numeric_value(text):
    digits = re.findall(r"\d+", text.replace(",", ""))
    if len(digits) == 1:
        return np.log10(max(1, int(digits[0][:20])))
    return min(20, int(digits[-1][:4])) + (np.log10(max(1, int(digits[0]))) if len(digits) > 2 else 0)


def complexity(prompts):
    rows = []
    for p in prompts:
        # Explicit upper bounds only. Suppress sample input and output literals.
        text = re.split(r"(?im)^\s*(?:your function must satisfy|examples?\b|sample (?:input|output)\b)", p, maxsplit=1)[0]
        bounds = [min(20, numeric_value(m)) for m in BOUND.findall(text)]
        limits = [max(bounds, default=0), np.log1p(len(bounds)), sum(v >= 5 for v in bounds)]
        statement = description(text).lower()
        hints = [bool(re.search(pattern, statement, re.I)) for pattern in HINTS]
        rows.append([*limits, *hints, all(hints[:3])])
    return np.array(rows, dtype=float)


def calibration(y, p):
    output = []
    for j in range(3):
        actual, pred = y[:, j], p[:, j]
        bins = []
        for i in range(5):
            use = np.minimum((pred * 5).astype(int), 4) == i
            if use.any():
                bins.append({"interval": [i / 5, (i + 1) / 5], "n": int(use.sum()),
                             "mean_prediction": float(pred[use].mean()), "observed": float(actual[use].mean())})
        output.append({"mean_prediction": float(pred.mean()), "observed": float(actual.mean()),
                       "brier": float(np.mean((pred - actual) ** 2)),
                       "auc": float(roc_auc_score(actual, pred)) if len(set(actual)) == 2 else None,
                       "ece_5": sum(b["n"] * abs(b["observed"] - b["mean_prediction"]) for b in bins) / len(y),
                       "bins": bins})
    return output


def stats(data, p, estimate, indexes, select_indices):
    y, t, seconds = (a[indexes] for a in data)
    chosen = select_indices[indexes]
    return {"n": len(y), "fixed_accuracy": y.mean(axis=0).tolist(),
            "prediction_mean": p[indexes].mean(axis=0).tolist(),
            "estimated_tokens": estimate[indexes].mean(axis=0).tolist(),
            "estimated_workload": (estimate[indexes] * PARAMETERS).mean(axis=0).tolist(),
            "recorded_tokens": t.mean(axis=0).tolist(), "calibration": calibration(y, p[indexes]),
            "router": score(y, t, seconds, np.eye(3)[chosen])}


def evaluate_trials(y, tokens, seconds, indexes, p, t, scale, target):
    trials = []
    for policy in POLICIES:
        choice = select(p, t, policy, scale)
        trials.append({"policy": policy, **score(y[indexes], tokens[indexes], seconds[indexes], np.eye(3)[choice])})
    qualified = [r for r in trials if r["accuracy"] >= target - 1e-12]
    best = min(qualified, key=lambda r: (r["compute"], -r["accuracy"])) if qualified else min(trials, key=lambda r: (-r["accuracy"], r["compute"]))
    return {"selected": best, "qualified": bool(qualified), "calibration": calibration(y[indexes], p)}


def main():
    base = ROOT / "coding-benchmark"
    dataset = (base / "dataset/coding_benchmark.jsonl").read_bytes()
    ids, prompts, source, y, tokens, seconds = read_data(dataset, (base / "result/combined_results.json").read_bytes())
    metadata = [json.loads(line) for line in dataset.splitlines()]
    task = np.array([d["task_type"] for d in metadata])
    difficulty = np.array([str(d["human_difficulty"]) for d in metadata])
    index = {key: i for i, key in enumerate(ids)}
    splits = json.loads((OUT / "split.json").read_text())
    tr, va, te = [np.array([index[r["id"]] for r in splits[key]]) for key in ("train", "validation", "test")]
    report = json.loads((OUT / "validation.json").read_text())
    bundle = joblib.load(OUT / "router.joblib")
    p, t = predict(bundle, features(bundle, prompts))
    chosen = select(p, t, bundle["policy"], bundle["scale"])
    data = (y, tokens, seconds)
    strata = {"all": te}
    for k in np.unique(task):
        strata["format/" + k] = te[task[te] == k]
    for k in ("easy", "hard"):
        strata["difficulty/" + k] = te[difficulty[te] == k]
        strata["codecontests/" + k] = te[(difficulty[te] == k) & (source[te] == "codecontests")]
    report_out = {
        "groups": {k: stats(data, p, t, ii, chosen) for k, ii in strata.items() if len(ii)},
        "training_labels": {k: {"n": len(ii), "passes": y[ii].sum(axis=0).tolist()}
                            for k, ii in [("all", tr), *((v, tr[task[tr] == v]) for v in np.unique(task))]},
        "difficulty_sources": {k: dict(Counter(source[ii])) for k, ii in strata.items() if k.startswith("difficulty/")},
        "existing_candidates": {},
        "penalty_sweep": {},
        "frozen_policy": bundle["policy"],
        "frozen_scale": bundle["scale"],
    }
    for kind in dict.fromkeys(r["architecture"] for r in report["trials"]):
        eligible = [r for r in report["trials"] if r["architecture"] == kind and r["accuracy"] >= report["target"] - 1e-12]
        if eligible:
            report_out["existing_candidates"][kind] = min(eligible, key=lambda r: r["compute"])
    print("Read existing validation comparison", flush=True)
    for lam in LAMBDAS:
        picks = select(p, t, ("penalty", lam), bundle["scale"])
        report_out["penalty_sweep"][str(lam)] = {
            label: score(y[ii], tokens[ii], seconds[ii], np.eye(3)[picks[ii]])
            for label, ii in [("validation", va), *strata.items()] if len(ii)
        }
    top = p.argmax(axis=1)
    suppressed = (top == 2) & (chosen != 2)
    disappointed = y[:, 2] & ~y[np.arange(len(y)), chosen]
    inverse = ~y[:, 2] & y[np.arange(len(y)), chosen]
    report_out["suppressed_14b"] = {
        k: {"n": int(suppressed[ii].sum()), "14b_only_wins_pairwise": int((suppressed[ii] & disappointed[ii]).sum()),
            "selected_only_wins_pairwise": int((suppressed[ii] & inverse[ii]).sum())}
        for k, ii in strata.items() if len(ii)
    }

    probes = {}
    for name, body in (("even_sum", EASY), ("range_add_min", HARD)):
        for suffix, extra in (
            ("stdin_large", "Constraints: 1 <= n <= 200000 and 1 <= q <= 200000.\n\n" + PAIR if name == "range_add_min"
             else "Constraints: 1 <= n <= 200000.\n\n" + PAIR),
            ("stdin_small", "Constraints: 1 <= n <= 50 and 1 <= q <= 50.\n\n" + PAIR if name == "range_add_min"
             else "Constraints: 1 <= n <= 50.\n\n" + PAIR),
            ("function_large", ("Constraints: 1 <= n <= 200000 and 1 <= q <= 200000." if name == "range_add_min"
                                else "Constraints: 1 <= n <= 200000.")
             + "\n\nImplement solve(arr, operations) and return the requested result(s) without reading stdin."),
        ):
            probes[name + "/" + suffix] = body + "\n\n" + extra
    probe_text = list(probes.values())
    pp, pt = predict(bundle, features(bundle, probe_text))
    penalty = bundle["policy"][1]
    report_out["probes"] = {
        name: {"prompt": probes[name], "probabilities": a.tolist(), "estimated_tokens": b.tolist(),
               "estimated_workload": (b * PARAMETERS).tolist(),
               "selected_model_billions": int(PARAMETERS[choice]),
               "unpenalized_model_billions": int(PARAMETERS[a.argmax()]),
               "scores": (a - penalty * b * PARAMETERS / bundle["scale"]).tolist()}
        for name, a, b, choice in zip(probes, pp, pt, select(pp, pt, bundle["policy"], bundle["scale"]))
    }
    lexical = bundle["vectorizer"]
    names = lexical.get_feature_names_out()
    report_out["tfidf_top_coefficients"] = []
    for classifier in bundle["classifiers"]:
        order = np.argsort(classifier.coef_[0])
        report_out["tfidf_top_coefficients"].append({"negative": names[order[:12]].tolist(), "positive": names[order[-12:][::-1]].tolist()})
    # A benchmark-format-only control estimates rates from training rows.
    format_p = np.array([y[tr[task[tr] == k]].mean(axis=0) for k in task[va]])
    result = {"format_only_control": calibration(y[va], format_p),
              "frozen_tfidf": evaluate_trials(y, tokens, seconds, va, p[va], t[va], bundle["scale"], report["target"])}
    encoder = load_encoder()
    statements = [description(p) for p in prompts]
    cache_key = hashlib.sha256(json.dumps([ENCODER, str(encoder.max_seq_length), statements]).encode()).hexdigest()
    semantic = np.load(OUT / f"embeddings-{cache_key[:16]}.npy", allow_pickle=False)
    probe_semantic = encoder.encode([description(p) for p in probe_text], normalize_embeddings=True)
    report_out["probe_candidates"] = {}
    def probe_predictions(name, model, x, policy):
        prob, tok = predict(model, x)
        picks = select(prob, tok, policy, bundle["scale"])
        report_out["probe_candidates"][name] = {
            key: {"probabilities": a.tolist(), "estimated_tokens": b.tolist(),
                  "selected_model_billions": int(PARAMETERS[j])}
            for key, a, b, j in zip(probes, prob, tok, picks)
        }

    # Existing candidates reconstructed with the original train IDs, never scored on the test IDs.
    validation_prompts = [prompts[i] for i in va]
    for kind in ("MiniLM", "Hybrid"):
        bb = train_bundle(kind, prompts, tr, y, tokens, semantic)
        pv, tv = predict(bb, features(bb, validation_prompts, semantic[va]))
        result[kind] = evaluate_trials(y, tokens, seconds, va, pv, tv, bb["scale"], report["target"])
        probe_predictions(kind, bb, features(bb, probe_text, probe_semantic), result[kind]["selected"]["policy"])
        print("Reconstructed " + kind, flush=True)

    lexical = TfidfVectorizer(ngram_range=(1, 2), max_features=24000, min_df=2, sublinear_tf=True)
    shortened = lexical.fit([statements[i] for i in tr]).transform(statements)
    cues = complexity(prompts)
    scaler = StandardScaler().fit(cues[tr])
    cue_matrix = csr_matrix(scaler.transform(cues) * .25)
    variants = {
        "statement_tfidf": shortened,
        "semantic_plus_complexity": hstack([csr_matrix(semantic), cue_matrix], format="csr"),
        "statement_hybrid": hstack([shortened, csr_matrix(semantic)], format="csr"),
        "statement_hybrid_plus_complexity": hstack([shortened, csr_matrix(semantic), cue_matrix], format="csr"),
    }
    probe_lexical = lexical.transform([description(p) for p in probe_text])
    probe_embed = csr_matrix(probe_semantic)
    probe_cues = csr_matrix(scaler.transform(complexity(probe_text)) * .25)
    probe_matrices = {
        "statement_tfidf": probe_lexical,
        "semantic_plus_complexity": hstack([probe_embed, probe_cues], format="csr"),
        "statement_hybrid": hstack([probe_lexical, probe_embed], format="csr"),
        "statement_hybrid_plus_complexity": hstack([probe_lexical, probe_embed, probe_cues], format="csr"),
    }
    for name, x in variants.items():
        fit = {"classifiers": [LogisticRegression(C=2, max_iter=500).fit(x[tr], y[tr, j]) for j in range(3)],
               "regressors": [Ridge(alpha=12, solver="lsqr").fit(x[tr], tokens[tr, j]) for j in range(3)]}
        pv, tv = predict(fit, x[va])
        result[name] = evaluate_trials(y, tokens, seconds, va, pv, tv, bundle["scale"], report["target"])
        probe_predictions(name, fit, probe_matrices[name], result[name]["selected"]["policy"])
        print("Validated " + name, flush=True)
    report_out["validation_feature_ablation"] = result
    report_out["complexity_probe_features"] = dict(zip(probes, complexity(probe_text).tolist()))
    report_out["complexity_feature_names"] = ["largest_log10_upper_bound", "log_bound_count", "large_bounds",
                                                "update", "query_or_operation", "range", "extremum", "dynamic",
                                                "graph_or_tree", "complexity_expression", "update_query_range"]
    destination = Path(__file__).resolve().with_name("audit_results.json")
    destination.write_text(json.dumps(report_out, indent=2, allow_nan=False))
    print(f"Saved {destination}", flush=True)


if __name__ == "__main__":
    main()


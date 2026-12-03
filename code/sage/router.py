"""Prompt-only feature extraction, prediction and routing policies."""
import re
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix, hstack

MODELS = ("Qwen2.5-Coder 3B", "Qwen2.5-Coder 7B", "Qwen2.5-Coder 14B")
PARAMETERS = np.array([3, 7, 14])
ENCODER = "sentence-transformers/all-MiniLM-L6-v2"


def load_encoder():
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(2)
    return SentenceTransformer(ENCODER, device="cpu", local_files_only=True)


def description(prompt):
    return re.split(r"(?im)^\s*(?:your function must satisfy|(?:sample |example )?(?:input|output)\s*(?:[:\n]|$)|examples?\s*:)", prompt, maxsplit=1)[0] or prompt


def structure(prompts):
    return np.log1p([
        [len(p), len(description(p)), len(p.split()), p.count("\n"),
         p.lower().count("assert "), len(re.findall(r"\d+", p)),
         sum(p.count(c) for c in "[]{}()"), p.count("`"),
         len(re.findall(r"\b(?:input|output|constraints|example)\b", p.lower()))]
        for p in prompts
    ])


def features(bundle, prompts, embeddings=None):
    lexical = bundle["vectorizer"]
    scaler = bundle["scaler"]
    parts = []
    if lexical is not None:
        parts.append(lexical.transform(prompts))
    if scaler is not None:
        parts.append(csr_matrix(scaler.transform(structure(prompts)) * .25))
    if embeddings is not None:
        parts.append(csr_matrix(embeddings))
    return hstack(parts, format="csr")


def predict(bundle, matrix):
    p = np.column_stack([model.predict_proba(matrix)[:, 1] for model in bundle["classifiers"]])
    tokens = np.maximum(1, np.column_stack([model.predict(matrix) for model in bundle["regressors"]]))
    return p, tokens


def select(p, tokens, policy, scale):
    kind, value = policy
    cost = tokens * PARAMETERS
    if kind == "penalty":
        return (p - value * cost / scale).argmax(axis=1)
    if kind == "tolerance":
        acceptable = p >= p.max(axis=1, keepdims=True) - value
    else:
        acceptable = (p >= value) | (p == p.max(axis=1, keepdims=True))
    return np.where(acceptable, cost, np.inf).argmin(axis=1)


def route(bundle, prompt, encoder=None, embedding=None):
    start = perf_counter()
    if encoder is not None and embedding is None:
        embedding = encoder.encode([description(prompt)], normalize_embeddings=True)
    p, tokens = predict(bundle, features(bundle, [prompt], embedding))
    chosen = int(select(p, tokens, bundle["policy"], bundle["scale"])[0])
    workload = tokens[0] * PARAMETERS
    p = p[0]
    kind, value = bundle["policy"]
    rationale = {
        "penalty": f"Highest score after applying the workload penalty (lambda {value:g}).",
        "tolerance": f"Lowest predicted workload among models within {100 * value:g} points of the highest predicted success.",
        "confidence": f"Lowest predicted workload among models meeting {value:.0%} predicted success, with the highest-probability model always eligible.",
    }[kind]
    score_margin = None
    if kind == "penalty":
        scores = p - value * workload / bundle["scale"]
        winner, runner_up = np.sort(scores)[-2:][::-1]
        score_margin = float(winner - runner_up)
    return {
        "selected": MODELS[chosen], "rationale": rationale,
        "highest_predicted_success_model": MODELS[int(p.argmax())],
        "policy_score_margin": score_margin,
        "models": [
            {"model": model, "probability": float(p[i]), "tokens": float(tokens[0, i]), "compute": float(workload[i])}
            for i, model in enumerate(MODELS)
        ],
        "compute_savings": float(1 - workload[chosen] / workload[2]),
        "token_savings": float(1 - tokens[0, chosen] / tokens[0, 2]),
        "low_confidence": bool(p[chosen] < .5),
        "router_ms": (perf_counter() - start) * 1000,
    }


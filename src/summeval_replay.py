"""Replay of Table 2 (arXiv 2301.13848 v1) and the interval test of the instruction-tuning claim."""
import hashlib
import json
import os
import re

import numpy as np

DATA_SHA256 = "5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c"
DEFAULT_DATA = os.path.normpath(os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "cache", "repos", "benchmark_llm_summarization",
    "likert_evaluation_results.json"))
ASPECTS = ("faithfulness", "coherence", "relevance")

# Release model name -> Table 2 row label.
ROWS = {
    "openai_ada (0 shot)": "0-shot GPT-3 (350M)",
    "openai_curie (0 shot)": "0-shot GPT-3 (6.7B)",
    "openai_davinci (0 shot)": "0-shot GPT-3 (175B)",
    "openai_text-ada-001 (0 shot)": "0-shot Ada Instruct v1",
    "openai_text-curie-001 (0 shot)": "0-shot Curie Instruct v1",
    "openai_text-davinci-002 (0 shot)": "0-shot Davinci Instruct v2",
    "anthropic_stanford-online-all-v4-s3": "5-shot Anthropic-LM (52B)",
    "cohere_xlarge-20220609": "5-shot Cohere XL (52.4B)",
    "together_glm": "5-shot GLM (130B)",
    "together_opt-175b": "5-shot OPT (175B)",
    "openai_ada": "5-shot GPT-3 (350M)",
    "openai_curie": "5-shot GPT-3 (6.7B)",
    "openai_davinci": "5-shot GPT-3 (175B)",
    "openai_text-ada-001": "5-shot Ada Instruct v1",
    "openai_text-curie-001": "5-shot Curie Instruct v1",
    "openai_text-davinci-002": "5-shot Davinci Instruct v2",
    "brio": "Brio",
    "pegasus": "Pegasus",
    "reference": "Existing references",
}

# Table 2, tables/table1.tex of the arXiv source: (faithfulness, coherence, relevance).
REPORTED = {
    "cnndm": {
        "openai_ada (0 shot)": (0.29, 1.92, 1.84), "openai_curie (0 shot)": (0.29, 1.77, 1.93),
        "openai_davinci (0 shot)": (0.76, 2.65, 3.50), "openai_text-ada-001 (0 shot)": (0.88, 4.02, 4.26),
        "openai_text-curie-001 (0 shot)": (0.97, 4.24, 4.59), "openai_text-davinci-002 (0 shot)": (0.99, 4.15, 4.60),
        "anthropic_stanford-online-all-v4-s3": (0.94, 3.88, 4.33), "cohere_xlarge-20220609": (0.99, 3.42, 4.48),
        "together_glm": (0.94, 3.69, 4.24), "together_opt-175b": (0.96, 3.64, 4.33),
        "openai_ada": (0.86, 3.73, 3.85), "openai_curie": (0.97, 3.87, 4.17), "openai_davinci": (0.99, 3.95, 4.34),
        "openai_text-ada-001": (0.84, 3.84, 4.07), "openai_text-curie-001": (0.96, 4.30, 4.43),
        "openai_text-davinci-002": (0.98, 4.13, 4.49), "brio": (0.94, 3.94, 4.40), "pegasus": (0.97, 3.93, 4.38),
        "reference": (0.84, 3.20, 3.94),
    },
}

SIZES = ("350M", "6.7B", "175B")
PLAIN_0SHOT = {"350M": "openai_ada (0 shot)", "6.7B": "openai_curie (0 shot)", "175B": "openai_davinci (0 shot)"}
INSTRUCT_0SHOT = {"350M": "openai_text-ada-001 (0 shot)", "6.7B": "openai_text-curie-001 (0 shot)",
                  "175B": "openai_text-davinci-002 (0 shot)"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path=DEFAULT_DATA, check_hash=True):
    if check_hash and sha256_file(path) != DATA_SHA256:
        raise ValueError(f"input hash mismatch for {path}")
    with open(path) as f:
        return json.load(f)


def article_key(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def setting_means(rows, dataset):
    out = {}
    for model in sorted({r["model"] for r in rows if r["dataset"] == dataset}):
        sub = [r for r in rows if r["dataset"] == dataset and r["model"] == model]
        counts = {}
        for r in sub:
            counts[article_key(r["article"])] = counts.get(article_key(r["article"]), 0) + 1
        if set(counts.values()) != {3}:
            raise ValueError(f"{dataset}/{model}: not exactly 3 ratings per article")
        out[model] = tuple(float(np.mean([r[a] for r in sub])) for a in ASPECTS)
    return out


def compare_reported(means, reported, tol=0.005 + 1e-9):
    cells = []
    for model, rep in reported.items():
        for aspect, ours, theirs in zip(ASPECTS, means[model], rep):
            cells.append({"model": model, "row": ROWS[model], "aspect": aspect, "ours": ours,
                          "reported": theirs, "abs_diff": abs(ours - theirs), "match": abs(ours - theirs) <= tol})
    return cells


def article_matrix(rows, dataset, models, aspect="relevance"):
    """Per-article annotator-mean scores: returns (sorted article keys, {model: array})."""
    per = {m: {} for m in models}
    for r in rows:
        if r["dataset"] == dataset and r["model"] in per:
            per[r["model"]].setdefault(article_key(r["article"]), []).append(r[aspect])
    keys = sorted(set.intersection(*(set(v) for v in per.values())))
    return keys, {m: np.array([np.mean(per[m][k]) for k in keys]) for m in models}


def contrast_d(scores, idx=None):
    """D = min over sizes of (instruct minus plain) minus max absolute gap between instruct sizes."""
    pick = (lambda a: a) if idx is None else (lambda a: a[idx])
    inst = {s: pick(scores[INSTRUCT_0SHOT[s]]).mean() for s in SIZES}
    gaps = {s: inst[s] - pick(scores[PLAIN_0SHOT[s]]).mean() for s in SIZES}
    size_gap = max(abs(inst[a] - inst[b]) for i, a in enumerate(SIZES) for b in SIZES[i + 1:])
    return min(gaps.values()) - size_gap, gaps, size_gap


def bootstrap(scores, n_articles, b=10000, seed=47):
    rng = np.random.default_rng(seed)
    d_vals, gap_vals, size_vals = np.empty(b), {s: np.empty(b) for s in SIZES}, np.empty(b)
    for i in range(b):
        idx = rng.integers(0, n_articles, n_articles)
        d, gaps, size_gap = contrast_d(scores, idx)
        d_vals[i], size_vals[i] = d, size_gap
        for s in SIZES:
            gap_vals[s][i] = gaps[s]
    ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    return {"D": ci(d_vals), "gaps": {s: ci(gap_vals[s]) for s in SIZES}, "size_gap": ci(size_vals),
            "B": b, "seed": seed}


_SENT = re.compile(r"[.!?][\"')\]]*(?=\s+[A-Z\"'(]|\s*$)")


def sentence_count(text):
    text = text.strip()
    return max(1, len(_SENT.findall(text))) if text else 0


def first_n_articles(keys, n):
    """Cohort rule: articles ordered by sha256 of their text, first n."""
    return sorted(keys)[:n]

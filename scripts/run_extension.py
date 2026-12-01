"""Sealed extension: interval test of the instruction-tuning claim on XSUM zero-shot. Refuses to run unsealed."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "..", "..", "toolkit")]

import numpy as np  # noqa: E402
from prt import integrity  # noqa: E402
import summeval_replay as sr  # noqa: E402

COHORT_N = 100  # fixed in PROTOCOL.md, Evaluation cohort


def main(out_dir=os.path.join(PKG, "results", "extension")):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("no seal: results/freeze.json missing")
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal broken: {changed}")
    if os.path.exists(os.path.join(out_dir, "result.json")):
        sys.exit("results/extension/result.json exists; write an AMENDMENT and a new run directory")

    rows = sr.load()
    models = list(sr.PLAIN_0SHOT.values()) + list(sr.INSTRUCT_0SHOT.values())
    keys, scores = sr.article_matrix(rows, "xsum", models)
    keep = set(sr.first_n_articles(keys, COHORT_N))
    idx = np.array([i for i, k in enumerate(keys) if k in keep])
    scores = {m: v[idx] for m, v in scores.items()}
    d, gaps, size_gap = sr.contrast_d(scores)
    boot = sr.bootstrap(scores, len(idx))
    nonzero = {s: int(np.sum(scores[sr.INSTRUCT_0SHOT[s]] != scores[sr.PLAIN_0SHOT[s]])) for s in sr.SIZES}
    verdict = "supported" if boot["D"][0] > 0 else "size-matters" if boot["D"][1] < 0 else "inconclusive"
    if min(nonzero.values()) < 20:
        verdict = "inconclusive (nonzero-difference floor of 20 articles not met)"

    rng = np.random.default_rng(47)
    pairs = {}
    for i, a in enumerate(sr.SIZES):
        for b in sr.SIZES[i + 1:]:
            diff = scores[sr.INSTRUCT_0SHOT[b]] - scores[sr.INSTRUCT_0SHOT[a]]
            draws = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(10000)]
            lo, hi = float(np.percentile(draws, 5)), float(np.percentile(draws, 95))
            pairs[f"{b}-{a}"] = {"mean": float(diff.mean()), "ci90": [lo, hi], "equivalent_0.30": -0.30 < lo and hi < 0.30}

    summaries = {}
    for r in rows:
        if r["dataset"] == "xsum" and r["model"] in models:
            summaries[(r["model"], sr.article_key(r["article"]))] = r["summary"]
    single = {m: float(np.mean([sr.sentence_count(summaries[(m, k)]) == 1 for k in sorted(keep)])) for m in models}
    mech = {}
    kept_keys = [k for k in keys if k in keep]
    for s in sr.SIZES:
        mask = np.array([sr.sentence_count(summaries[(sr.PLAIN_0SHOT[s], k)]) == 1 for k in kept_keys])
        diff = scores[sr.INSTRUCT_0SHOT[s]] - scores[sr.PLAIN_0SHOT[s]]
        mech[s] = {"n_plain_single": int(mask.sum()), "gap_all": float(diff.mean()),
                   "gap_plain_single": float(diff[mask].mean()) if mask.any() else None,
                   "gap_plain_multi": float(diff[~mask].mean()) if (~mask).any() else None}

    result = {"dataset": "xsum", "n_articles": int(len(idx)), "D": d, "gaps": gaps, "size_gap": size_gap,
              "bootstrap": boot, "verdict": verdict, "nonzero_articles": nonzero,
              "instruct_size_pairs": pairs, "single_sentence_rate": single, "mechanism": mech}
    with integrity.open_new(os.path.join(out_dir, "result.json")) as f:
        json.dump(result, f, indent=1, default=float)
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                              {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": "done", "verdict": verdict})
    print(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()

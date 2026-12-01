"""Extension runner under AMENDMENT-1.md: the sealed analysis, with missing summaries read as empty outputs."""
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
OUT_DIR = os.path.join(PKG, "results", "extension-a1")


def summary_text(value):
    # The release stores 24 of 600 XSUM zero-shot plain-model summaries as NaN; AMENDMENT-1 reads them as empty output.
    return value if isinstance(value, str) else ""


def main(out_dir=OUT_DIR):
    for seal in ("results/freeze.json", "results/freeze-a1.json"):
        if not os.path.exists(os.path.join(PKG, seal)):
            sys.exit(f"no seal: {seal} missing")
        changed = integrity.check_seal(PKG, seal)
        if changed:
            sys.exit(f"seal broken ({seal}): {changed}")
    if os.path.exists(os.path.join(out_dir, "result.json")):
        sys.exit("results/extension-a1/result.json exists; write a new AMENDMENT and a new run directory")

    rows = sr.load()
    models = list(sr.PLAIN_0SHOT.values()) + list(sr.INSTRUCT_0SHOT.values())
    for m in models:
        counts = {}
        for r in rows:
            if r["dataset"] == "xsum" and r["model"] == m:
                counts[sr.article_key(r["article"])] = counts.get(sr.article_key(r["article"]), 0) + 1
        if set(counts.values()) != {3}:
            sys.exit(f"xsum/{m}: not exactly 3 ratings per article")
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

    summaries, missing = {}, {m: 0 for m in models}
    for r in rows:
        if r["dataset"] == "xsum" and r["model"] in models:
            k = sr.article_key(r["article"])
            if k in keep and not isinstance(r["summary"], str):
                missing[r["model"]] += 1
            summaries[(r["model"], k)] = summary_text(r["summary"])
    count = {m: {k: sr.sentence_count(summaries[(m, k)]) for k in keep} for m in models}
    single = {m: float(np.mean([count[m][k] == 1 for k in sorted(keep)])) for m in models}
    empty = {m: int(sum(count[m][k] == 0 for k in keep)) for m in models}
    mech = {}
    kept_keys = [k for k in keys if k in keep]
    for s in sr.SIZES:
        c = np.array([count[sr.PLAIN_0SHOT[s]][k] for k in kept_keys])
        diff = scores[sr.INSTRUCT_0SHOT[s]] - scores[sr.PLAIN_0SHOT[s]]
        groups = {"single": c == 1, "multi": c >= 2, "empty": c == 0}
        mech[s] = {"gap_all": float(diff.mean())}
        for name, mask in groups.items():
            mech[s][f"n_plain_{name}"] = int(mask.sum())
            mech[s][f"gap_plain_{name}"] = float(diff[mask].mean()) if mask.any() else None
    smaller = sum(1 for s in sr.SIZES if mech[s]["gap_plain_single"] is not None
                  and mech[s]["gap_plain_multi"] is not None and mech[s]["gap_plain_single"] < mech[s]["gap_plain_multi"])

    result = {"amendment": "AMENDMENT-1.md", "dataset": "xsum", "n_articles": int(len(idx)), "D": d, "gaps": gaps,
              "size_gap": size_gap, "bootstrap": boot, "verdict": verdict, "nonzero_articles": nonzero,
              "instruct_size_pairs": pairs, "missing_summary_rows": missing, "empty_summary_articles": empty,
              "single_sentence_rate": single, "mechanism": mech,
              "mechanism_sizes_single_smaller_than_multi": smaller,
              "mechanism_supported": smaller >= 2}
    with integrity.open_new(os.path.join(out_dir, "result.json")) as f:
        json.dump(result, f, indent=1, default=float)
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                              {"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": "done", "verdict": verdict})
    print(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()

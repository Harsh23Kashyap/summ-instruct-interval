"""Independent validator for results/extension-a1/result.json.

Recomputes every reported number from the raw release file using only PROTOCOL.md and AMENDMENT-1.md.
Does not import any module from src/ or scripts/. Writes results/extension-a1-validation.json.

Usage: python3 -B validate/validate_extension.py [--seeds]   (--seeds adds the seed 1 to 5 interval check)
"""
import copy
import hashlib
import json
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "repos", "benchmark_llm_summarization",
                                     "likert_evaluation_results.json"))
DATA_SHA256 = "5f9936bb9c09877f758605a1767031d547db8edfd45ab1f93608a0fd6f56b56c"  # PROTOCOL.md, Data
RESULT = "results/extension-a1/result.json"
OUT = "results/extension-a1-validation.json"
SIZES = ["350M", "6.7B", "175B"]
PLAIN = {"350M": "openai_ada (0 shot)", "6.7B": "openai_curie (0 shot)", "175B": "openai_davinci (0 shot)"}
INST = {"350M": "openai_text-ada-001 (0 shot)", "6.7B": "openai_text-curie-001 (0 shot)",
        "175B": "openai_text-davinci-002 (0 shot)"}
MODELS = list(PLAIN.values()) + list(INST.values())
B, SEED, N = 10000, 47, 100
# PROTOCOL.md, Methods: sentence-final punctuation followed by whitespace and a capital letter (or end of text).
# Closing quotes or brackets after the punctuation are allowed; an opening quote or bracket may precede the capital.
SENT_END = re.compile(r"[.!?][\"')\]]*(?=\s+[\"'(]?[A-Z]|\s*$)")
EXACT = 1e-12


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def key(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sentences(text):
    text = text.strip() if isinstance(text, str) else ""
    return max(1, len(SENT_END.findall(text))) if text else 0


def matrix(rows):
    """Returns (cohort keys in sha256 order, {model: per-article annotator-mean relevance}, ratings counts)."""
    per = {m: {} for m in MODELS}
    for r in rows:
        if r["dataset"] == "xsum" and r["model"] in per:
            per[r["model"]].setdefault(key(r["article"]), []).append(float(r["relevance"]))
    common = sorted(set.intersection(*(set(v) for v in per.values())))[:N]
    counts = {m: sorted({len(per[m][k]) for k in per[m]}) for m in MODELS}
    return common, {m: np.array([sum(per[m][k]) / len(per[m][k]) for k in common]) for m in MODELS}, counts


def stats(sc, idx=None):
    g = (lambda a: a) if idx is None else (lambda a: a[idx])
    inst = {s: g(sc[INST[s]]).mean() for s in SIZES}
    gaps = {s: inst[s] - g(sc[PLAIN[s]]).mean() for s in SIZES}
    size_gap = max(abs(inst[a] - inst[b]) for a in SIZES for b in SIZES if a != b)
    return min(gaps.values()) - size_gap, gaps, size_gap


def boot(sc, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(sc[MODELS[0]])
    dv, sv, gv = np.empty(B), np.empty(B), {s: np.empty(B) for s in SIZES}
    for i in range(B):
        d, gaps, s = stats(sc, rng.integers(0, n, n))
        dv[i], sv[i] = d, s
        for k in SIZES:
            gv[k][i] = gaps[k]
    ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    return {"D": ci(dv), "gaps": {s: ci(gv[s]) for s in SIZES}, "size_gap": ci(sv)}


def pairs(sc):
    rng = np.random.default_rng(SEED)
    out = {}
    for i, a in enumerate(SIZES):
        for b in SIZES[i + 1:]:
            diff = sc[INST[b]] - sc[INST[a]]
            draws = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(B)]
            lo, hi = float(np.percentile(draws, 5)), float(np.percentile(draws, 95))
            out[f"{b}-{a}"] = {"mean": float(diff.mean()), "ci90": [lo, hi], "equivalent_0.30": -0.30 < lo and hi < 0.30}
    return out


def recompute(rows, with_boot=True):
    keys, sc, counts = matrix(rows)
    d, gaps, size_gap = stats(sc)
    rec = {"n_articles": len(keys), "D": d, "gaps": gaps, "size_gap": size_gap, "ratings_per_article": counts,
           "nonzero_articles": {s: int(np.sum(sc[INST[s]] != sc[PLAIN[s]])) for s in SIZES}}
    summ, missing = {}, {m: 0 for m in MODELS}
    keep = set(keys)
    for r in rows:
        if r["dataset"] == "xsum" and r["model"] in missing:
            k = key(r["article"])
            if k in keep:
                missing[r["model"]] += 0 if isinstance(r["summary"], str) else 1
                summ[(r["model"], k)] = r["summary"]
    cnt = {m: np.array([sentences(summ[(m, k)]) for k in keys]) for m in MODELS}
    rec["missing_summary_rows"] = missing
    rec["empty_summary_articles"] = {m: int((cnt[m] == 0).sum()) for m in MODELS}
    rec["single_sentence_rate"] = {m: float((cnt[m] == 1).mean()) for m in MODELS}
    mech = {}
    for s in SIZES:
        c, diff = cnt[PLAIN[s]], sc[INST[s]] - sc[PLAIN[s]]
        mech[s] = {"gap_all": float(diff.mean())}
        for name, mask in (("single", c == 1), ("multi", c >= 2), ("empty", c == 0)):
            mech[s][f"n_plain_{name}"] = int(mask.sum())
            mech[s][f"gap_plain_{name}"] = float(diff[mask].mean()) if mask.any() else None
    rec["mechanism"] = mech
    smaller = sum(1 for s in SIZES if mech[s]["gap_plain_single"] is not None and mech[s]["gap_plain_multi"] is not None
                  and mech[s]["gap_plain_single"] < mech[s]["gap_plain_multi"])
    rec["mechanism_sizes_single_smaller_than_multi"] = smaller
    rec["mechanism_supported"] = smaller >= 2
    if with_boot:
        rec["bootstrap"] = boot(sc)
        lo, hi = rec["bootstrap"]["D"]
        rec["verdict"] = "supported" if lo > 0 else "size-matters" if hi < 0 else "inconclusive"
        if min(rec["nonzero_articles"].values()) < 20:
            rec["verdict"] = "inconclusive (nonzero-difference floor of 20 articles not met)"
        rec["instruct_size_pairs"] = pairs(sc)
    return rec, keys, sc


def close(a, b, tol):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str):
        return a == b
    return abs(float(a) - float(b)) <= tol


def compare(result, rec):
    """Field-by-field checks of a reported result against the recomputation."""
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})
    add("cohort size is 100 articles", result.get("n_articles") == rec["n_articles"] == N,
        f"reported {result.get('n_articles')}, recomputed {rec['n_articles']}")
    add("exactly 3 ratings per article in all 6 settings", all(v == [3] for v in rec["ratings_per_article"].values()),
        json.dumps(rec["ratings_per_article"]))
    add("identity D = min(G_s) - S (reported values)",
        abs(result["D"] - (min(result["gaps"].values()) - result["size_gap"])) <= EXACT, "")
    add("identity G_s equals mechanism gap_all", all(abs(result["gaps"][s] - result["mechanism"][s]["gap_all"]) <= 1e-9
                                                   for s in SIZES), "")
    add("identity n_single + n_multi + n_empty = 100", all(
        sum(result["mechanism"][s][f"n_plain_{g}"] for g in ("single", "multi", "empty")) == N for s in SIZES), "")
    add("identity S equals the largest instruct pair |mean|",
        abs(result["size_gap"] - max(abs(p["mean"]) for p in result["instruct_size_pairs"].values())) <= 1e-9, "")
    for field in ("D", "gaps", "size_gap"):
        add(f"point {field} exact", close(result[field], rec[field], 1e-12),
            f"reported {result[field]}, recomputed {rec[field]}")
    for field in ("D", "gaps", "size_gap"):
        add(f"bootstrap {field} interval exact (B=10000, seed 47)", close(result["bootstrap"][field], rec["bootstrap"][field], 1e-12),
            f"reported {result['bootstrap'][field]}, recomputed {rec['bootstrap'][field]}")
    add("bootstrap B and seed", result["bootstrap"].get("B") == B and result["bootstrap"].get("seed") == SEED, "")
    add("D point inside its interval", result["bootstrap"]["D"][0] <= result["D"] <= result["bootstrap"]["D"][1], "")
    add("verdict follows the decision rule", result["verdict"] == rec["verdict"], f"recomputed {rec['verdict']}")
    add("nonzero-difference counts", result["nonzero_articles"] == rec["nonzero_articles"], json.dumps(rec["nonzero_articles"]))
    add("instruct size pairs (mean, 90% interval, equivalence)", close(result["instruct_size_pairs"], rec["instruct_size_pairs"], 1e-12), "")
    for field in ("missing_summary_rows", "empty_summary_articles"):
        add(f"count {field}", result[field] == rec[field], json.dumps(rec[field]))
    add("single-sentence rates (independent regex)", close(result["single_sentence_rate"], rec["single_sentence_rate"], 1e-12),
        json.dumps(rec["single_sentence_rate"]))
    add("mechanism split counts and gaps (independent regex)", close(result["mechanism"], rec["mechanism"], 1e-9), "")
    add("mechanism rule count and decision", result["mechanism_sizes_single_smaller_than_multi"] ==
        rec["mechanism_sizes_single_smaller_than_multi"] and result["mechanism_supported"] == rec["mechanism_supported"], "")
    return checks


def main():
    data_hash, res_path = sha(DATA), os.path.join(PKG, RESULT)
    with open(DATA) as f:
        rows = json.load(f)
    with open(res_path) as f:
        result = json.load(f)
    rec, keys, sc = recompute(rows)
    checks = [{"name": "input data sha256 matches PROTOCOL.md", "ok": data_hash == DATA_SHA256, "detail": data_hash}]
    checks += compare(result, rec)
    checks.append({"name": "cohort keys are the first 100 by sha256, ascending", "ok": keys == sorted(keys), "detail": ""})

    corr = []

    def rejected(bad_result, bad_rows=None):
        r2 = rec if bad_rows is None else recompute(bad_rows, with_boot=True)[0]
        return not all(c["ok"] for c in compare(bad_result, r2))

    # 1. reorder: per-article scores of one setting permuted against the others (breaks pairing).
    perm_rows = copy.deepcopy(rows)
    xs = [r for r in perm_rows if r["dataset"] == "xsum" and r["model"] == PLAIN["6.7B"]]
    arts = sorted({r["article"] for r in xs})
    shift = {a: arts[(i + 1) % len(arts)] for i, a in enumerate(arts)}
    for r in xs:
        r["article"] = shift[r["article"]]
    bad = copy.deepcopy(result)
    corr.append({"name": "reorder: plain 6.7B articles rotated by one against the others",
                 "rejected": rejected(bad, perm_rows)})
    bad = copy.deepcopy(result)
    bad["bootstrap"]["D"] = bad["bootstrap"]["D"][::-1]
    corr.append({"name": "reorder: D interval ends swapped in the result", "rejected": rejected(bad)})
    # 2. score change: one rating moved by 1 point in the raw data, result unchanged.
    sc_rows = copy.deepcopy(rows)
    r0 = next(r for r in sc_rows if r["dataset"] == "xsum" and r["model"] == INST["175B"])
    r0["relevance"] = str(int(float(r0["relevance"])) - 1 if float(r0["relevance"]) > 1 else 2)
    corr.append({"name": "score change: one raw relevance rating moved by 1", "rejected": rejected(copy.deepcopy(result), sc_rows)})
    bad = copy.deepcopy(result)
    bad["D"] += 0.01
    corr.append({"name": "score change: reported D raised by 0.01", "rejected": rejected(bad)})
    # 3. membership change: one cohort article dropped from the raw data.
    drop = keys[0]
    mem_rows = [r for r in rows if not (r["dataset"] == "xsum" and key(r["article"]) == drop)]
    corr.append({"name": "membership change: one cohort article removed", "rejected": rejected(copy.deepcopy(result), mem_rows)})
    bad = copy.deepcopy(result)
    bad["mechanism"]["175B"]["n_plain_single"] += 1
    bad["mechanism"]["175B"]["n_plain_multi"] -= 1
    corr.append({"name": "membership change: one article moved from multi to single (175B)", "rejected": rejected(bad)})
    # 4. label flip: plain and instruct labels swapped at 350M in the raw data; verdict flipped in the result.
    lf_rows = copy.deepcopy(rows)
    for r in lf_rows:
        if r["dataset"] == "xsum" and r["model"] in (PLAIN["350M"], INST["350M"]):
            r["model"] = INST["350M"] if r["model"] == PLAIN["350M"] else PLAIN["350M"]
    corr.append({"name": "label flip: plain and instruct 350M swapped in raw data", "rejected": rejected(copy.deepcopy(result), lf_rows)})
    bad = copy.deepcopy(result)
    bad["verdict"] = "inconclusive"
    corr.append({"name": "label flip: verdict changed to inconclusive", "rejected": rejected(bad)})

    seeds = {}
    if "--seeds" in sys.argv:
        for s in range(1, 6):
            b = boot(sc, seed=s)
            seeds[str(s)] = {"D": b["D"], "max_end_diff_vs_seed47": max(
                max(abs(x - y) for x, y in zip(b[f] if f != "gaps" else sum(b[f].values(), []),
                                               rec["bootstrap"][f] if f != "gaps" else sum(rec["bootstrap"][f].values(), [])))
                for f in ("D", "gaps", "size_gap"))}
        checks.append({"name": "seeds 1 to 5: every interval end within 0.03 of seed 47",
                       "ok": all(v["max_end_diff_vs_seed47"] <= 0.03 for v in seeds.values()),
                       "detail": json.dumps({k: round(v["max_end_diff_vs_seed47"], 4) for k, v in seeds.items()})})

    out = {"validator": "validate/validate_extension.py",
           "inputs": {RESULT: sha(res_path), "cache/repos/benchmark_llm_summarization/likert_evaluation_results.json": data_hash},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in corr),
           "checks": checks, "corruption_tests": corr,
           "recomputed": {"primary_endpoint": rec["D"], "primary_interval_95": rec["bootstrap"]["D"],
                          "gaps": rec["gaps"], "size_gap": rec["size_gap"], "verdict": rec["verdict"],
                          "seed_check": seeds}}
    with open(os.path.join(PKG, OUT), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_not_rejected": [t["name"] for t in corr if not t["rejected"]]}, indent=1))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

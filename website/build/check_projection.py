"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    from project_data import project_sizes
    res = json.load(open(os.path.join(PKG, "results", "extension-a1", "result.json")))
    expect = {"n_articles": res["n_articles"], "D": res["D"], "D_ci95": res["bootstrap"]["D"], "size_gap": res["size_gap"],
              "size_gap_ci95": res["bootstrap"]["size_gap"], "verdict": res["verdict"], "sizes": project_sizes(res),
              "pairs": [{"pair": k, "mean": v["mean"], "ci90": v["ci90"], "equivalent": v["equivalent_0.30"]} for k, v in res["instruct_size_pairs"].items()]}
    for key, value in expect.items():
        if data.get(key) != value:
            problems.append(f"{key} differs from results/extension-a1/result.json")
    # Every figure the page prints (3 decimals for Likert points, 2 for rates) must be a claims.json display value.
    shown = {v for c in claims.values() for v in c["display_values"]}
    def need(x, nd=3):
        s = f"{x:.{nd}f}"
        if s not in shown:
            problems.append(f"displayed value {s} not in claims.json display_values")
    for x in [data["D"], *data["D_ci95"], data["size_gap"], *data["size_gap_ci95"]]:
        need(x)
    for s in data["sizes"]:
        for x in [s["gain"], *s["gain_ci95"], s["gain_single"], s["gain_multi"]]:
            need(x)
        need(s["single_rate_plain"], 2); need(s["single_rate_instruct"], 2)
    for p in data["pairs"]:
        for x in [p["mean"], *p["ci90"]]:
            need(x)
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

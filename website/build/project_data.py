"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHARED = os.path.abspath(os.path.join(PKG, "..", ".."))
SIZES = {"350M": ("openai_ada (0 shot)", "openai_text-ada-001 (0 shot)"),
         "6.7B": ("openai_curie (0 shot)", "openai_text-curie-001 (0 shot)"),
         "175B": ("openai_davinci (0 shot)", "openai_text-davinci-002 (0 shot)")}


def resolve(rel):
    # The raw ratings live in the shared cache beside projects/, not inside the package.
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(SHARED, rel)


def project_sizes(res):
    out = []
    for size, (plain, instruct) in SIZES.items():
        m = res["mechanism"][size]
        out.append({"size": size, "gain": res["gaps"][size], "gain_ci95": res["bootstrap"]["gaps"][size],
                    "nonzero": res["nonzero_articles"][size], "empty_plain": res["empty_summary_articles"][plain],
                    "single_rate_plain": res["single_sentence_rate"][plain], "single_rate_instruct": res["single_sentence_rate"][instruct],
                    "n_single": m["n_plain_single"], "gain_single": m["gap_plain_single"],
                    "n_multi": m["n_plain_multi"], "gain_multi": m["gap_plain_multi"]})
    return out
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    res = json.load(open(os.path.join(PKG, "results", "extension-a1", "result.json")))
    data["n_articles"] = res["n_articles"]
    data["D"] = res["D"]
    data["D_ci95"] = res["bootstrap"]["D"]
    data["size_gap"] = res["size_gap"]
    data["size_gap_ci95"] = res["bootstrap"]["size_gap"]
    data["verdict"] = res["verdict"]
    data["sizes"] = project_sizes(res)
    data["pairs"] = [{"pair": k, "mean": v["mean"], "ci90": v["ci90"], "equivalent": v["equivalent_0.30"]} for k, v in res["instruct_size_pairs"].items()]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()

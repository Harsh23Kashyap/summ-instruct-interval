"""Check an exported size-comparison record against website/public/data.json. Exit 0 if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "public", "data.json")


def main(path):
    rec = json.load(open(path))
    data = json.load(open(DATA))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if rec.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    if rec.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in data.json")
    sizes = {s["size"]: s for s in data["sizes"]}
    sel, cmp_ = rec.get("selected"), rec.get("compare")
    if sel not in sizes or cmp_ not in sizes or sel == cmp_:
        problems.append("selected and compare must be two different sizes from data.json")
    else:
        if rec.get("selected_values") != sizes[sel]:
            problems.append("selected_values differ from data.json")
        if rec.get("compare_values") != sizes[cmp_]:
            problems.append("compare_values differ from data.json")
        pair = next((p for p in data["pairs"] if set(p["pair"].split("-")) == {sel, cmp_}), None)
        if rec.get("pair") != pair:
            problems.append("pair differs from data.json")
    for key in ("D", "D_ci95", "size_gap"):
        if rec.get(key) != data[key]:
            problems.append(f"{key} differs from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

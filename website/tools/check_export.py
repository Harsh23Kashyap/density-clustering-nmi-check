"""Accept an exported comparison only if its provenance and every value tie back to data.json and claims.json."""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    exp = json.load(open(path))
    data = json.load(open(os.path.join(SITE, "public", "data.json")))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    units = {u["seed"]: u for u in data["units"]}
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match public/data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    missing = [c for c in exp.get("claim_ids", []) if c not in claim_ids]
    if missing or not exp.get("claim_ids"):
        problems.append(f"claim ids missing from claims.json: {missing}")
    if exp.get("truncation") not in ("0.2", "0.1"):
        problems.append("truncation is not 0.2 or 0.1")
    for key in ("selected", "compared"):
        u = exp.get(key) or {}
        if units.get(u.get("seed")) != u:
            problems.append(f"{key} does not match data.json for seed {u.get('seed')}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

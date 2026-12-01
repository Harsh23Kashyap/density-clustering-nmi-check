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
    from project_data import units_from_results
    if data.get("units") != units_from_results():
        problems.append("units differ from results/primary unit files")
    agg = json.load(open(os.path.join(PKG, "results", "primary-amendment-1", "primary_result.json")))
    for key, src in (("primary", agg["primary"]), ("secondary", agg["secondary_delta_at_truncation_0.1"])):
        for k, v in data.get(key, {}).items():
            if src.get(k) != v:
                problems.append(f"{key}.{k} differs from the amended aggregate")
    shown = {v for c in claims.values() for v in c["display_values"]}
    for u in data.get("units", []):
        for k in ("nmi_density", "nmi_supercluster", "density_coverage_02", "density_coverage_01", "sc_coverage"):
            digits = 3 if k.startswith("nmi") else 4
            if f"{u[k]:.{digits}f}" not in shown:
                problems.append(f"seed {u['seed']} {k} is not a claims.json display value")
        for k in ("delta_02", "delta_01"):
            if f"{u[k]:.3f}" not in shown:
                problems.append(f"seed {u['seed']} {k} is not a claims.json display value")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    import hashlib
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

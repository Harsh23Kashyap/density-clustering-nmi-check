"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def units_from_results():
    out = []
    for seed in range(5):
        u = json.load(open(os.path.join(PKG, "results", "primary", f"unit_seed{seed}.json")))
        a, b = u["shipped_0.2"], u["paper_0.1"]
        out.append({"seed": seed, "nmi_density": round(a["nmi_density"], 3), "nmi_supercluster": round(a["nmi_supercluster"], 3),
                    "density_clusters": a["density_clusters"], "sc_clusters": a["sc_clusters"], "sc_radius": a["sc_radius"],
                    "density_coverage_02": round(a["density_coverage"], 4), "density_coverage_01": round(b["density_coverage"], 4),
                    "sc_coverage": round(a["sc_coverage"], 4), "delta_02": round(a["delta_nmi"], 3), "delta_01": round(b["delta_nmi"], 3)})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["units"] = units_from_results()
    agg = json.load(open(os.path.join(PKG, "results", "primary-amendment-1", "primary_result.json")))
    data["primary"] = {k: agg["primary"][k] for k in ("n", "mean", "ci95", "margin", "verdict")}
    data["secondary"] = {k: agg["secondary_delta_at_truncation_0.1"][k] for k in ("n", "mean", "ci95", "margin", "verdict")}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()

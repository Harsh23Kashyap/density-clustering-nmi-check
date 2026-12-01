"""Independent validator for the study-026 primary result.

Reads raw unit files, the amended aggregate, progress and receipts. Recomputes the
primary endpoint from PROTOCOL.md (paired mean delta NMI, 95% t interval, margin 0.05)
without importing any producer module. Runs planted corruptions and expects each to fail.

Usage: environment/.venv/bin/python -B validate/validate_primary.py [--out results/primary-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = [0, 1, 2, 3, 4]
MARGIN = 0.05
FLOOR = 0.025
N_POINTS = 60000
SIZE_FLOOR = 300
RADII = {20, 40, 80, 160, 320}
SC_COVERAGE_MIN = 0.95
UNIT_FILES = [f"results/primary/unit_seed{s}.json" for s in SEEDS]
AGG = "results/primary-amendment-1/primary_result.json"
TOL = 1e-12


def sha(path):
    with open(os.path.join(PKG, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    with open(os.path.join(PKG, path)) as f:
        return json.load(f)


def summarize(deltas):
    n = len(deltas)
    mean = sum(deltas) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in deltas) / (n - 1))
    hw = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    lo, hi = mean - hw, mean + hw
    if lo > -MARGIN and hi < MARGIN:
        verdict = "tie"
    elif lo > MARGIN:
        verdict = "density better"
    elif hi < -MARGIN:
        verdict = "supercluster better"
    else:
        verdict = "inconclusive"
    return {"n": n, "mean": mean, "sd": sd, "ci95": [lo, hi], "half_width": hw,
            "precision_floor_met": hw <= FLOOR, "margin": MARGIN, "verdict": verdict}


def close(a, b, tol=TOL):
    return abs(a - b) <= tol


def validate(units, agg, hashes, progress, receipts):
    """Return a list of (name, ok, detail). units: list of unit dicts in file order."""
    checks = []

    def chk(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # Hashes of the inputs the aggregate claims to have read.
    chk("aggregate input hashes match unit files",
        agg.get("inputs_sha256") == hashes, f"{len(hashes)} files")

    # Membership and splits.
    chk("unit seeds are 0 to 4 in order", [u.get("seed") for u in units] == SEEDS,
        str([u.get("seed") for u in units]))
    chk("all units on train split", all(u.get("split") == "train" for u in units))
    chk("seeds_planned and seeds_completed equal 0 to 4",
        agg.get("seeds_planned") == SEEDS and agg.get("seeds_completed") == SEEDS)
    chk("progress has 5 rows with return code 0, seeds 0 to 4",
        [p["seed"] for p in progress] == SEEDS and all(p["returncode"] == 0 for p in progress))
    chk("5 receipts with return code 0 and not timed out",
        len(receipts) == 5 and all(r["returncode"] == 0 and not r["timed_out"] for r in receipts))
    chk("receipt commands name matching seed and out file",
        all(r["cmd"][r["cmd"].index("--seed") + 1] == str(s) and r["cmd"][-1].endswith(f"unit_seed{s}.json")
            for r, s in zip(receipts, SEEDS)))

    # Per-unit identities.
    for u in units:
        s = u["seed"]
        for key in ("shipped_0.2", "paper_0.1"):
            m = u[key]
            chk(f"seed {s} {key}: delta equals nmi_density minus nmi_supercluster",
                close(m["delta_nmi"], m["nmi_density"] - m["nmi_supercluster"]))
            chk(f"seed {s} {key}: n_points 60000 and size floor 300 (0.5%)",
                m["n_points"] == N_POINTS and m["min_cluster_size"] == SIZE_FLOOR == round(0.005 * N_POINTS))
            chk(f"seed {s} {key}: NMI, ARI and coverage in [0, 1]",
                all(0 <= m[f] <= 1 for f in ("nmi_density", "nmi_supercluster", "density_coverage", "sc_coverage",
                                             "nmi_density_covered", "nmi_supercluster_covered"))
                and -1 <= m["ari_between_methods_on_both_covered"] <= 1)
            chk(f"seed {s} {key}: supercluster pair in grid and coverage >= 0.95",
                m["sc_radius"] in RADII and 0 <= m["sc_zoom"] <= 16 and m["sc_coverage"] >= SC_COVERAGE_MIN,
                f"radius {m['sc_radius']} zoom {m['sc_zoom']} coverage {m['sc_coverage']:.4f}")
        a, b = u["shipped_0.2"], u["paper_0.1"]
        chk(f"seed {s}: supercluster output identical across truncation settings",
            all(a[f] == b[f] for f in ("sc_clusters", "sc_zoom", "sc_radius", "sc_coverage", "nmi_supercluster")))

    # Per-unit summary rows in the aggregate match the unit files.
    rows = agg.get("per_unit", [])
    chk("aggregate per_unit rows match unit files", len(rows) == len(units) and all(
        r["seed"] == u["seed"]
        and close(r["delta_0.2"], u["shipped_0.2"]["delta_nmi"]) and close(r["delta_0.1"], u["paper_0.1"]["delta_nmi"])
        and r["density_clusters"] == u["shipped_0.2"]["density_clusters"]
        and r["sc_clusters"] == u["shipped_0.2"]["sc_clusters"]
        and r["sc_radius"] == u["shipped_0.2"]["sc_radius"] and r["sc_zoom"] == u["shipped_0.2"]["sc_zoom"]
        and close(r["density_coverage_0.2"], u["shipped_0.2"]["density_coverage"])
        and close(r["density_coverage_0.1"], u["paper_0.1"]["density_coverage"])
        and close(r["sc_coverage"], u["shipped_0.2"]["sc_coverage"])
        for r, u in zip(rows, units)))

    # Primary endpoint and secondary delta at 0.1.
    prim = summarize([u["shipped_0.2"]["delta_nmi"] for u in units])
    sec = summarize([u["paper_0.1"]["delta_nmi"] for u in units])
    for label, mine, theirs in (("primary", prim, agg.get("primary") or {}),
                                ("secondary truncation 0.1", sec, agg.get("secondary_delta_at_truncation_0.1") or {})):
        ok = (mine["n"] == theirs.get("n") and mine["verdict"] == theirs.get("verdict")
              and mine["precision_floor_met"] == theirs.get("precision_floor_met")
              and theirs.get("margin") == MARGIN
              and all(close(mine[k], theirs.get(k, float("nan")), 1e-9) for k in ("mean", "sd", "half_width"))
              and all(close(x, y, 1e-9) for x, y in zip(mine["ci95"], theirs.get("ci95", [None, None]))))
        chk(f"{label}: recomputed n, mean, SD, CI, half-width, floor and verdict match",
            ok, f"mean {mine['mean']:.4f} CI [{mine['ci95'][0]:.4f}, {mine['ci95'][1]:.4f}] {mine['verdict']}")

    # Mechanism check: coverage at 0.1 above coverage at 0.2 on every unit.
    rises = sum(u["paper_0.1"]["density_coverage"] > u["shipped_0.2"]["density_coverage"] for u in units)
    mech = agg.get("mechanism") or {}
    chk("mechanism: units and rises recomputed",
        mech.get("units") == len(units) and mech.get("units_where_coverage_rises") == rises
        and mech.get("holds") == (rises == len(units)), f"{rises} of {len(units)}")
    return checks, prim, sec, rises


def read_inputs():
    units = [load(p) for p in UNIT_FILES]
    agg = load(AGG)
    hashes = {p: sha(p) for p in UNIT_FILES}
    with open(os.path.join(PKG, "results/primary/progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    receipts = []
    for s in SEEDS:
        with gzip.open(os.path.join(PKG, f"results/primary/receipts/seed{s}.json.gz")) as f:
            receipts.append(json.load(f))
    return units, agg, hashes, progress, receipts


def corruptions(inputs):
    """Each planted corruption must make at least one check fail."""
    tests = []

    def plant(name, fn):
        data = copy.deepcopy(inputs)
        fn(*data)
        checks = validate(*data)[0]
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:3]})

    def reorder(units, agg, hashes, progress, receipts):
        units[0], units[1] = units[1], units[0]

    def reorder_rows(units, agg, hashes, progress, receipts):
        a, b = agg["per_unit"][0], agg["per_unit"][4]
        a["delta_0.2"], b["delta_0.2"] = b["delta_0.2"], a["delta_0.2"]

    def score_change(units, agg, hashes, progress, receipts):
        units[2]["shipped_0.2"]["nmi_density"] += 0.01

    def score_change_consistent(units, agg, hashes, progress, receipts):
        m = units[4]["shipped_0.2"]
        m["nmi_density"] += 0.03
        m["delta_nmi"] += 0.03

    def mean_change(units, agg, hashes, progress, receipts):
        agg["primary"]["mean"] += 0.001

    def membership_drop(units, agg, hashes, progress, receipts):
        del units[4]

    def membership_swap(units, agg, hashes, progress, receipts):
        units[3]["seed"] = 7

    def split_change(units, agg, hashes, progress, receipts):
        units[1]["split"] = "test"

    def hash_change(units, agg, hashes, progress, receipts):
        hashes[UNIT_FILES[0]] = "0" * 64

    def label_flip(units, agg, hashes, progress, receipts):
        agg["primary"]["verdict"] = "density better"

    def mechanism_flip(units, agg, hashes, progress, receipts):
        u = units[0]
        u["paper_0.1"]["density_coverage"], u["shipped_0.2"]["density_coverage"] = (
            u["shipped_0.2"]["density_coverage"], u["paper_0.1"]["density_coverage"])

    def floor_flip(units, agg, hashes, progress, receipts):
        agg["primary"]["precision_floor_met"] = False

    for name, fn in (("reorder two unit files", reorder), ("swap two per-unit deltas in the aggregate", reorder_rows),
                     ("change one NMI score", score_change), ("change one NMI and its delta together", score_change_consistent),
                     ("change the reported mean", mean_change), ("drop one unit", membership_drop),
                     ("replace a seed", membership_swap), ("change a split", split_change),
                     ("change an input hash", hash_change), ("flip the verdict label", label_flip),
                     ("flip coverage order on one unit", mechanism_flip), ("flip the precision floor flag", floor_flip)):
        try:
            plant(name, fn)
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as e:
            tests.append({"name": name, "rejected": True, "failed_checks": [f"raised {type(e).__name__}"]})
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/primary-validation.json")
    a = ap.parse_args()
    inputs = read_inputs()
    checks, prim, sec, rises = validate(*inputs)
    tests = corruptions(inputs)
    units = inputs[0]
    k = [u["shipped_0.2"]["density_clusters"] for u in units]
    sck = [u["shipped_0.2"]["sc_clusters"] for u in units]
    rec = {"validator": "validate/validate_primary.py",
           "inputs": {**inputs[2], AGG: sha(AGG), "results/primary/progress.jsonl": sha("results/primary/progress.jsonl"),
                      **{f"results/primary/receipts/seed{s}.json.gz": sha(f"results/primary/receipts/seed{s}.json.gz") for s in SEEDS}},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": prim["mean"], "primary": prim, "secondary_truncation_0.1": sec,
                          "per_unit_delta_0.2": [u["shipped_0.2"]["delta_nmi"] for u in units],
                          "mechanism_units_where_coverage_rises": rises, "units": len(units),
                          "density_clusters_K": k, "supercluster_clusters": sck,
                          "checks_passed": sum(c["ok"] for c in checks), "checks_total": len(checks)},
           "not_checked": "NMI itself is not recomputed from per-point labels: the sealed runner does not save per-point "
                          "cluster labels, so the validator recomputes everything downstream of the per-unit NMI values."}
    out = os.path.join(PKG, a.out)
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks": f"{rec['recomputed']['checks_passed']}/{len(checks)}",
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)}/{len(tests)}",
                      "mean": prim["mean"], "ci95": prim["ci95"], "verdict": prim["verdict"]}))


if __name__ == "__main__":
    main()

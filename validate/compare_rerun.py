"""Compare the clean rerun (results/rerun-clean/) with the first run (results/primary/).

PROTOCOL.md rerun tolerance: each unit's delta within 0.005 of the first run and the same verdict.
Also reports exact equality of every non-timing field. Does not import producer modules.
Writes results/rerun.json once (exclusive mode).
"""
import json
import math
import os

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = [0, 1, 2, 3, 4]
TIMING = {"umap_s", "density_ms", "sc_index_ms"}
DELTA_TOL = 0.005
MARGIN = 0.05


def load(p):
    with open(os.path.join(PKG, p)) as f:
        return json.load(f)


def verdict(deltas):
    n = len(deltas)
    m = sum(deltas) / n
    sd = math.sqrt(sum((d - m) ** 2 for d in deltas) / (n - 1))
    hw = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    lo, hi = m - hw, m + hw
    v = "tie" if (lo > -MARGIN and hi < MARGIN) else "density better" if lo > MARGIN else \
        "supercluster better" if hi < -MARGIN else "inconclusive"
    return {"mean": m, "ci95": [lo, hi], "verdict": v}


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, f"{prefix}{k}."))
        elif k not in TIMING:
            out[f"{prefix}{k}"] = v
    return out


def main():
    first = [load(f"results/primary/unit_seed{s}.json") for s in SEEDS]
    missing = [s for s in SEEDS if not os.path.exists(os.path.join(PKG, f"results/rerun-clean/unit_seed{s}.json"))]
    second = [load(f"results/rerun-clean/unit_seed{s}.json") for s in SEEDS if s not in missing]
    differences, exact_diffs, compared = [], [], set()
    for a, b in zip([u for u in first if u["seed"] not in missing], second):
        fa, fb = flat(a), flat(b)
        compared |= set(fa)
        for k in sorted(set(fa) | set(fb)):
            if fa.get(k) != fb.get(k):
                exact_diffs.append({"seed": a["seed"], "field": k, "first": fa.get(k), "rerun": fb.get(k)})
        for key in ("shipped_0.2", "paper_0.1"):
            gap = abs(a[key]["delta_nmi"] - b[key]["delta_nmi"])
            if gap > DELTA_TOL:
                differences.append({"seed": a["seed"], "field": f"{key}.delta_nmi", "gap": gap})
    v1 = verdict([u["shipped_0.2"]["delta_nmi"] for u in first])
    v2 = verdict([u["shipped_0.2"]["delta_nmi"] for u in second]) if len(second) >= 2 else None
    if missing:
        differences.append({"field": "units", "missing_in_rerun": missing})
    if v2 is None or v2["verdict"] != v1["verdict"]:
        differences.append({"field": "primary verdict", "first": v1["verdict"], "rerun": v2 and v2["verdict"]})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, node_modules from package-lock.json), "
                          "no new environment build; python -B, PYTHONDONTWRITEBYTECODE=1, fresh empty NUMBA_CACHE_DIR",
           "commands": ["cd <toolkit> && python3 -m prt heavy -- "
                        "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=/tmp/s026-numba "
                        "environment/.venv/bin/python -B -c \"runpy.run_path('scripts/run_primary.py')['main']"
                        "('results/rerun-clean')\" (absolute paths in results/rerun_clean.log)",
                        "environment/.venv/bin/python -B validate/compare_rerun.py"],
           "compared": sorted(compared),
           "excluded_fields": sorted(TIMING),
           "tolerances": {"delta_nmi per unit, both truncation settings": DELTA_TOL, "primary verdict": "exact"},
           "matched": not differences,
           "differences": differences,
           "exact_field_differences_outside_tolerance_rule": exact_diffs,
           "first_primary": v1, "rerun_primary": v2,
           "units_compared": len(second), "units_planned": len(SEEDS)}
    with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "units": f"{len(second)}/{len(SEEDS)}",
                      "exact_field_diffs": len(exact_diffs), "differences": differences}))


if __name__ == "__main__":
    main()

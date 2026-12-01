"""Baseline fidelity check on the development slice (seed 100 projection). Writes results/baseline/ once."""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pipeline as P  # noqa: E402

OUT = os.path.join(P.PKG, "results", "baseline")


def main():
    os.makedirs(OUT, exist_ok=False)
    u = np.load(os.path.join(P.PKG, "results", "dev", "proj_seed100.npy"))
    small = u[np.random.default_rng(0).choice(len(u), 2500, replace=False)]
    dens_small = P.density_map(small, P.BANDWIDTH_PX)
    dens_large = P.density_map(u, P.BANDWIDTH_PX)
    dens_small.astype("<f4").tofile(os.path.join(OUT, "density_2500.f32"))
    dens_large.astype("<f4").tofile(os.path.join(OUT, "density_10000.f32"))
    small.astype("<f4").tofile(os.path.join(OUT, "xy_2500.f32"))
    u.astype("<f4").tofile(os.path.join(OUT, "xy_10000.f32"))
    script = os.path.join(P.PKG, "scripts", "time_baseline.mjs")
    res = {}
    for name in ("2500", "10000"):
        out = os.path.join(OUT, f"timing_density_{name}.json")
        subprocess.run(["node", script, os.path.join(OUT, f"density_{name}.f32"), str(P.GRID),
                        os.path.join(OUT, "xy_2500.f32"), os.path.join(OUT, "xy_10000.f32"), "5", out], check=True)
        with open(out) as f:
            res[name] = json.load(f)
    d_ratio = res["10000"]["density_median_ms"] / res["2500"]["density_median_ms"]
    sc = res["10000"]
    sc_ratio = sc["supercluster_large_median_ms"] / sc["supercluster_small_median_ms"]
    verdict = {
        "density_median_ms_2500": res["2500"]["density_median_ms"], "density_median_ms_10000": res["10000"]["density_median_ms"],
        "density_ratio": d_ratio, "ordering_a_holds": 0.67 <= d_ratio <= 1.5,
        "supercluster_load_median_ms_2500": sc["supercluster_small_median_ms"],
        "supercluster_load_median_ms_10000": sc["supercluster_large_median_ms"],
        "supercluster_ratio": sc_ratio, "ordering_b_holds": sc_ratio >= 2.0,
        "absolute_density_within_14_to_440_ms": 14 <= res["10000"]["density_median_ms"] <= 440,
    }
    for f in ("density_2500.f32", "density_10000.f32", "xy_2500.f32", "xy_10000.f32"):
        os.remove(os.path.join(OUT, f))
    with open(os.path.join(OUT, "verdict.json"), "x") as f:
        json.dump(verdict, f, indent=1)
    print(json.dumps(verdict))


if __name__ == "__main__":
    main()

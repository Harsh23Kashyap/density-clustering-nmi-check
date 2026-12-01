"""AMENDMENT-1: aggregate the kept unit files of results/primary/ into a new run directory.

The sealed runner finished all 5 units, then failed while writing primary_result.json because
analysis.decide returns a numpy bool for precision_floor_met. This script reads the unit files
unchanged, calls the sealed analysis.decide and analysis.mechanism_check unchanged, and converts
numpy scalars to Python types only when writing JSON.
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
sys.path.insert(0, os.path.join(PKG, "src"))
from prt import integrity  # noqa: E402

import analysis  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
SOURCE = os.path.join(PKG, "results", "primary")


def plain(o):
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(f"not serializable: {type(o).__name__}")


def main(out_dir=os.path.join(PKG, "results", "primary-amendment-1")):
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(out_dir, exist_ok=False)
    units, inputs = [], {}
    for seed in SEEDS:
        path = os.path.join(SOURCE, f"unit_seed{seed}.json")
        if not os.path.exists(path):
            continue
        inputs[os.path.relpath(path, PKG)] = integrity.sha256_file(path)
        with open(path) as f:
            units.append(json.load(f))
    deltas = [u["shipped_0.2"]["delta_nmi"] for u in units]
    result = {"amendment": "AMENDMENT-1.md", "inputs_sha256": inputs,
              "seeds_planned": SEEDS, "seeds_completed": [u["seed"] for u in units],
              "primary": analysis.decide(deltas) if len(deltas) >= 2 else None,
              "mechanism": analysis.mechanism_check([u["shipped_0.2"]["density_coverage"] for u in units],
                                                    [u["paper_0.1"]["density_coverage"] for u in units]),
              "secondary_delta_at_truncation_0.1": analysis.decide([u["paper_0.1"]["delta_nmi"] for u in units]) if len(units) >= 2 else None,
              "per_unit": [{"seed": u["seed"], "delta_0.2": u["shipped_0.2"]["delta_nmi"], "delta_0.1": u["paper_0.1"]["delta_nmi"],
                            "density_clusters": u["shipped_0.2"]["density_clusters"], "sc_clusters": u["shipped_0.2"]["sc_clusters"],
                            "sc_radius": u["shipped_0.2"]["sc_radius"], "sc_zoom": u["shipped_0.2"]["sc_zoom"],
                            "density_coverage_0.2": u["shipped_0.2"]["density_coverage"],
                            "density_coverage_0.1": u["paper_0.1"]["density_coverage"],
                            "sc_coverage": u["shipped_0.2"]["sc_coverage"], "umap_s": u["umap_s"]} for u in units]}
    with integrity.open_new(os.path.join(out_dir, "primary_result.json")) as f:
        json.dump(result, f, indent=1, default=plain)
    print(json.dumps(result, default=plain))


if __name__ == "__main__":
    main()

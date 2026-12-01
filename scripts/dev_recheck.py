"""Development recheck after the coverage floor was added to supercluster matching (saved dev projections only)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pipeline as P  # noqa: E402

_, y = P.load_fashion("test")
rows = []
for seed in (100, 101, 102, 103, 104):
    u = np.load(os.path.join(P.PKG, "results", "dev", f"proj_seed{seed}.npy"))
    r = {"seed": seed, "shipped_0.2": P.evaluate(u, y, {}),
         "paper_0.1": P.evaluate(u, y, {"density_upperbound_scaler": 0.1, "density_lowerbound_scaler": 0.1})}
    rows.append(r)
d = np.array([r["shipped_0.2"]["delta_nmi"] for r in rows])
cov = [(r["shipped_0.2"]["density_coverage"], r["paper_0.1"]["density_coverage"]) for r in rows]
summary = {"delta_nmi": d.tolist(), "mean": float(d.mean()), "sd": float(d.std(ddof=1)), "coverage_0.2_vs_0.1": cov,
           "sc_coverage": [r["shipped_0.2"]["sc_coverage"] for r in rows],
           "clusters_density_vs_sc": [(r["shipped_0.2"]["density_clusters"], r["shipped_0.2"]["sc_clusters"]) for r in rows]}
with open(os.path.join(P.PKG, "results", "dev", "dev_recheck.json"), "x") as f:
    json.dump({"rows": rows, "summary": summary}, f, indent=1)
print(json.dumps(summary))

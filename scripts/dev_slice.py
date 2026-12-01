"""Development slice, run before the seal: Fashion-MNIST test split (10,000 points), UMAP seeds 100 to 104.
Writes results/dev/ (refuses to overwrite). Feeds BASELINE_FIDELITY.md and the discriminating-power check."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pipeline as P  # noqa: E402

OUT = os.path.join(P.PKG, "results", "dev")
SEEDS = [100, 101, 102, 103, 104]
PAPER_DEFAULT = {"density_upperbound_scaler": 0.1, "density_lowerbound_scaler": 0.1}


def main():
    os.makedirs(OUT, exist_ok=False)
    x, y = P.load_fashion("test")
    prog = open(os.path.join(OUT, "progress.jsonl"), "x")
    rows = []
    for seed in SEEDS:
        t0 = time.time()
        u = P.to_unit(P.project(x, seed))
        np.save(os.path.join(OUT, f"proj_seed{seed}.npy"), u)
        shipped = P.evaluate(u, y, {})
        paper = P.evaluate(u, y, PAPER_DEFAULT)
        rng = np.random.default_rng(seed)
        sub = rng.choice(len(u), 2500, replace=False)
        small = P.evaluate(u[sub], y[sub], {})
        row = {"seed": seed, "shipped_0.2": shipped, "paper_0.1": paper, "subsample_2500_shipped": small,
               "umap_plus_eval_s": round(time.time() - t0, 1)}
        rows.append(row)
        prog.write(json.dumps({"seed": seed, "delta_nmi": shipped["delta_nmi"], "t": row["umap_plus_eval_s"]}) + "\n")
        prog.flush()
    with open(os.path.join(OUT, "dev_results.json"), "x") as f:
        json.dump(rows, f, indent=1)
    d = np.array([r["shipped_0.2"]["delta_nmi"] for r in rows])
    summary = {"n_units": len(d), "delta_nmi_mean": float(d.mean()), "delta_nmi_sd": float(d.std(ddof=1)),
               "coverage_0.2_mean": float(np.mean([r["shipped_0.2"]["density_coverage"] for r in rows])),
               "coverage_0.1_mean": float(np.mean([r["paper_0.1"]["density_coverage"] for r in rows]))}
    with open(os.path.join(OUT, "dev_summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()

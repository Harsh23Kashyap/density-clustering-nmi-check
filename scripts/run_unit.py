"""One evaluation unit: UMAP seed on the Fashion-MNIST train split, both truncation settings. Writes one JSON once."""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import pipeline as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    x, y = P.load_fashion("train")
    t0 = time.time()
    u = P.to_unit(P.project(x, a.seed))
    umap_s = time.time() - t0
    rec = {"seed": a.seed, "split": "train", "umap_s": umap_s,
           "shipped_0.2": P.evaluate(u, y, {}),
           "paper_0.1": P.evaluate(u, y, {"density_upperbound_scaler": 0.1, "density_lowerbound_scaler": 0.1})}
    with open(a.out, "x") as f:
        json.dump(rec, f, indent=1)


if __name__ == "__main__":
    main()

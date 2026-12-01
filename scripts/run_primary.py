"""Sealed primary run. Checks results/freeze.json, refuses to reuse results/primary/, one receipt per unit."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
sys.path.insert(0, os.path.join(PKG, "src"))
from prt import integrity  # noqa: E402

import analysis  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]


def main(out_dir=os.path.join(PKG, "results", "primary")):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(out_dir, exist_ok=False)
    os.makedirs(os.path.join(out_dir, "receipts"))
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    progress = os.path.join(out_dir, "progress.jsonl")
    units = []
    for seed in SEEDS:
        out = os.path.join(out_dir, f"unit_seed{seed}.json")
        rec = integrity.run_with_receipt([py, os.path.join(PKG, "scripts", "run_unit.py"), "--seed", str(seed), "--out", out],
                                         os.path.join(out_dir, "receipts", f"seed{seed}.json.gz"), cwd=PKG, timeout=3600)
        integrity.append_progress(progress, {"seed": seed, "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            continue
        with open(out) as f:
            units.append(json.load(f))
    deltas = [u["shipped_0.2"]["delta_nmi"] for u in units]
    result = {"seeds_planned": SEEDS, "seeds_completed": [u["seed"] for u in units],
              "primary": analysis.decide(deltas) if len(deltas) >= 2 else None,
              "mechanism": analysis.mechanism_check([u["shipped_0.2"]["density_coverage"] for u in units],
                                                    [u["paper_0.1"]["density_coverage"] for u in units])}
    with integrity.open_new(os.path.join(out_dir, "primary_result.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result))


if __name__ == "__main__":
    main()

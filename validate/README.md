# validate

- `validate_primary.py`: separately implemented validator. It imports scipy and no producer module, recomputes every downstream number from the 5 unit files and receipts, and runs 12 planted corruptions. Run with `--out "$(mktemp -d)/validation.json"` so the kept `results/primary-validation.json` is not touched (the script refuses to overwrite).
- `compare_rerun.py`: compares `results/rerun-clean/` with `results/primary/`, timing fields excluded, tolerance 0.005 per delta. It writes `results/rerun.json` once and refuses to overwrite it.

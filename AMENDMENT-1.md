# Amendment 1: aggregation step rerun from the kept unit files

Date: 2026-12-01. Sealed files are unchanged (`prt check-seal` reports no changes).

## What failed

The sealed run (`scripts/run_primary.py`, started 14:16:00+0530, finished 14:23:31+0530) completed all 5 of 5 units with return code 0, one receipt each in results/primary/receipts/. It then exited 1 while writing results/primary/primary_result.json: `TypeError: Object of type bool is not JSON serializable`. `analysis.decide` returns `precision_floor_met` as a numpy bool, which `json.dump` cannot write. The partial file and the traceback (results/primary_run.log) are kept as they are.

## Correction

- New script scripts/aggregate_amendment1.py. It checks the seal, reads the 5 unit files from results/primary/ unchanged (sha256 recorded in the output), calls the sealed `analysis.decide` and `analysis.mechanism_check` unchanged, and converts numpy scalars to Python types only at JSON write time.
- New run directory: results/primary-amendment-1/ (primary_result.json, progress.jsonl). Receipt: results/primary-amendment-1-receipt/aggregate.json.gz.
- No unit was rerun. UMAP, clustering and metrics are the first outputs of the sealed run.
- Added to the output, not in the sealed runner: per-unit summary rows and the delta at truncation 0.1 run through the same `decide`, both listed as secondary in PROTOCOL.md.

## Effect on the result

None on the values: the partial sealed file already holds n = 5, mean 0.0153, 95% CI [-0.0078, 0.0385], half-width 0.0232, before the write failed at `precision_floor_met`. The amended file gives the same numbers and verdict "tie".

# scripts

- `run_primary.py`: the sealed primary runner. 5 units (train split, seeds 0 to 4), one subprocess per unit, refuses to reuse an output folder.
- `run_unit.py`: one unit, both truncation settings (0.2 shipped, 0.1 from the paper text).
- `aggregate_amendment1.py`: AMENDMENT-1. Reads the unchanged unit files and writes `results/primary-amendment-1/primary_result.json` with the sealed analysis code.
- `dev_slice.py`, `dev_recheck.py`: development slice on the test split, seeds 100 to 104, before the seal.
- `baseline_fidelity.py`, `time_baseline.mjs`: baseline check on the development slice. Timings are context only.

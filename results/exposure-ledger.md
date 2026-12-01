# Exposure ledger

Every look at data before the seal. Evaluation data (Fashion-MNIST train split, 60,000 points, UMAP seeds 0 to 4) has not been projected, clustered or scored.

| Date | Data | Seeds | What was looked at | Decision it fed |
|---|---|---|---|---|
| 2026-12-01 | Synthetic Gaussian blobs (3,000 and 6,000 points) | rng 0 | Cluster counts, NMI, coverage | Pipeline smoke test |
| 2026-12-01 | Fashion-MNIST test split, 10,000 points | 99 | Cluster counts and NMI at bandwidth 10, 20, 30 px | Bandwidth fixed at 20 px |
| 2026-12-01 | Fashion-MNIST test split, 10,000 points | 100 to 104 | delta NMI, coverage, 0.1 vs 0.2 truncation, 2,500-point subsamples (results/dev/) | Found the count-only supercluster matching picked 10% coverage on seeds 100 and 103; added the 0.95 coverage floor |
| 2026-12-01 | Same saved projections | 100 to 104 | delta NMI after the coverage floor (results/dev/dev_recheck.json) | SD for the cohort size |
| 2026-12-01 | Seed 100 projection and a 2,500-point subsample | 100 | Timing (results/baseline/) | Baseline fidelity verdict |

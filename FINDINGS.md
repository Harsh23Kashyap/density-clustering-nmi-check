# Findings: density-map clustering against supercluster on Fashion-MNIST projections

Paper: "A Scalable Approach to Clustering Embedding Projections" (arXiv 2504.07285v2). The paper says the density method gives "similar quality" to supercluster, shown with one figure and no metric. We measured that claim on one public data set. The code is npm embedding-atlas 0.26.0 (MIT), and the control is supercluster 8.0.1.

## Primary result

- Setup: 5 UMAP projections of the Fashion-MNIST train split (60,000 images, seeds 0 to 4). Each projection is one unit. The protocol was locally frozen at 2026-12-01T14:14:42+0530, before any unit was projected.
- Endpoint: per unit, delta = NMI with the 10 class labels for density clusters minus NMI for supercluster. Unassigned points count as one shared noise group.
- Result (actual local execution, shipped truncation 0.2): mean delta 0.0153, SD 0.0187, 95% CI [-0.0078, 0.0385], n = 5 of 5 units. The whole interval lies inside the 0.05 equivalence margin, so the verdict is "tie". The half-width is 0.0232, which meets the 0.025 precision floor.
- Per-unit delta: 0.024, 0.021, 0.021, 0.028, -0.018 (seeds 0 to 4). The delta is positive on 4 of 5 units.

## Control beside it

- Density-method NMI ranged from 0.602 to 0.615 across 5 of 5 units, and supercluster NMI from 0.581 to 0.632.
- Supercluster had the same information about cluster count K. The search took the (radius, zoom) pair whose cluster count was closest to K, among pairs that cover at least 95% of points.
- Truncation 0.1, the value in the paper text: mean delta 0.0169, 95% CI [-0.0062, 0.0400], n = 5, also "tie".
- Mechanism check: lowering truncation from 0.2 to 0.1 raised density coverage on 5 of 5 units, ranging 0.992 to 0.995 at 0.2 and 0.9993 to 0.9996 at 0.1.

## Checks

- Separately implemented local validation: 56 of 56 checks passed, and 12 of 12 planted corruptions were rejected (results/primary-validation.json).
- Clean rerun: 5 of 5 units gave 0 differences in non-timing fields against the first run, and the verdict was "tie" both times (results/rerun.json).

## What failed

- Twice, the sealed runner finished all 5 units and then exited 1 while writing the aggregate file, because a numpy bool is not JSON serializable. That happened on the first run and again on the clean rerun. AMENDMENT-1.md records the fix: a new script reads the unchanged unit files and calls the sealed analysis code. No unit was rerun, and the numbers match the partial sealed file.
- On the development slice, count-only supercluster matching picked settings covering 10.5% and 11.4% of points. We added a 95% coverage floor before the seal (results/exposure-ledger.md).

## Limits

- Supercluster count matching was loose. K was 19 to 22, but the chosen supercluster settings gave 26 to 29 clusters on seeds 0 to 3 and 10 clusters on seed 4 (radius 80), all at zoom 0. Seed 4 is the only negative delta, and there the cluster counts differ most.
- This covers one data set, one bandwidth (20 px), one 1000 x 1000 grid and one size floor (0.5% of points). Our KDE is a histogram plus a Gaussian filter, not the paper's GPU KDE. The paper's own data sets (ACL Abstracts, UltraChat-200k, ImageNet-1k) were not used.
- Class labels are one reference for quality. A UMAP projection can split or merge classes for reasons that have nothing to do with either method.
- The runner saves no per-point cluster labels, so the validator recomputed everything from the per-unit NMI values, not from raw labels.
- Timings come from a shared machine and are context only. They are not a result.

## Unrun

- Novelty search for prior measurements of this comparison.
- Runs on the paper's data sets, at other bandwidths, and at 63K to 1.28M points.

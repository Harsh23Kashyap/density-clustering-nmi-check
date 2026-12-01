# Protocol: measured agreement of density-map clustering and supercluster with known classes

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). No evaluation unit has been projected or scored. Development work (Fashion-MNIST test split, seeds 99 to 104) is listed in results/exposure-ledger.md.

## Question

Does the density-map clustering of arXiv 2504.07285v2, as shipped in npm embedding-atlas 0.26.0, give clusters whose agreement with known classes matches supercluster's when both produce about the same number of clusters? The paper states "similar quality" from one image (Figure 3) with no metric.

## Hypothesis

On UMAP projections of the Fashion-MNIST train split, the paired difference in NMI with the 10 class labels, density clustering minus supercluster, lies within plus or minus 0.05 (equivalence). Mechanism: the density method leaves points under its truncation level unassigned, and unassigned points form one shared noise group in the NMI, so any gap should move with density-cluster coverage. Lowering the truncation scaler from 0.2 (shipped) to 0.1 (paper text) must raise coverage on every unit.

## Data

- Fashion-MNIST (MIT, Zalando SE), train split, 60,000 images and labels; sha256 values in FEASIBILITY.md. Read from professor-research/cache/datasets/fashion-mnist.
- Projection per unit: pixel values scaled to [0, 1], PCA to 50 dimensions (random_state = seed), UMAP 2D, cosine metric, random_state = seed, n_jobs 1, compatibility_layout True, umap-learn 0.6.0.
- Differences from the paper: different data (the paper uses ACL Abstracts, UltraChat-200k and ImageNet-1k); our KDE is a histogram plus Gaussian filter, not the paper's GPU KDE.

## Evaluation cohort

- Rule fixed now: 5 independent UMAP projections of the train split, seeds 0, 1, 2, 3, 4. The independent unit is one projection.
- Development slice used before the seal: test split (10,000 images), seeds 99 to 104. It is never pooled with the cohort.
- Size: the smallest n whose 95% t half-width clears the precision floor of 0.025 (half the margin) at a conservative SD of 0.02, which is 5 times the development SD of 0.0038 (5 units). Half-widths at SD 0.02: n = 4 gives 0.032, n = 5 gives 0.0248. At the development SD, n = 5 gives 0.0047.

## Methods

- Coordinates scaled to the unit square with a 5% margin (one scale for both axes), then a 1000 x 1000 grid.
- Density method: histogram of points per pixel, scipy gaussian_filter with sigma 20 px (fixed on development seed 99), then findClusters from the shipped WebAssembly with its wrapper defaults (truncation scalers 0.2, union threshold 10) through src/density_clusters.mjs. Each point gets the first cluster whose boundary polygon contains it, otherwise -1.
- Size floor: clusters with fewer than 0.5% of the points (300 of 60,000) are set to -1 for both methods. 0.005 is the density threshold default in the embedding-atlas viewer code.
- K is the number of density clusters left after the size floor.

## Control

Supercluster 8.0.1, the paper's own baseline, given the same coordinates and the same information about K. The search tries radius 20, 40, 80, 160 and 320 (extent 512) and every zoom from 0 to 16. Among (radius, zoom) pairs whose kept clusters cover at least 95% of points, it picks the pair whose cluster count is closest to K. The coverage floor was added after the development slice: count matching alone chose pairs covering 10.5% and 11.4% of points on seeds 100 and 103, so the comparison would have measured coverage rather than clustering.

## Primary endpoint

Per unit, delta = NMI(labels, density clusters) minus NMI(labels, supercluster clusters), with -1 as one shared noise group in both. Target: the 95% t interval of the mean delta over the 5 units lies inside (-0.05, 0.05).

## Analysis plan

- Independent unit: one UMAP projection (seed). Points within a projection are not independent units and are not resampled.
- Clustering of units: none beyond the seed; each seed is its own projection of the same 60,000 images.
- Minimum detectable effect and sample size: with n = 5 and SD 0.02 the half-width is 0.0248, so a mean delta of at least 0.075 in absolute value would put the interval outside the margin. The design can detect that size of gap. On development seeds 100 and 103 under the rejected matching rule, delta was 0.455 and 0.448, which this analysis labels "density better".
- Discordant-pair floor: not applicable (continuous paired difference, not paired binary outcomes).
- Equivalence margin for a tie: 0.05 NMI.
- Method: paired mean, 95% two-sided t interval with n - 1 degrees of freedom (src/analysis.py decide).
- Seeds: 0 to 4 for PCA and UMAP; no other randomness in the pipeline.
- Verdicts: tie (interval inside the margin), density better (lower bound above 0.05), supercluster better (upper bound below -0.05), inconclusive (interval crosses a bound or fewer than 2 units complete).
- Mechanism check: density coverage at truncation 0.1 is higher than at 0.2 on all 5 units. Reported as holds or fails; it does not change the primary verdict.

## Secondary measures

- Coverage of each method; NMI on covered points only; ARI between the two methods on points both cover; cluster counts; chosen supercluster radius and zoom.
- Delta at truncation 0.1 (paper text) next to delta at 0.2 (shipped).
- UMAP seconds per unit and density clustering milliseconds, reported as context only.

## Costs

UMAP on 60,000 points with n_jobs 1 is expected to take several minutes per seed (10,000 points took 30 to 56 s); not measured on the train split. Both methods and metrics take seconds per unit. Expected total under 45 minutes of CPU, run through `python3 -m prt heavy`. No GPU, no network, no paid service.

## Rerun tolerance

A clean rerun of the same seeds on this laptop must give each unit's delta within 0.005 of the first run and the same verdict. UMAP with a fixed random_state and n_jobs 1 is expected to be deterministic, but numba versions can change float order; a larger gap is reported, not hidden.

## Failure handling

- Runner refuses to start if results/freeze.json is missing or any sealed file changed, and refuses to reuse results/primary/ or overwrite any unit file.
- One gzip receipt per unit (results/primary/receipts/). A failed unit stays with its receipt and is reported; it is not rerun silently. If fewer than 5 units finish, the verdict uses the completed units and states the count; fewer than 2 is inconclusive.
- Any change to the protocol or code after the seal goes in AMENDMENT-1.md with a new run directory.

## Validation scope

- What this tests: agreement with Fashion-MNIST class labels for one data set, one bandwidth (20 px), one grid (1000 x 1000) and one size floor, against supercluster tuned to the same cluster count.
- What it does not test: the paper's data sets, its GPU KDE, other bandwidths, label quality from c-TF-IDF, runtime at 63K to 1.28M points, or high-dimensional cluster structure. Class labels are only one reference for "quality"; a UMAP projection can split or merge classes for reasons unrelated to either method.

## Unrun

- The primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_primary.py`
- Clean rerun for the rerun tolerance (after the primary run, into a new directory).
- Literature search for later work scoring this method (not searched at quick depth).

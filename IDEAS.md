# Ideas

## Candidates

1. Quantify "similar quality": score density clusters and supercluster clusters against Fashion-MNIST class labels (NMI) at a matched cluster count, over independent UMAP projections, and test equivalence within 0.05 NMI. Mechanism probe: truncation at 0.1 (paper text) versus 0.2 (shipped wrapper).
2. Subsample invariance: at a fixed grid and bandwidth, cluster a projection and random halves of it, and measure how much the partition changes (ARI between the full-set and subsample partitions) for each method. Tests the claim that output depends on the map, not on the point count.
3. Bandwidth sensitivity: sweep the KDE bandwidth and report cluster count and NMI as a curve, since the paper picks bandwidth by hand and the shipped app uses a fixed value.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (arXiv 2504.07285v2), whose Figure 3 makes the qualitative "similar quality" claim that candidate 1 would measure. Supercluster has no paper; its repository (https://github.com/mapbox/supercluster) is the baseline reference.

## Chosen hypothesis

Candidate 1.

- Hypothesis: on Fashion-MNIST UMAP projections, with supercluster tuned (radius and zoom) to the same cluster count as the shipped density clustering, the paired difference in NMI with the class labels, density minus supercluster, lies within plus or minus 0.05.
- Mechanism: the density method assigns a point to a cluster only when the point lies inside the truncated region of a density basin. Points under the truncation level fall outside every cluster, which lowers NMI when unassigned points form one shared noise group. Supercluster assigns every point that falls within a radius of a grid cluster, so its coverage is set by the radius and size floor rather than density.
- Mechanism check, with an outcome that differs from the primary: lowering the truncation scaler from 0.2 (shipped) to 0.1 (paper text) must raise density-cluster coverage on every unit. If coverage does not rise, the truncation mechanism does not explain any NMI gap.
- Outcomes told apart: tie (CI inside plus or minus 0.05), density better (CI above +0.05), supercluster better (CI below minus 0.05), inconclusive (CI crosses a bound).

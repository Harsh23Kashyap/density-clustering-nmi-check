# Substance

## What an expert learns

On 5 UMAP projections of Fashion-MNIST, the shipped density-map clustering in embedding-atlas 0.26.0 matches supercluster on NMI with class labels to within the 0.05 margin (mean difference 0.0153, 95% CI -0.0078 to 0.0385), which puts a number on the paper's "similar quality" claim for one data set.

## Strongest objection

The control was not matched tightly on cluster count. Density K was 19 to 22, but the chosen supercluster settings gave 26 to 29 clusters on 4 seeds and 10 on seed 4, all at zoom 0. NMI depends on cluster count, so part of the difference, including the only negative unit (seed 4), may come from the granularity gap and not from clustering quality. Only one data set with class labels was used.

## Auditor verdict

Accept. The primary number traces to the amended aggregate and the 5 unit files, a separate validator recomputed it (56 of 56 checks, 12 of 12 planted corruptions rejected), and a clean rerun matched on 5 of 5 units. The result is narrow: one data set, n = 5, and a control that was not matched on cluster count. The site, README and email all state those limits beside the number, so the package does not overclaim. Not thin enough to park; it is a modest, honest measurement of a claim the paper left unmeasured.

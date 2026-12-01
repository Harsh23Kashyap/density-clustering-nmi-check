# Claims

Every sentence and number planned for the site or the email, with its evidence label and source.

## C1

On 5 of 5 UMAP projections of the Fashion-MNIST train split, density-map clustering minus supercluster gave a mean NMI difference of 0.0153 (95% CI -0.0078 to 0.0385), inside the 0.05 equivalence margin: a tie.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/primary/mean, results/primary-amendment-1/primary_result.json#/primary/ci95, results/primary-amendment-1/primary_result.json#/primary/n, results/primary-amendment-1/primary_result.json#/primary/verdict
- Display values: 5, 0.0153, 95%, -0.0078, 0.0385, 0.05

## C2

The interval half-width was 0.0232, which meets the 0.025 precision floor.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/primary/half_width, PROTOCOL.md
- Display values: 0.0232, 0.025

## C3

Per-unit differences were 0.024, 0.021, 0.021, 0.028 and -0.018 for seeds 0 to 4; 4 of 5 were positive.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/per_unit
- Display values: 0.024, 0.021, 0.028, -0.018, 0, 4, 5

## C4

Density-method NMI ranged from 0.602 to 0.615 and supercluster NMI from 0.581 to 0.632 across 5 of 5 units.

- Label: actual local execution
- Evidence: results/primary/unit_seed0.json#/shipped_0.2/nmi_density, results/primary/unit_seed1.json#/shipped_0.2/nmi_density, results/primary/unit_seed2.json#/shipped_0.2/nmi_density, results/primary/unit_seed3.json#/shipped_0.2/nmi_density (and the other unit files)
- Display values: 0.602, 0.615, 0.581, 0.632, 5

## C5

At the paper's truncation of 0.1 the mean difference was 0.0169 (95% CI -0.0062 to 0.0400), also a tie.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/secondary_delta_at_truncation_0.1
- Display values: 0.1, 0.0169, 95%, -0.0062, 0.0400

## C6

Lowering truncation from 0.2 to 0.1 raised density coverage on 5 of 5 units, ranging 0.992 to 0.995 at 0.2 and 0.9993 to 0.9996 at 0.1.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/mechanism, results/primary-amendment-1/primary_result.json#/per_unit
- Display values: 0.2, 0.1, 5, 0.992, 0.995, 0.9993, 0.9996

## C7

A separate validator passed 56 of 56 checks and rejected 12 of 12 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/primary-validation.json
- Display values: 56, 12

## C8

A clean rerun of 5 of 5 units gave 0 differences in non-timing fields and the same tie verdict.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/differences
- Display values: 5, 0

## C9

The protocol was locally frozen at 2026-12-01T14:14:42+0530 before any evaluation unit was projected.

- Label: locally frozen
- Evidence: results/freeze.json
- Display values: 2026-12-01T14:14:42+0530

## C10

Supercluster count matching was loose: density K was 19 to 22, while chosen supercluster settings gave 26 to 29 clusters on seeds 0 to 3 and 10 on seed 4, the only negative difference.

- Label: actual local execution
- Evidence: results/primary-amendment-1/primary_result.json#/per_unit
- Display values: 19, 22, 26, 29, 0, 3, 10, 4

## C11

The sealed runner exited 1 after all 5 units on a numpy bool JSON write; the aggregate was rebuilt from the unchanged unit files under AMENDMENT-1.md with no unit rerun.

- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/primary_run.log, results/primary-amendment-1/primary_result.json
- Display values: 1, 5

## C12

Runs on the paper's own data sets (ACL Abstracts, UltraChat-200k, ImageNet-1k), other bandwidths and a novelty search are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 200k, 1k

## C13

Setup: Fashion-MNIST train split, 60,000 images, 10 classes, 1000 x 1000 grid, 20 px bandwidth, 0.5% size floor, embedding-atlas 0.26.0 against supercluster 8.0.1.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 60,000, 10, 1000, 20, 0.5%, 0.26.0, 8.0.1


## C14

Per-seed values on the train split (5 of 5 units): seed 0: density NMI 0.610, supercluster NMI 0.586, 20 density clusters against 27 supercluster clusters at radius 40, density coverage 0.9924 at 0.2 and 0.9996 at 0.1, supercluster coverage 0.9981, delta at 0.1 0.026; seed 1: density NMI 0.602, supercluster NMI 0.581, 22 density clusters against 27 supercluster clusters at radius 40, density coverage 0.9950 at 0.2 and 0.9996 at 0.1, supercluster coverage 0.9996, delta at 0.1 0.022; seed 2: density NMI 0.603, supercluster NMI 0.582, 22 density clusters against 29 supercluster clusters at radius 40, density coverage 0.9920 at 0.2 and 0.9993 at 0.1, supercluster coverage 0.9979, delta at 0.1 0.022; seed 3: density NMI 0.615, supercluster NMI 0.587, 19 density clusters against 26 supercluster clusters at radius 40, density coverage 0.9922 at 0.2 and 0.9994 at 0.1, supercluster coverage 0.9954, delta at 0.1 0.030; seed 4: density NMI 0.614, supercluster NMI 0.632, 19 density clusters against 10 supercluster clusters at radius 80, density coverage 0.9923 at 0.2 and 0.9994 at 0.1, supercluster coverage 1.0000, delta at 0.1 -0.016.

- Label: actual local execution
- Evidence: results/primary/unit_seed0.json, results/primary/unit_seed1.json, results/primary/unit_seed2.json, results/primary/unit_seed3.json, results/primary/unit_seed4.json
- Display values: 0.610, 0.586, 20, 27, 40, 0.9924, 0.9996, 0.9981, 0.026, 0.602, 0.581, 22, 0.9950, 0.022, 0.603, 0.582, 29, 0.9920, 0.9993, 0.9979, 0.615, 0.587, 19, 26, 0.9922, 0.9994, 0.9954, 0.030, 0.614, 0.632, 10, 80, 0.9923, 1.0000, -0.016

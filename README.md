# Density-map clustering against supercluster on Fashion-MNIST projections

This project checks one claim in "A Scalable Approach to Clustering Embedding Projections" (arXiv 2504.07285v2). The paper says its density-map clustering gives "similar quality" to supercluster, and shows a figure but no metric. We measured it on one public data set.

## Question

On 2D UMAP projections, does the density clustering shipped in npm embedding-atlas 0.26.0 (MIT) score within 0.05 NMI of supercluster 8.0.1 (ISC), with NMI taken against the true class labels?

## Finding

- Data: 5 UMAP projections of the Fashion-MNIST train split (60,000 images, seeds 0 to 4). One projection is one unit.
- Endpoint: per unit, delta = NMI of density clusters minus NMI of supercluster, both against the 10 class labels.
- Result (actual local execution): mean delta 0.0153, SD 0.0187, 95% CI [-0.0078, 0.0385], n = 5 of 5 units. The interval lies inside the 0.05 margin, so the verdict is "tie".
- Control beside it: density NMI 0.602 to 0.615 and supercluster NMI 0.581 to 0.632 across 5 of 5 units. Supercluster was given the density method's cluster count K and the (radius, zoom) pair closest to K among pairs that cover at least 95% of points.
- At truncation 0.1, the value in the paper text, mean delta 0.0169, 95% CI [-0.0062, 0.0400], n = 5, also "tie".

## What was reproduced, extended and built

- Reproduced: the shipped clustering code ran unmodified in Node 24 from the prebuilt WebAssembly in the npm package. The baseline check is in BASELINE_FIDELITY.md.
- Extended and measured: a frozen protocol (PROTOCOL.md, sealed before any unit ran) turned "similar quality" into a paired NMI test with an equivalence margin.
- Built: `website/` is a static page that shows each seed, both truncation settings and an export of any comparison, with a checker for the export.

## Limits

- Supercluster cluster counts matched K loosely: 26 to 29 clusters on seeds 0 to 3 and 10 on seed 4, against K of 19 to 22. Seed 4 is the only negative delta.
- One data set, one bandwidth (20 px), one 1000 x 1000 grid. Our KDE is a histogram plus a Gaussian filter, not the paper's GPU KDE. The paper's own data sets were not used.
- Class labels are one reference for quality. The validator starts from per-unit NMI values because the runner saves no per-point labels.
- The sealed runner exited 1 twice while writing the aggregate file (a numpy bool in JSON). AMENDMENT-1.md records the fix; no unit was rerun.

## Install and run

```
cd environment && uv sync --frozen && npm ci --ignore-scripts && cd ..
environment/.venv/bin/python -m pytest tests -q
environment/.venv/bin/python -B validate/validate_primary.py --out "$(mktemp -d)/validation.json"
```

The validator prints 56/56 checks and 12/12 planted corruptions rejected. The primary run is `environment/.venv/bin/python scripts/run_primary.py` (5 units, about 41 to 107 s of UMAP per unit on our laptop); the clean rerun and its comparison are described in HANDOFF.md. Fashion-MNIST setup is in environment/README.md.

Site: `cd website && npm ci && npm run build && npm run check && npm run preview` (serves on 127.0.0.1).

## Evidence labels

Primary result: actual local execution, locally frozen. Validator: separately implemented local validation. Rerun: clean rerun (5 of 5 units, 0 differences in non-timing fields). Site: locally QA checked (40 of 40 checks). Hosting: awaiting deployment. Novelty search and runs on other data sets: unrun.

## Licenses and credits

Our code is MIT (LICENSE). Dependencies and data are listed in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with AI assistance. This project is not affiliated with or endorsed by the paper's authors, Carnegie Mellon University or Apple.

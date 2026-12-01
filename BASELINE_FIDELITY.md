# Baseline fidelity: density-map clustering against supercluster

Sections Reported, Ours and Tolerance were written on 2026-12-01 before scripts/baseline_fidelity.py ran. Verdict was filled after it ran.

## Reported

- Source: arXiv 2504.07285v2, Section 4, Table 1 (clustering time, KDE time in parentheses), Apple M1 Pro, 10 cores, 32 GB RAM, native Rust for the density method, supercluster in Node.js 21.7.0.
  - ACL Abstracts, 63K points: density 55 ms (+41 ms KDE), supercluster 269 ms.
  - UltraChat-200k, 200K points: density 52 ms (+32 ms), supercluster 913 ms.
  - ImageNet-1k, 1.28M points: density 55 ms (+35 ms), supercluster 5611 ms.
- The ordering the paper reports: (a) density clustering time does not grow with the point count at a fixed 1000 x 1000 map (52 to 55 ms over a 20x range of points); (b) supercluster time grows with the point count (269 ms to 5611 ms over the same 20x range).
- Quality (Figure 3): "similar quality", shown as one side-by-side image with no metric.
- The authors release code but no cluster outputs, logs or timing scripts for Table 1, so there is nothing to replay. This check runs the smallest baseline that can show the ordering, on the development slice only.

## Ours

- Data: Fashion-MNIST test split (10,000 images, MIT), PCA to 50 dimensions, UMAP 2D with cosine distance, seed 100 (development slice). Not the paper's data sets; ACL Abstracts and UltraChat-200k projections were not available here.
- Density method: the shipped WebAssembly from npm embedding-atlas 0.26.0, called from Node 24.18.0 (not native Rust), with the wrapper defaults (truncation scalers 0.2, union threshold 10). KDE is our own histogram plus scipy Gaussian filter at 20 pixels on 1000 x 1000, not the paper's GPU KDE; KDE time is not compared.
- Supercluster 8.0.1 in Node 24.18.0, radius 40, extent 512; timed for index construction (load), which is what grows with point count.
- Point counts: 2,500 (random subsample, seed 0) and 10,000 points of the same projection, a 4x range, not 20x.
- Hardware: this Apple laptop on CPU with other jobs possibly running; timing is a fidelity check only, never the primary endpoint.
- Repeats: 5 per configuration, median reported; the first density call (WebAssembly start-up) is discarded.

## Tolerance

Stated before running:
- Ordering (a) holds if the median density clustering time at 10,000 points divided by the median at 2,500 points lies in [0.67, 1.5].
- Ordering (b) holds if the supercluster load time ratio (10,000 over 2,500 points) is at least 2.0. The paper's ratio over 20x points is 5611 / 269 = 20.9; a roughly linear method over 4x points should give about 4.
- Absolute density time: within 0.25x to 8x of the paper's 55 ms (14 ms to 440 ms), wide because ours is WebAssembly in Node and includes the JS boundary-smoothing and rectangle output.
- The baseline passes if (a) and (b) hold. The absolute check is reported but does not block, because the runtime and hardware differ from the paper.

## Verdict

Run 2026-12-01, scripts/baseline_fidelity.py, results/baseline/verdict.json and timing_density_*.json, log results/baseline_fidelity.log (actual local execution, development slice only).

- Ordering (a): density clustering median 173.1 ms at 2,500 points and 159.6 ms at 10,000 points, ratio 0.92, inside [0.67, 1.5]. Holds.
- Ordering (b): supercluster load median 21.1 ms at 2,500 points and 86.2 ms at 10,000 points, ratio 4.08, at least 2.0. Holds.
- Absolute: 159.6 ms per 1000 x 1000 map, 2.9x the paper's 55 ms, inside the 14 to 440 ms band. Not compared further: WebAssembly in Node against native Rust, and our timing includes boundary smoothing and rectangle output.
- Verdict: within tolerance. Both orderings the paper reports are reproduced on the development slice. At 10,000 points supercluster is faster than the density method (86 ms against 160 ms); the crossover the paper shows at 63K points is outside this slice and was not tested.

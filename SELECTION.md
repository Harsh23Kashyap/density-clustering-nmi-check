# Paper selection: Dominik Moritz

Checked 2026-12-01. Express depth (Harsh, 1 Dec): 2 candidates, not the usual 6 to 12, and the first that passes the gate is taken. The professor did not name or offer a paper. The pre-screen at tracker/eligibility/dominik-moritz-cmu.json listed 4 candidates and recommended Mosaic Selections; its claims were re-checked below, not copied.

Gate rule for this package: CPU-only Apple laptop, free tools, pip or npm code with no compile-from-source step, public data, primary experiment under 30 minutes on a CPU, and no wall-clock timing study as the primary endpoint.

## Candidate 1: A Scalable Approach to Clustering Embedding Projections

- Venue and year: arXiv preprint 2504.07285v2, 16 May 2025 (the PDF uses the IEEE VGTC short-paper template; no venue is stated in the arXiv record).
- Authors: Donghao Ren (Apple), Fred Hohman (Apple), Dominik Moritz (Apple). Moritz is 3 of 3 (last). Verified from the arXiv API record and the LaTeX source (main.tex author block). Affiliation on the paper is Apple, not CMU.
- Open access: https://arxiv.org/abs/2504.07285 (PDF sha256 dc63df1f60b37b53045a956259297f13f19077a931db39746732682a7d1b2197, 5 pages).
- Code: https://github.com/apple/embedding-atlas, commit 0e54c758cda01308762b48c34b980b882f348111. LICENSE file read: MIT, Copyright (c) 2025 Apple Inc. The algorithm is Rust in packages/density-clustering. The npm package embedding-atlas 0.26.0 (license MIT) ships it prebuilt as WebAssembly inlined in dist/clustering.worker.js, so no Rust toolchain is needed.
- Baseline code: supercluster (https://github.com/mapbox/supercluster), LICENSE file read: ISC, Copyright (c) 2024 Mapbox. npm.
- Data in the paper: ImageNet-1k (1.28M points), ACL Abstracts (63k), UltraChat-200k (200k), each UMAP-projected with cosine distance. ImageNet is excluded here (license terms). UltraChat-200k: MIT per the pre-screen, not re-read this stage. The ACL Abstracts projection used by WizMap was not found in the WizMap Hugging Face repo (xiaohk/embeddings, MIT, holds ai-incident, diffusiondb and imdb only). Public 2D-projectable fallbacks exist (that repo's IMDB 25k MiniLM embeddings, or UMAP via pip on a public set); the data choice is an open question for the next stage.
- Feasibility gate:
  - Authorship: pass (last author).
  - Access: pass (arXiv text and LaTeX source).
  - Artifact: pass (MIT, npm prebuilt WASM; supercluster ISC on npm).
  - Data: pass with a caveat (the paper's exact ACL projection is not located; a public substitute is needed).
  - Compute fit: pass. The paper reports about 55 ms per 1000 x 1000 density map and 269 ms to 5611 ms for supercluster on 63k to 1.28M points; a CPU run over 63k to 200k points takes minutes, well under 30.
  - Scale: pass. The claimed effect (cluster time independent of point count) shows at 63k and 200k points.
  - Timing caveat: Table 1 is a runtime result. To respect the "no wall-clock timing study" rule, the reproduction should use timing-free endpoints: agreement between the density-map clusters and supercluster clusters (the paper's Figure 3 quality claim, stated only qualitatively), and the invariance of the output to point count at a fixed grid. Runtime can be recorded as secondary context only.
  - Result: PASS.
- Substance scores (total 100):
  - Scientific value 18 of 30: a practical algorithm for a common visualization task; the quality claim "similar quality" rests on one side-by-side image (Figure 3) with no metric.
  - Centrality 20 of 25: Moritz is last author and the code is the clustering engine of Embedding Atlas.
  - Headroom 16 of 20: no quantitative quality measure, no parameter sensitivity, and the shipped defaults differ from the text (paper: truncate at 0.1 of max density; the JS wrapper passes 0.2 for both density bounds and a 10-pixel union threshold).
  - Scale invariance 13 of 15: the method works on a fixed-size grid, so a laptop run is the same experiment.
  - Application and fit 8 of 10: visualization systems, close to the Data Interaction Group's work.
  - Total: 75.

## Candidate 2: Mosaic Selections: Managing and Optimizing User Selections for Scalable Data Visualization Systems

- Venue and year: IEEE VIS 2025 (TVCG) per the pre-screen; arXiv 2507.19690v1.
- Authors (arXiv API order): Jeffrey Heer, Dominik Moritz, Ron Pechuk. Moritz is 2 of 3. Affiliations were not read this stage.
- Open access: https://arxiv.org/abs/2507.19690
- Code: https://github.com/uwdata/mosaic, LICENSE file read: BSD 3-Clause, Copyright (c) 2023-2025, UW Interactive Data Lab. Benchmarks: https://github.com/uwdata/mosaic-selection-benchmarks has no LICENSE file (raw LICENSE returns HTTP 404), so it may only be run in private/.
- Data: the benchmarks repo ships 100k-row samples; full sets per its prep/ folder (BTS flights public domain and UK Price Paid OGL v3.0 per the pre-screen, not re-read).
- Feasibility gate:
  - Authorship: pass. Access: pass. Artifact: partial (benchmark harness unlicensed). Data: pass. Compute fit: pass (DuckDB in Node.js on a laptop).
  - Primary endpoint: fail for this package. The main result is query latency, optimized against unoptimized selections, at 1M to 100M rows. That is a wall-clock timing study, which this card says to avoid, and it is sensitive to other jobs on a shared laptop.
  - Result: FAIL (timing study as primary endpoint; unlicensed harness).
- Substance scores were not computed because the gate failed.

## Decision

Chosen paper (winner): A Scalable Approach to Clustering Embedding Projections (arXiv 2504.07285v2). It is the first of the 2 candidates that passes the gate: MIT npm code with prebuilt WASM, an ISC npm baseline, public-data substitutes, a primary experiment of minutes on a CPU, and a quality endpoint that does not depend on wall-clock time. Mosaic Selections, the pre-screen's pick, was set aside because its primary result is a latency benchmark with an unlicensed harness.

People studies: neither candidate involves participants; no ethics check is triggered.

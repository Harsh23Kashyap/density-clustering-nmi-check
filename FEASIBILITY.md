# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, CPU only).

## Tools

| Tool | Version | Install command used |
|---|---|---|
| Python | 3.12.13 (uv managed) | `uv lock && uv sync` in environment/ with UV_CACHE_DIR set to the shared cache |
| numpy, scipy, scikit-learn | 2.5.5, 1.18.1, 1.9.1 | from uv.lock |
| umap-learn, numba | 0.6.0, 0.68.1 | from uv.lock (wheels, no compile) |
| matplotlib (point in polygon), pytest | 3.11.2, 9.2.0 | from uv.lock |
| Node, npm | 24.18.0 | Homebrew node@24, already present |
| embedding-atlas | 0.26.0 (MIT) | `npm install --ignore-scripts` from package.json |
| supercluster | 8.0.1 (ISC) | same |

Lockfiles: environment/uv.lock (sha256 c1499c749419a96583199d995925dd150660bd9452c3396cd9002b13607abb89), environment/package-lock.json (sha256 030d749c6c9aa78a419aa543d933581bd5500f611a41d34d9a95bd652973cee6).

## Pinned inputs

- embedding-atlas-0.26.0.tgz sha256 677a24ca34ce74357eec1f94f2a9954ede0d7e8c67e69c898e3fceb4142e04b9; dist/clustering.worker.js sha256 10577d48e1a5f67b840b0e283f9f6d2cac3319ad1fb79a28208d939afdbfb79a.
- Source repository for reading the algorithm: apple/embedding-atlas at 0e54c758cda01308762b48c34b980b882f348111.
- Fashion-MNIST, LICENSE read (MIT, Copyright 2017 Zalando SE), files from http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/:
  - train-images-idx3-ubyte.gz 3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84
  - train-labels-idx1-ubyte.gz a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845
  - t10k-images-idx3-ubyte.gz 346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073
  - t10k-labels-idx1-ubyte.gz 67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5

## Preflight results

- Shipped WebAssembly from Node: a two-Gaussian 200 x 200 test map returned 2 clusters with maxima at (150, 140) and (50, 50), matching the planted peaks (actual local execution).
- The worker module assigns `onmessage` without declaring it, so Node needs `globalThis.onmessage = null` before the import; done in src/density_clusters.mjs.
- Three planted Gaussian blobs (6,000 points): density clustering found 3 clusters with NMI 1.0 on covered points and 0.837 coverage; supercluster matched 3 clusters at radius 160, zoom 0.
- Cost: UMAP on 10,000 points took about 40 to 56 s per seed with n_jobs=1; each method plus metrics takes a few seconds. UMAP on the 60,000-point training split is expected to take several minutes per seed (not measured yet).
- Bandwidth probe on one development projection (seed 99, test split): 10 px gave 44 density clusters, 20 px gave 17, 30 px gave 12. With 10 px the map is too spiky for 10,000 points, so 20 px is fixed for all later runs.
- Disk: package working data under 50 MB; Fashion-MNIST 31 MB in the shared cache.

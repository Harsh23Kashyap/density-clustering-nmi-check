# src

- `pipeline.py`: Fashion-MNIST loading, UMAP projection, histogram KDE on a 1000 x 1000 grid, calls into the two Node helpers, NMI and coverage.
- `analysis.py`: the primary decision. Paired delta NMI, t interval, 0.05 equivalence margin, 0.025 precision floor.
- `density_clusters.mjs`: runs the prebuilt clustering WebAssembly from npm embedding-atlas 0.26.0 in Node 24. It sets `globalThis.onmessage = null` before the import so the worker module loads outside a browser.
- `supercluster_labels.mjs`: supercluster 8.0.1 labels for one (radius, zoom) pair.

These files are sealed in results/freeze.json. Do not edit them; a change needs a new amendment.

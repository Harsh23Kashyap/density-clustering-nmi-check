# Environment setup (study-026)

Tested on macOS 26 (Darwin 25.6.0), Apple silicon, CPU only. No Docker, no compiler step.

Prerequisites: uv 0.11.31 or later, Node 24 (24.18.0 used), npm.

```
cd environment
uv sync --frozen                     # Python 3.12.13 from uv.lock
npm ci --ignore-scripts              # embedding-atlas 0.26.0, supercluster 8.0.1 from package-lock.json
```

Data: Fashion-MNIST (MIT, Zalando SE) in `../../../cache/datasets/fashion-mnist/` (relative to the package; the code reads it from `professor-research/cache/datasets/fashion-mnist`). Download the four `*-ubyte.gz` files from http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/ and check them against the sha256 values in FEASIBILITY.md.

Smoke test: `environment/.venv/bin/python -m pytest tests -q` from the package root.

The density clustering WebAssembly is the prebuilt copy inlined in `node_modules/embedding-atlas/dist/clustering.worker.js`; `src/density_clusters.mjs` loads that worker module in Node with a stub `postMessage` and `onmessage`.

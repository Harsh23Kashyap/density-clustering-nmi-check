# Data and licenses

## Data

- Fashion-MNIST (Zalando SE), MIT license. The four `*-ubyte.gz` files come from http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/ and are checked against the sha256 values in FEASIBILITY.md. The raw files are not redistributed here.
- Derived data in `results/`: per-unit NMI values, cluster counts, coverage and run receipts. The development slice also kept 5 projection arrays (`results/dev/proj_seed100.npy` to `proj_seed104.npy`, test split). These are derived from Fashion-MNIST and carry its MIT license.
- No personal data is used.

## Code

- Our code (`src/`, `scripts/`, `validate/`, `tests/`, `website/`): MIT, see LICENSE.
- Code under test and control: embedding-atlas 0.26.0 (MIT) and supercluster 8.0.1 (ISC), installed from npm, used unmodified, not copied into this repository.
- Python dependencies, versions as installed from uv.lock: numpy 2.5.5 (BSD-3-Clause with bundled MIT, Zlib, 0BSD and CC0 parts), scipy 1.18.1 (BSD), scikit-learn 1.9.1 (BSD-3-Clause), umap-learn 0.6.0 (BSD), numba 0.68.1 (BSD), pynndescent 0.8.0 (BSD-2-Clause), matplotlib 3.11.2 (Matplotlib license, PSF based), pytest 9.2.0 (MIT).
- Site build tools: vite 7.3.8 (MIT) and typescript 5.9.3 (Apache-2.0).

None of these licenses requires a license other than MIT for our code.

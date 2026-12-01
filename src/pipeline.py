"""Projection, KDE, density clustering (shipped WASM through Node), supercluster labels and agreement metrics."""
import gzip
import json
import os
import subprocess
import tempfile

import numpy as np
from matplotlib.path import Path
from scipy.ndimage import gaussian_filter
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "fashion-mnist")
GRID = 1000
MARGIN = 0.05


def load_fashion(split):
    prefix = "train" if split == "train" else "t10k"
    with gzip.open(os.path.join(DATA_DIR, f"{prefix}-images-idx3-ubyte.gz")) as f:
        x = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 784).astype(np.float32) / 255.0
    with gzip.open(os.path.join(DATA_DIR, f"{prefix}-labels-idx1-ubyte.gz")) as f:
        y = np.frombuffer(f.read(), np.uint8, offset=8).astype(np.int64)
    return x, y


def project(x, seed):
    """PCA to 50 dimensions, then UMAP to 2D with cosine distance (the paper uses UMAP with cosine)."""
    import umap
    from sklearn.decomposition import PCA
    z = PCA(n_components=50, random_state=seed).fit_transform(x)
    return umap.UMAP(n_components=2, metric="cosine", random_state=seed, n_jobs=1, compatibility_layout=True).fit_transform(z).astype(np.float32)


def to_unit(xy):
    lo, hi = xy.min(0), xy.max(0)
    span = float((hi - lo).max())
    u = (xy - lo) / span
    u = u * (1 - 2 * MARGIN) + MARGIN
    return u.astype(np.float32)


def density_map(u, bandwidth_px):
    """Point histogram on a GRID x GRID map smoothed by a Gaussian of bandwidth_px pixels (row = y, column = x)."""
    px = np.clip((u * GRID).astype(int), 0, GRID - 1)
    hist = np.zeros((GRID, GRID), np.float64)
    np.add.at(hist, (px[:, 1], px[:, 0]), 1.0)
    return gaussian_filter(hist, bandwidth_px, mode="constant").astype(np.float32)


def run_density_clusters(dens, options, workdir):
    dpath = os.path.join(workdir, "density.f32")
    opath = os.path.join(workdir, "density_opts.json")
    out = os.path.join(workdir, "density_clusters.json")
    dens.astype("<f4").tofile(dpath)
    with open(opath, "w") as f:
        json.dump(options, f)
    subprocess.run(["node", os.path.join(PKG, "src", "density_clusters.mjs"), dpath, str(GRID), str(GRID), opath, out],
                   check=True, capture_output=True, text=True)
    with open(out) as f:
        return json.load(f)


def assign_points(u, clusters):
    """Label each point with the first cluster whose boundary polygon (pixel coordinates) contains it; -1 if none."""
    pts = u * GRID
    labels = np.full(len(u), -1, np.int64)
    for k, c in enumerate(clusters):
        inside = np.zeros(len(u), bool)
        for ring in c["boundary"]:
            inside ^= Path(np.asarray(ring)).contains_points(pts)
        labels[(labels == -1) & inside] = k
    return labels


def drop_small(labels, min_size):
    out = labels.copy()
    ids, counts = np.unique(labels[labels >= 0], return_counts=True)
    for i, c in zip(ids, counts):
        if c < min_size:
            out[labels == i] = -1
    return out


def run_supercluster(u, options, workdir):
    xy = os.path.join(workdir, "xy.f32")
    opath = os.path.join(workdir, "sc_opts.json")
    out = os.path.join(workdir, "sc_labels.json")
    u.astype("<f4").tofile(xy)
    with open(opath, "w") as f:
        json.dump(options, f)
    subprocess.run(["node", os.path.join(PKG, "src", "supercluster_labels.mjs"), xy, opath, out],
                   check=True, capture_output=True, text=True)
    with open(out) as f:
        return json.load(f)


def nmi_with_noise(truth, labels):
    """NMI over all points; unassigned points (-1) count as one shared noise group, same rule for both methods."""
    return float(normalized_mutual_info_score(truth, labels))


SC_RADII = [20, 40, 80, 160, 320]
BANDWIDTH_PX = 20.0
SC_MIN_COVERAGE = 0.95


def evaluate(u, truth, density_options, bandwidth_px=BANDWIDTH_PX, min_frac=0.005):
    n = len(u)
    min_size = max(2, int(np.ceil(min_frac * n)))
    with tempfile.TemporaryDirectory() as wd:
        dens = density_map(u, bandwidth_px)
        dres = run_density_clusters(dens, density_options, wd)
        d_labels = drop_small(assign_points(u, dres["clusters"]), min_size)
        k = len(np.unique(d_labels[d_labels >= 0]))
        sres = run_supercluster(u, {"radii": SC_RADII, "minCoverage": SC_MIN_COVERAGE, "minClusterSize": min_size, "targetClusters": k}, wd)
    s_labels = np.asarray(sres["labels"], np.int64)
    nmi_d, nmi_s = nmi_with_noise(truth, d_labels), nmi_with_noise(truth, s_labels)
    both = (d_labels >= 0) & (s_labels >= 0)
    return {
        "n_points": n, "min_cluster_size": min_size,
        "density_clusters": k, "density_coverage": float((d_labels >= 0).mean()), "density_ms": dres["ms"],
        "sc_clusters": sres["nClusters"], "sc_zoom": sres["zoom"], "sc_radius": sres["radius"], "sc_coverage": float((s_labels >= 0).mean()),
        "sc_index_ms": sres["indexMs"],
        "nmi_density": nmi_d, "nmi_supercluster": nmi_s, "delta_nmi": nmi_d - nmi_s,
        "ari_between_methods_on_both_covered": float(adjusted_rand_score(d_labels[both], s_labels[both])) if both.any() else None,
        "nmi_density_covered": float(normalized_mutual_info_score(truth[d_labels >= 0], d_labels[d_labels >= 0])),
        "nmi_supercluster_covered": float(normalized_mutual_info_score(truth[s_labels >= 0], s_labels[s_labels >= 0])),
    }

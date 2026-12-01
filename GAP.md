# Gap: A Scalable Approach to Clustering Embedding Projections (arXiv 2504.07285v2)

## Demonstrated

- Speed: Table 1 reports that clustering a 1000 x 1000 KDE map takes 52 to 55 ms for 63K, 200K and 1.28M points, while supercluster takes 269, 913 and 5611 ms on the same projections (Apple M1 Pro, native Rust for the density method, Node.js 21.7.0 for supercluster). The assumption is a fixed map size and a KDE computed separately (32 to 41 ms on GPU).
- Quality: Figure 3 shows density clusters and supercluster clusters side by side on one projection and states they have "similar quality". Bandwidth and zoom were tuned by hand to give similar cluster sizes. No metric, no ground-truth labels and no second data set back this claim.
- Utility: Figure 4 shows c-TF-IDF labels for 250 clusters on UltraChat-200k produced through SQL range queries.

## Reproducible here

- The algorithm runs as shipped: npm embedding-atlas 0.26.0 includes the clustering WebAssembly, and it runs in Node 24.18.0 through a stub for the web worker messaging (src/density_clusters.mjs). Supercluster 8.0.1 runs in the same Node.
- The paper's data cannot be reused as is: ImageNet-1k terms exclude it, and the ACL Abstracts projection was not found. Fashion-MNIST (70,000 images, MIT) gives a public projection of the same order of size (60,000 train, 10,000 test) with class labels, which lets the quality claim be measured instead of judged from an image.
- The speed ordering can be checked on a small slice; it is not the question here, because wall-clock timing on a shared laptop is not a reliable primary endpoint.

## Weakness

- The quality claim rests on one image and hand-tuned settings. Whether "similar quality" holds is not measured, so a reader cannot tell how much agreement with a point-based method, or with known classes, to expect.
- Parameter fidelity: the paper says pixels under 0.1 of a cluster's maximum density are truncated; the shipped wrapper passes 0.2 for both truncation bounds and a union threshold of 10 pixels that the paper does not state. A higher truncation leaves more low-density points outside every cluster, which affects any coverage-sensitive quality measure.
- Stated by the authors (Section 5): flat clusters only, one density map at a time, and clusters exist only in the 2D projection.

## Prior work

- The paper itself compares only against supercluster for runtime and dismisses scikit-learn DBSCAN, HDBSCAN, OPTICS and Mean Shift on runtime and tuning grounds (Section 4); it reports no agreement metric.
- Mode-seeking on a density grid (hill climbing to local maxima) is old; the paper cites its own lineage for the KDE. A literature search for later work that scores this exact method against labels was not done at quick depth.

## Outcomes

- Useful: a measured answer, with an interval, to whether the shipped density clustering matches supercluster on agreement with known classes at a matched cluster count, plus the effect of the 0.1 versus 0.2 truncation on that answer.
- Tie: the paired difference in NMI lies inside the equivalence margin of 0.05; this supports the paper's "similar quality" claim on this data.
- Failure of the claim: the interval lies wholly outside the margin in either direction.
- Inconclusive: the interval crosses a margin bound.

// Supercluster 8.0.1 (the paper's baseline) on a unit-square projection.
// Usage: node supercluster_labels.mjs <xy.f32> <options.json> <out.json>
// xy.f32 holds interleaved x, y in [0, 1]; options: {radii, extent, minPoints, minClusterSize, targetClusters}.
// Among (radius, zoom) pairs whose clusters of at least minClusterSize points cover at least minCoverage of the points,
// the pair whose cluster count is closest to targetClusters is used (ties go to the smaller radius, then the lower zoom).
// Points outside those clusters get label -1. Without the coverage floor, count matching picked pairs that covered 10%
// of the points on the development slice.
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const scUrl = pathToFileURL(path.resolve(import.meta.dirname, "../environment/node_modules/supercluster/index.js")).href;
const { default: Supercluster } = await import(scUrl);

function toLngLat(u, v) {
  const lng = u * 360 - 180;
  const lat = (Math.atan(Math.sinh(Math.PI * (1 - 2 * v))) * 180) / Math.PI;
  return [lng, lat];
}

export function superclusterLabels(xy, opts) {
  const n = xy.length / 2;
  const features = new Array(n);
  for (let i = 0; i < n; i++) {
    features[i] = { type: "Feature", properties: { i }, geometry: { type: "Point", coordinates: toLngLat(xy[2 * i], xy[2 * i + 1]) } };
  }
  let best = null;
  let indexMs = 0;
  const countsByRadius = {};
  for (const radius of opts.radii ?? [40]) {
    const t0 = performance.now();
    const index = new Supercluster({ radius, extent: opts.extent ?? 512, minPoints: opts.minPoints ?? 2, maxZoom: 16 });
    index.load(features);
    const ms = performance.now() - t0;
    if (radius === 40) indexMs = ms;
    countsByRadius[radius] = [];
    for (let z = 0; z <= 16; z++) {
      const cl = index.getClusters([-180, -85.06, 180, 85.06], z).filter((f) => f.properties.cluster && f.properties.point_count >= opts.minClusterSize);
      countsByRadius[radius].push(cl.length);
      const covered = cl.reduce((acc, f) => acc + f.properties.point_count, 0) / n;
      if (covered < (opts.minCoverage ?? 0)) continue;
      const d = Math.abs(cl.length - opts.targetClusters);
      if (best == null || d < best.d) best = { d, z, radius, cl, index };
    }
  }
  const labels = new Int32Array(n).fill(-1);
  best.cl.forEach((f, k) => {
    for (const leaf of best.index.getLeaves(f.properties.cluster_id, Infinity)) labels[leaf.properties.i] = k;
  });
  return { labels: Array.from(labels), zoom: best.z, radius: best.radius, nClusters: best.cl.length, countsByRadius, indexMs };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [xyPath, optPath, outPath] = process.argv.slice(2);
  const buf = readFileSync(xyPath);
  const xy = new Float32Array(buf.buffer, buf.byteOffset, buf.byteLength / 4);
  const opts = JSON.parse(readFileSync(optPath, "utf8"));
  const out = superclusterLabels(xy, opts);
  writeFileSync(outPath, JSON.stringify(out), { flag: "wx" });
  console.log(JSON.stringify({ zoom: out.zoom, radius: out.radius, nClusters: out.nClusters, indexMs: out.indexMs }));
}

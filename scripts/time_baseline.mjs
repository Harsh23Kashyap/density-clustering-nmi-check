// Timing fidelity check. Usage: node time_baseline.mjs <density.f32> <grid> <xy_small.f32> <xy_large.f32> <repeats> <out.json>
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const src = path.resolve(import.meta.dirname, "../src");
const { findClusters } = await import(pathToFileURL(path.join(src, "density_clusters.mjs")).href);
const scUrl = pathToFileURL(path.resolve(import.meta.dirname, "../environment/node_modules/supercluster/index.js")).href;
const { default: Supercluster } = await import(scUrl);

const f32 = (p) => { const b = readFileSync(p); return new Float32Array(b.buffer, b.byteOffset, b.byteLength / 4); };
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const [densPath, grid, smallPath, largePath, repeats, outPath] = process.argv.slice(2);
const density = f32(densPath);
const g = Number(grid);
const reps = Number(repeats);

await findClusters(density, g, g, {});
const densityMs = [];
for (let r = 0; r < reps; r++) { const t = performance.now(); await findClusters(density, g, g, {}); densityMs.push(performance.now() - t); }

function features(xy) {
  const out = [];
  for (let i = 0; i < xy.length / 2; i++) {
    const lng = xy[2 * i] * 360 - 180;
    const lat = (Math.atan(Math.sinh(Math.PI * (1 - 2 * xy[2 * i + 1]))) * 180) / Math.PI;
    out.push({ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: [lng, lat] } });
  }
  return out;
}
function timeLoad(xy) {
  const f = features(xy);
  new Supercluster({ radius: 40, extent: 512, maxZoom: 16 }).load(f);
  const ms = [];
  for (let r = 0; r < reps; r++) { const t = performance.now(); new Supercluster({ radius: 40, extent: 512, maxZoom: 16 }).load(f); ms.push(performance.now() - t); }
  return ms;
}
const scSmall = timeLoad(f32(smallPath));
const scLarge = timeLoad(f32(largePath));
const out = {
  node: process.version, repeats: reps,
  density_ms: densityMs, density_median_ms: median(densityMs),
  supercluster_small_ms: scSmall, supercluster_large_ms: scLarge,
  supercluster_small_median_ms: median(scSmall), supercluster_large_median_ms: median(scLarge),
};
writeFileSync(outPath, JSON.stringify(out, null, 1), { flag: "wx" });
console.log(JSON.stringify(out));

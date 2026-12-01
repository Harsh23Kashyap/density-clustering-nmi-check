// Runs the shipped embedding-atlas 0.26.0 clustering WASM in Node by loading its web worker module
// with a stub postMessage/onmessage pair. Usage: node density_clusters.mjs <density.f32> <width> <height> <options.json> <out.json>
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import path from "node:path";

const pkgDir = path.resolve(import.meta.dirname, "../environment/node_modules/embedding-atlas");
const workerUrl = pathToFileURL(path.join(pkgDir, "dist", "clustering.worker.js")).href;

const pending = new Map();
globalThis.postMessage = (msg) => {
  if (msg && msg.id != null && pending.has(msg.id)) {
    pending.get(msg.id)(msg.payload);
    pending.delete(msg.id);
  }
};
globalThis.onmessage = null;
await import(workerUrl);
const handler = globalThis.onmessage;

export function findClusters(density, width, height, options = {}) {
  const id = `${Date.now()}-${pending.size}`;
  return new Promise((resolve) => {
    pending.set(id, resolve);
    handler({ data: { id, name: "findClusters", payload: [density, width, height, options] } });
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [densPath, w, h, optPath, outPath] = process.argv.slice(2);
  const buf = readFileSync(densPath);
  const density = new Float32Array(buf.buffer, buf.byteOffset, buf.byteLength / 4);
  const options = optPath && optPath !== "-" ? JSON.parse(readFileSync(optPath, "utf8")) : {};
  const t0 = performance.now();
  const clusters = await findClusters(density, Number(w), Number(h), options);
  const ms = performance.now() - t0;
  writeFileSync(outPath, JSON.stringify({ ms, options, clusters }), { flag: "wx" });
  console.log(JSON.stringify({ n_clusters: clusters.length, ms }));
}

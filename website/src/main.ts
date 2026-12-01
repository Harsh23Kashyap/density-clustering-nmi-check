import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Unit {
  seed: number; nmi_density: number; nmi_supercluster: number; density_clusters: number; sc_clusters: number; sc_radius: number;
  density_coverage_02: number; density_coverage_01: number; sc_coverage: number; delta_02: number; delta_01: number;
}
interface Summary { n: number; mean: number; ci95: [number, number]; margin: number; verdict: string }
type Trunc = "0.2" | "0.1";
interface Prefs { seed: number; compare: number; trunc: Trunc }

const PREFS_KEY = "study-026-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const f3 = (x: number) => x.toFixed(3);
const f4 = (x: number) => x.toFixed(4);
const SVG = "http://www.w3.org/2000/svg";

let data: StudyData;
let units: Unit[] = [];
let state: Prefs = { seed: 0, compare: 4, trunc: "0.2" };
let playback: Playback | undefined;

function claim(id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}
const delta = (u: Unit, t: Trunc) => (t === "0.2" ? u.delta_02 : u.delta_01);
const coverage = (u: Unit, t: Trunc) => (t === "0.2" ? u.density_coverage_02 : u.density_coverage_01);

function el(tag: string, attrs: Record<string, string | number>, parent: Element): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  parent.appendChild(e);
  return e;
}

function drawChart(): void {
  const svg = $("#chart") as unknown as SVGSVGElement;
  svg.querySelectorAll("g").forEach((g) => g.remove());
  const g = el("g", {}, svg);
  const primary = data.primary as Summary, secondary = data.secondary as Summary;
  const lo = -0.06, hi = 0.06, x0 = 130, x1 = 500;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  el("rect", { class: "band", x: x(-primary.margin), y: 20, width: x(primary.margin) - x(-primary.margin), height: 180 }, g);
  el("line", { class: "zero", x1: x(0), x2: x(0), y1: 20, y2: 200 }, g);
  el("line", { class: "axis", x1: x0, x2: x1, y1: 200, y2: 200 }, g);
  for (const v of [-primary.margin, 0, primary.margin]) {
    el("line", { class: "axis", x1: x(v), x2: x(v), y1: 200, y2: 206 }, g);
    const t = el("text", { x: x(v), y: 222, "text-anchor": "middle" }, g);
    t.textContent = v === 0 ? "0" : v.toFixed(2);
  }
  const lab = el("text", { x: (x0 + x1) / 2, y: 244, "text-anchor": "middle" }, g);
  lab.textContent = "NMI difference, density minus supercluster";
  const rows: [string, Trunc, Summary, number][] = [["truncation 0.2", "0.2", primary, 70], ["truncation 0.1", "0.1", secondary, 150]];
  for (const [name, t, s, y] of rows) {
    const rl = el("text", { class: "row-label", x: 0, y: y + 4 }, g);
    rl.textContent = name;
    el("line", { class: "ci", x1: x(s.ci95[0]), x2: x(s.ci95[1]), y1: y + 22, y2: y + 22 }, g);
    el("rect", { class: "mean", x: x(s.mean) - 3, y: y + 16, width: 6, height: 12 }, g);
    for (const u of units) {
      const cx = x(delta(u, t)), cy = y - 6 + (u.seed % 2) * 8;
      el("circle", { class: "dot", cx, cy, r: 4.5 }, g);
      if (u.seed === state.seed && t === state.trunc) el("circle", { class: "sel", cx, cy, r: 8 }, g);
    }
  }
  const s = state.trunc === "0.2" ? primary : secondary;
  $("#chart-caption").textContent = `Dots: 5 of 5 seeds. Bar: 95% interval of the mean, ${f4(s.ci95[0])} to ${f4(s.ci95[1])} at truncation ${state.trunc}. Band: the ${s.margin.toFixed(2)} margin. Ring: seed ${state.seed}.`;
}

function renderText(): void {
  $("#finding").textContent = claim("C1");
  $("#control").textContent = claim("C4");
  $("#saved").textContent = `seed 4, where supercluster scored higher; its density NMI was ${f3(units[4].nmi_density)} and supercluster NMI ${f3(units[4].nmi_supercluster)}.`;
  $("#repro").textContent = `We ran the released clustering code, embedding-atlas 0.26.0, against supercluster 8.0.1 on our own UMAP projections, because the paper reports no quality number to reproduce directly. The paper's figure and our measurement agree in direction: both methods find clusters of similar quality. ${claim("C12")}`;
  $("#r-primary").textContent = `${claim("C1")} ${claim("C2")}`;
  $("#r-units").textContent = claim("C3");
  $("#r-secondary").textContent = `${claim("C5")} ${claim("C6")}`;
  $("#r-checks").textContent = `${claim("C9")} ${claim("C7")} ${claim("C8")}`;
  $("#r-loose").textContent = claim("C10");
  const methods = $("#methods");
  methods.replaceChildren(...["C13", "C11", "C10", "C12"].map((id) => { const p = document.createElement("p"); p.textContent = claim(id); return p; }));
  const list = $("#claims-list");
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const id = document.createElement("span"); id.className = "label"; id.textContent = `${c.id}: `;
    li.append(id, c.text);
    return li;
  }));
}

function evidenceRows(u: Unit, t: Trunc): [string, string][] {
  return [
    ["NMI difference at this truncation", f3(delta(u, t))],
    ["Density NMI at 0.2", f3(u.nmi_density)],
    ["Supercluster NMI", f3(u.nmi_supercluster)],
    ["Density clusters", String(u.density_clusters)],
    ["Supercluster clusters", `${u.sc_clusters} at radius ${u.sc_radius}`],
    ["Density coverage at this truncation", f4(coverage(u, t))],
    ["Supercluster coverage", f4(u.sc_coverage)],
  ];
}

function renderBench(): void {
  document.querySelectorAll<HTMLButtonElement>("[data-seed]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === state.seed)));
  document.querySelectorAll<HTMLButtonElement>("[data-trunc]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.trunc === state.trunc)));
  const u = units[state.seed], c = units[state.compare];
  const d = delta(u, state.trunc);
  $("#result").textContent = `Seed ${u.seed}, truncation ${state.trunc}: ${d >= 0 ? "density ahead" : "supercluster ahead"} by ${f3(Math.abs(d))} NMI`;
  const dl = $("#evidence");
  dl.replaceChildren(...evidenceRows(u, state.trunc).flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
  const select = $<HTMLSelectElement>("#compare");
  select.value = String(state.compare);
  const table = $("#compare-table");
  const head = `<thead><tr><th scope="col">Measure</th><th scope="col">Seed ${u.seed}</th><th scope="col">Seed ${c.seed}</th></tr></thead>`;
  const a = evidenceRows(u, state.trunc), b = evidenceRows(c, state.trunc);
  table.innerHTML = head + "<tbody>" + a.map(([k, v], i) => `<tr><th scope="row">${k}</th><td>${v}</td><td>${b[i][1]}</td></tr>`).join("") + "</tbody>";
  drawChart();
}

function setState(next: Partial<Prefs>): void {
  state = { ...state, ...next };
  writePrefs(PREFS_KEY, state);
  renderBench();
}

function buildControls(): void {
  const seeds = $("#seeds");
  seeds.replaceChildren(...units.map((u) => {
    const b = document.createElement("button");
    b.type = "button"; b.dataset.seed = String(u.seed); b.textContent = `Seed ${u.seed}`;
    b.addEventListener("click", () => setState({ seed: u.seed }));
    return b;
  }));
  const select = $<HTMLSelectElement>("#compare");
  select.replaceChildren(...units.map((u) => { const o = document.createElement("option"); o.value = String(u.seed); o.textContent = `Seed ${u.seed}`; return o; }));
  select.addEventListener("change", () => setState({ compare: Number(select.value) }));
  document.querySelectorAll<HTMLButtonElement>("[data-trunc]").forEach((b) => b.addEventListener("click", () => setState({ trunc: b.dataset.trunc as Trunc })));
  playback = new Playback(units.length, 900, (i) => setState({ seed: i }), (s) => { $("#playstate").textContent = s; });
  $("#play").addEventListener("click", () => { if (state.seed === units.length - 1) playback!.jump(0); playback!.play(); });
  $("#pause").addEventListener("click", () => playback!.pause());
  $("#export").addEventListener("click", () => {
    const u = units[state.seed], c = units[state.compare];
    downloadJson(`study-026-seed${u.seed}-vs-seed${c.seed}-t${state.trunc}.json`,
      { truncation: state.trunc, selected: u, compared: c }, data, ["C1", "C3", "C5", "C14"]);
  });
}

function validPrefs(p: Prefs): Prefs {
  const okSeed = (s: unknown) => Number.isInteger(s) && (s as number) >= 0 && (s as number) < units.length;
  return { seed: okSeed(p.seed) ? p.seed : 0, compare: okSeed(p.compare) ? p.compare : 4, trunc: p.trunc === "0.1" ? "0.1" : "0.2" };
}

function render(d: StudyData): void {
  data = d;
  const raw = d.units;
  if (!Array.isArray(raw) || raw.length !== 5 || !d.primary || !d.secondary) throw new Error("unexpected data shape");
  units = raw as Unit[];
  state = validPrefs(readPrefs<Prefs>(PREFS_KEY, state));
  renderText();
  if (!playback) buildControls();
  renderBench();
  if (reducedMotion.matches) $("#playstate").textContent = "static view";
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    render(await loadData());
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

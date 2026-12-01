// ARROW-1 per-window check (descriptive): the window's symmetry statistic S_w on the calibration windows, against the
// Numogram references at each window's length, and its relation to WHEELER-2's readings A and B (same windows).
import { readFileSync } from 'node:fs';
import { readings } from '../wheeler2/wheeler2.ts';
const K = 10, EPS = 0.02;
const digitalRoot = (c: number) => (c === 0 ? 0 : 1 + ((c - 1) % 9));
const kinds: Record<string, string[]> = {};
for (let z = 0; z < K; z++) for (const [t, k] of [[9 - z, 'syzygy'], [Math.abs(2 * z - 9), 'current'], [digitalRoot((z * (z + 1)) / 2), 'gate']] as [number, string][]) kinds[`${z}>${t}`] = [...(kinds[`${z}>${t}`] || []), k];
const isEdge = (i: number, j: number) => `${i}>${j}` in kinds;
const out = Array.from({ length: K }, (_, i) => [...Array(K).keys()].filter(j => isEdge(i, j)));
const Pnum = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (1 - EPS) * (isEdge(i, j) ? 1 / out[i].length : 0) + EPS / K));
const Adj = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (isEdge(i, j) || isEdge(j, i) ? 1 : 0)));
const Prev = Adj.map(row => { const s = row.reduce((a, b) => a + b, 0); return row.map(v => (1 - EPS) * v / s + EPS / K); });
function mulberry32(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function sample(P: number[][], N: number, rnd: () => number) { const x = new Array<number>(N); let c = Math.floor(rnd() * K); x[0] = c; for (let t = 1; t < N; t++) { const u = rnd(); let acc = 0, nxt = K - 1; for (let j = 0; j < K; j++) { acc += P[c][j]; if (u < acc) { nxt = j; break; } } c = nxt; x[t] = c; } return x; }
function S(seq: number[]) { const n = Array.from({ length: K }, () => Array(K).fill(0)); for (let t = 1; t < seq.length; t++) n[seq[t - 1]][seq[t]]++; let s = 0; for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) { const m = n[i][j] + n[j][i]; if (m > 0) s += ((n[i][j] - n[j][i]) ** 2) / m; } return s; }
const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;
const corr = (a: number[], b: number[]) => { const ma = mean(a), mb = mean(b); let sab = 0, saa = 0, sbb = 0; for (let i = 0; i < a.length; i++) { sab += (a[i] - ma) * (b[i] - mb); saa += (a[i] - ma) ** 2; sbb += (b[i] - mb) ** 2; } return sab / Math.sqrt(saa * sbb); };
const q = (xs: number[], p: number) => [...xs].sort((a, b) => a - b)[Math.floor(p * xs.length)];

const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const rnd = mulberry32(1584900);
const rows = cal.windows.map((w: { path: string; steps: number; w: number }) => {
  const seq = [...w.path].map(Number);
  const r = readings(w.path)!;
  const sw = S(seq);
  const refR: number[] = [], refV: number[] = [];
  for (let k = 0; k < 300; k++) { refR.push(S(sample(Pnum, seq.length, rnd))); refV.push(S(sample(Prev, seq.length, rnd))); }
  return { w: w.w, steps: seq.length, S_w: sw, A: r.A, B: r.B, R_num_mean: mean(refR), R_num_95: q(refR, 0.95), R_rev_mean: mean(refV), R_rev_95: q(refV, 0.95) };
});
const Sw = rows.map((x: { S_w: number }) => x.S_w);
console.log(JSON.stringify({
  windows: rows.length,
  S_w_mean: +mean(Sw).toFixed(2),
  R_num_mean_of_means: +mean(rows.map((x: { R_num_mean: number }) => x.R_num_mean)).toFixed(2),
  R_rev_mean_of_means: +mean(rows.map((x: { R_rev_mean: number }) => x.R_rev_mean)).toFixed(2),
  windows_above_R_num_95: rows.filter((x: { S_w: number; R_num_95: number }) => x.S_w > x.R_num_95).length,
  windows_above_R_rev_95: rows.filter((x: { S_w: number; R_rev_95: number }) => x.S_w > x.R_rev_95).length,
  corr_S_w_with_A: +corr(Sw, rows.map((x: { A: number }) => x.A)).toFixed(3),
  corr_S_w_with_B: +corr(Sw, rows.map((x: { B: number }) => x.B)).toFixed(3),
  corr_S_w_with_steps: +corr(Sw, rows.map((x: { steps: number }) => x.steps)).toFixed(3),
}, null, 1));

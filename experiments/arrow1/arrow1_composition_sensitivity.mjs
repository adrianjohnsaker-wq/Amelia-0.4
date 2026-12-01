// ARROW-1 composition sensitivity (descriptive): the share of the directed reference's symmetry statistic on each kind of
// pair, at background 0.01, 0.02 and 0.05, against her calibration-week shares (fixed, from arrow1_breakdown.mjs).
import { readFileSync, writeFileSync } from 'node:fs';
const K = 10;
const digitalRoot = c => (c === 0 ? 0 : 1 + ((c - 1) % 9));
const syzygyOf = z => 9 - z, currentOf = z => Math.abs(2 * z - 9), gateOf = z => digitalRoot((z * (z + 1)) / 2);
const kinds = {};
for (let z = 0; z < K; z++) for (const t of [syzygyOf(z), currentOf(z), gateOf(z)]) kinds[`${z}>${t}`] = true;
const isEdge = (i, j) => `${i}>${j}` in kinds;
const out = Array.from({ length: K }, (_, i) => [...Array(K).keys()].filter(j => isEdge(i, j)));
function mulberry32(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function sample(P, N, rnd) { const x = new Array(N); let c = Math.floor(rnd() * K); x[0] = c; for (let t = 1; t < N; t++) { const u = rnd(); let acc = 0, nxt = K - 1; for (let j = 0; j < K; j++) { acc += P[c][j]; if (u < acc) { nxt = j; break; } } c = nxt; x[t] = c; } return x; }
function counts(s) { const n = Array.from({ length: K }, () => Array(K).fill(0)); for (let t = 1; t < s.length; t++) n[s[t - 1]][s[t]]++; return n; }
function pairKind(i, j) {
  const f = isEdge(i, j), b = isEdge(j, i);
  if (f && b) return j === syzygyOf(i) || i === syzygyOf(j) ? 'syzygy' : 'both';
  if (f || b) return 'directed';
  return 'none';
}
function breakdown(n) {
  const by = { syzygy: 0, both: 0, directed: 0, none: 0 }; let total = 0;
  for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) { const m = n[i][j] + n[j][i]; if (m === 0) continue; const c = ((n[i][j] - n[j][i]) ** 2) / m; total += c; by[pairKind(i, j)] += c; }
  return { total, by };
}
const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const N = seq.length;
const her = breakdown(counts(seq));
const res = { her_share: Object.fromEntries(Object.entries(her.by).map(([k, v]) => [k, +(v / her.total).toFixed(3)])), by_background: {} };
for (const EPS of [0.01, 0.02, 0.05]) {
  const P = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (1 - EPS) * (isEdge(i, j) ? 1 / out[i].length : 0) + EPS / K));
  const rnd = mulberry32(1584900 + Math.round(EPS * 1000));
  const acc = { syzygy: 0, both: 0, directed: 0, none: 0 }; let tot = 0; const REPS = 300;
  for (let r = 0; r < REPS; r++) { const b = breakdown(counts(sample(P, N, rnd))); tot += b.total; for (const k of Object.keys(acc)) acc[k] += b.by[k] / REPS; }
  res.by_background[`EPS_${EPS}`] = { S_mean: +(tot / REPS).toFixed(2), share: Object.fromEntries(Object.entries(acc).map(([k, v]) => [k, +(v / (tot / REPS)).toFixed(3)])) };
}
writeFileSync(new URL('./arrow1_composition_sensitivity.output.json', import.meta.url), JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));

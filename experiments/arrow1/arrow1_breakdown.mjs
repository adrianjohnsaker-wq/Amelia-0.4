// ARROW-1 breakdown (descriptive): where the symmetry statistic comes from, by kind of pair, for her calibration week
// and for the directed Numogram reference at the same length. Same edges and reference as arrow1_numogram_reference.mjs.
import { readFileSync } from 'node:fs';
const K = 10, EPS = 0.02;
const digitalRoot = c => (c === 0 ? 0 : 1 + ((c - 1) % 9));
const syzygyOf = z => 9 - z, currentOf = z => Math.abs(2 * z - 9), gateOf = z => digitalRoot((z * (z + 1)) / 2);
const kinds = {};
for (let z = 0; z < K; z++) for (const [t, k] of [[syzygyOf(z), 'syzygy'], [currentOf(z), 'current'], [gateOf(z), 'gate']]) kinds[`${z}>${t}`] = [...(kinds[`${z}>${t}`] || []), k];
const isEdge = (i, j) => `${i}>${j}` in kinds;
const out = Array.from({ length: K }, (_, i) => [...Array(K).keys()].filter(j => isEdge(i, j)));
const Pnum = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (1 - EPS) * (isEdge(i, j) ? 1 / out[i].length : 0) + EPS / K));
function sample(P, N, rnd) { const x = new Array(N); let c = Math.floor(rnd() * K); x[0] = c; for (let t = 1; t < N; t++) { const u = rnd(); let acc = 0, nxt = K - 1; for (let j = 0; j < K; j++) { acc += P[c][j]; if (u < acc) { nxt = j; break; } } c = nxt; x[t] = c; } return x; }
function mulberry32(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function counts(s) { const n = Array.from({ length: K }, () => Array(K).fill(0)); for (let t = 1; t < s.length; t++) n[s[t - 1]][s[t]]++; return n; }
// pair kind for an unordered pair {i, j}
function pairKind(i, j) {
  const f = isEdge(i, j), b = isEdge(j, i);
  if (f && b) return j === syzygyOf(i) || i === syzygyOf(j) ? 'syzygy (both ways)' : 'both directions (non-syzygy)';
  if (f || b) return 'directed Numogram edge (one way)';
  return 'no Numogram edge (Pandemonium pair)';
}
function breakdown(n) {
  const by = {};
  let total = 0;
  for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) {
    const m = n[i][j] + n[j][i];
    if (m === 0) continue;
    const c = ((n[i][j] - n[j][i]) ** 2) / m;
    total += c;
    const k = pairKind(i, j);
    by[k] = (by[k] || 0) + c;
  }
  return { total: +total.toFixed(2), by: Object.fromEntries(Object.entries(by).map(([k, v]) => [k, +v.toFixed(2)])) };
}
const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const N = seq.length;
const herN = counts(seq);
const her = breakdown(herN);
// her directed transitions, by the edge they follow or go against
const dirCounts = {};
for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) if (i !== j && (isEdge(i, j) !== isEdge(j, i))) {
  const key = isEdge(i, j) ? `follows ${i}->${j}` : `against ${j}->${i}`;
  dirCounts[key] = (dirCounts[key] || 0) + herN[i][j];
}
// reference: the same breakdown at her length, averaged over 300 simulations
const rnd = mulberry32(1584800);
const refParts = [], refTotals = [];
for (let r = 0; r < 300; r++) { const b = breakdown(counts(sample(Pnum, N, rnd))); refTotals.push(b.total); refParts.push(b.by); }
const avg = {};
for (const p of refParts) for (const [k, v] of Object.entries(p)) avg[k] = (avg[k] || 0) + v / refParts.length;
console.log(JSON.stringify({
  her_calibration_week: { S_total: her.total, S_by_pair_kind: her.by },
  directed_numogram_reference: { S_total_mean: +(refTotals.reduce((a, b) => a + b, 0) / refTotals.length).toFixed(2), S_by_pair_kind_mean: Object.fromEntries(Object.entries(avg).map(([k, v]) => [k, +v.toFixed(2)])) },
  her_directed_transitions_by_edge: Object.fromEntries(Object.entries(dirCounts).sort((a, b) => b[1] - a[1])),
}, null, 1));

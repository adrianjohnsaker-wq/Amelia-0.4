// ARROW-1 background sensitivity (descriptive). Same Numogram edges and reference construction as arrow1_numogram_reference.mjs,
// with the background EPS at 0.01, 0.02 (fixed) and 0.05. Exact entropy productions, and the symmetry statistic and the
// plug-in entropy estimate of each reference at her calibration-week length (9,355 steps; 300 simulations each).
import { readFileSync, writeFileSync } from 'node:fs';
const K = 10;
const digitalRoot = c => (c === 0 ? 0 : 1 + ((c - 1) % 9));
const syzygyOf = z => 9 - z, currentOf = z => Math.abs(2 * z - 9), gateOf = z => digitalRoot((z * (z + 1)) / 2);
const kinds = {};
for (let z = 0; z < K; z++) for (const t of [syzygyOf(z), currentOf(z), gateOf(z)]) kinds[`${z}>${t}`] = true;
const isEdge = (i, j) => `${i}>${j}` in kinds;
const out = Array.from({ length: K }, (_, i) => [...Array(K).keys()].filter(j => isEdge(i, j)));
const Adj = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (isEdge(i, j) || isEdge(j, i) ? 1 : 0)));
function build(EPS) {
  const Pnum = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (1 - EPS) * (isEdge(i, j) ? 1 / out[i].length : 0) + EPS / K));
  const Prev = Adj.map(row => { const s = row.reduce((a, b) => a + b, 0); return row.map(v => (1 - EPS) * v / s + EPS / K); });
  return { Pnum, Prev };
}
function stationary(P) { let pi = Array(K).fill(1 / K); for (let t = 0; t < 20000; t++) { const nx = Array(K).fill(0); for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) nx[j] += pi[i] * P[i][j]; pi = nx; } return pi; }
function sigma(P, pi) { let s = 0; for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) s += pi[i] * P[i][j] * Math.log(P[i][j] / P[j][i]); return s; }
function mulberry32(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function sample(P, N, rnd) { const x = new Array(N); let c = Math.floor(rnd() * K); x[0] = c; for (let t = 1; t < N; t++) { const u = rnd(); let acc = 0, nxt = K - 1; for (let j = 0; j < K; j++) { acc += P[c][j]; if (u < acc) { nxt = j; break; } } c = nxt; x[t] = c; } return x; }
function counts(s) { const n = Array.from({ length: K }, () => Array(K).fill(0)); for (let t = 1; t < s.length; t++) n[s[t - 1]][s[t]]++; return n; }
function S(n) { let s = 0; for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) { const m = n[i][j] + n[j][i]; if (m > 0) s += ((n[i][j] - n[j][i]) ** 2) / m; } return s; }
function entEst(n) { const tot = n.flat().reduce((a, b) => a + b, 0) + 0.5 * K * K; let s = 0; for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) { const a = (n[i][j] + 0.5) / tot, b = (n[j][i] + 0.5) / tot; s += a * Math.log(a / b); } return s; }
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
const q = (xs, p) => [...xs].sort((a, b) => a - b)[Math.floor(p * xs.length)];

const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const N = seq.length, REPS = 300;
const her = { S: S(counts(seq)), entropy_estimate: entEst(counts(seq)) };
const result = { steps: N, her, by_background: {} };
for (const EPS of [0.01, 0.02, 0.05]) {
  const { Pnum, Prev } = build(EPS);
  const piN = stationary(Pnum), piR = stationary(Prev);
  const rnd = mulberry32(1584700 + Math.round(EPS * 1000));
  const row = { sigma_exact_R_num: +sigma(Pnum, piN).toFixed(5), sigma_exact_R_rev: +sigma(Prev, piR).toFixed(5) };
  for (const [name, P] of [['R_num', Pnum], ['R_rev', Prev]]) {
    const Ss = [], Es = [];
    for (let r = 0; r < REPS; r++) { const n = counts(sample(P, N, rnd)); Ss.push(S(n)); Es.push(entEst(n)); }
    row[name] = { S_mean: +mean(Ss).toFixed(2), S_95: +q(Ss, 0.95).toFixed(2), entropy_mean: +mean(Es).toFixed(4), entropy_95: +q(Es, 0.95).toFixed(4), her_S_below_95th: her.S < q(Ss, 0.95) };
  }
  result.by_background[`EPS_${EPS}`] = row;
}
writeFileSync(new URL('./arrow1_background_sensitivity.output.json', import.meta.url), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));

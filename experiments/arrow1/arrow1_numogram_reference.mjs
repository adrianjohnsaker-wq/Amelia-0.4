// ARROW-1 (descriptive study): her arrow against a Numogram-based reference. Edges are the formulas of
// canon1-wt/src/core/fullNumogram.ts (syzygy, current, gate). Two built references on the same ten zones:
//   R_num: the directed Numogram chain: uniform weights over each zone's Numogram out-edges, with a background EPS
//          spread uniformly over all ten zones (so every transition has positive probability).
//   R_rev: the reversible counterpart: a random walk on the undirected closure of the same edges, with the same
//          background (reversible up to the background, whose size is reported).
// Her passage: the calibration week (12-18 Nov), 48 windows, one contiguous run of 9,355 steps.
import { readFileSync, writeFileSync } from 'node:fs';
const K = 10, EPS = 0.02;

// --- the Numogram edges (same formulas as fullNumogram.ts) ---
const digitalRoot = c => (c === 0 ? 0 : 1 + ((c - 1) % 9));
const syzygyOf = z => 9 - z;
const currentOf = z => Math.abs(2 * z - 9);
const gateOf = z => digitalRoot((z * (z + 1)) / 2);
const kinds = {};
for (let z = 0; z < K; z++) {
  for (const [t, k] of [[syzygyOf(z), 'syzygy'], [currentOf(z), 'current'], [gateOf(z), 'gate']]) {
    const key = `${z}>${t}`;
    kinds[key] = [...(kinds[key] || []), k];
  }
}
const isEdge = (i, j) => `${i}>${j}` in kinds;
const out = Array.from({ length: K }, (_, i) => [...Array(K).keys()].filter(j => isEdge(i, j)));

// --- references ---
const Pnum = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) =>
  (1 - EPS) * (isEdge(i, j) ? 1 / out[i].length : 0) + EPS / K));
const Adj = Array.from({ length: K }, (_, i) => Array.from({ length: K }, (_, j) => (isEdge(i, j) || isEdge(j, i) ? 1 : 0)));
const Prev = Adj.map(row => { const s = row.reduce((a, b) => a + b, 0); return row.map(v => (1 - EPS) * v / s + EPS / K); });

function stationary(P) {
  let pi = Array(K).fill(1 / K);
  for (let t = 0; t < 20000; t++) {
    const nx = Array(K).fill(0);
    for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) nx[j] += pi[i] * P[i][j];
    pi = nx;
  }
  return pi;
}
function sigma(P, pi) {
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) s += pi[i] * P[i][j] * Math.log(P[i][j] / P[j][i]);
  return s;
}
const piNum = stationary(Pnum), piRev = stationary(Prev);

function sample(P, N, rnd) {
  const x = new Array(N);
  let c = Math.floor(rnd() * K);
  x[0] = c;
  for (let t = 1; t < N; t++) {
    const u = rnd();
    let acc = 0, nxt = K - 1;
    for (let j = 0; j < K; j++) { acc += P[c][j]; if (u < acc) { nxt = j; break; } }
    c = nxt; x[t] = c;
  }
  return x;
}
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// --- statistics ---
function counts(s) { const n = Array.from({ length: K }, () => Array(K).fill(0)); for (let t = 1; t < s.length; t++) n[s[t - 1]][s[t]]++; return n; }
function S(n) { let s = 0; for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) { const m = n[i][j] + n[j][i]; if (m > 0) s += ((n[i][j] - n[j][i]) ** 2) / m; } return s; }
function entEst(n) { const tot = n.flat().reduce((a, b) => a + b, 0) + 0.5 * K * K; let s = 0; for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) { const a = (n[i][j] + 0.5) / tot, b = (n[j][i] + 0.5) / tot; s += a * Math.log(a / b); } return s; }
// classes of a transition i -> j, using the Numogram edges
function classOf(i, j) {
  if (i === j) return 'dwell';
  const f = isEdge(i, j), b = isEdge(j, i);
  if (f && b) return j === syzygyOf(i) ? 'syzygy' : 'both';
  if (f) return 'fwd';    // follows a directed-only Numogram edge
  if (b) return 'back';   // against a directed-only Numogram edge
  return 'none';          // a pair with no Numogram edge in either direction
}
function classCounts(s) {
  const c = { dwell: 0, syzygy: 0, both: 0, fwd: 0, back: 0, none: 0 };
  for (let t = 1; t < s.length; t++) c[classOf(s[t - 1], s[t])]++;
  return c;
}
const F = c => (c.fwd - c.back) / (c.fwd + c.back + c.none + c.both + c.syzygy + c.dwell);
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
const sd = xs => { const m = mean(xs); return Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (xs.length - 1)); };
const q = (xs, p) => [...xs].sort((a, b) => a - b)[Math.floor(p * xs.length)];

// --- her calibration week ---
const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const N = seq.length;
const herCounts = counts(seq);
const herCls = classCounts(seq);
const herWindows = cal.windows.map(w => ({ w: w.w, steps: w.steps, path: [...w.path].map(Number) }));

// --- references simulated at her length ---
const REPS = 500;
const rnd = mulberry32(1584700);
const refs = {};
for (const [name, P] of [['R_num', Pnum], ['R_rev', Prev]]) {
  const Ss = [], Es = [], Fs = [];
  const clsAcc = { dwell: [], syzygy: [], both: [], fwd: [], back: [], none: [] };
  for (let r = 0; r < REPS; r++) {
    const x = sample(P, N, rnd);
    const n = counts(x);
    Ss.push(S(n)); Es.push(entEst(n));
    const c = classCounts(x);
    Fs.push(F(c));
    for (const k of Object.keys(clsAcc)) clsAcc[k].push(c[k] / (N - 1));
  }
  refs[name] = {
    S_mean: +mean(Ss).toFixed(2), S_95: +q(Ss, 0.95).toFixed(2),
    entropy_estimate_mean: +mean(Es).toFixed(4), entropy_estimate_95: +q(Es, 0.95).toFixed(4),
    net_directed_share_mean: +mean(Fs).toFixed(5), net_directed_share_sd: +sd(Fs).toFixed(5),
    class_share_mean: Object.fromEntries(Object.entries(clsAcc).map(([k, v]) => [k, +mean(v).toFixed(5)])),
  };
}

// --- per-window measure for the WHEELER-2 comparison: her windows, and the references at each window's length ---
const perWindow = herWindows.map(win => {
  const c = classCounts(win.path);
  const Fw = F(c);
  const rr = { R_num: [], R_rev: [] };
  for (const [name, P] of [['R_num', Pnum], ['R_rev', Prev]]) {
    for (let r = 0; r < 300; r++) rr[name].push(F(classCounts(sample(P, win.steps, rnd))));
  }
  return { w: win.w, steps: win.steps, F: +Fw.toFixed(5),
    R_num_mean: +mean(rr.R_num).toFixed(5), R_num_sd: +sd(rr.R_num).toFixed(5),
    R_rev_mean: +mean(rr.R_rev).toFixed(5), R_rev_sd: +sd(rr.R_rev).toFixed(5) };
});

const edgeList = Object.entries(kinds).map(([k, v]) => ({ edge: k.replace('>', '->'), kinds: [...new Set(v)] })).sort((a, b) => a.edge.localeCompare(b.edge));
const out_ = {
  schema: 'ARROW1_NUMOGRAM_REFERENCE_V1',
  note: 'descriptive; not a pass/fail test; references built from the Numogram edges',
  edges: edgeList,
  out_neighbours: out,
  EPS,
  chains: {
    R_num: { stationary: piNum.map(p => +p.toFixed(5)), entropy_production_exact: +sigma(Pnum, piNum).toFixed(6) },
    R_rev: { stationary: piRev.map(p => +p.toFixed(5)), entropy_production_exact: +sigma(Prev, piRev).toFixed(6) },
  },
  her_calibration_week: {
    steps: N,
    symmetry_statistic: +S(herCounts).toFixed(2),
    entropy_estimate: +entEst(herCounts).toFixed(4),
    class_counts: herCls,
    net_directed_share: +F(herCls).toFixed(5),
  },
  references_at_her_length: refs,
  per_window_calibration: perWindow,
  per_window_summary: {
    F_mean: +mean(perWindow.map(p => p.F)).toFixed(5), F_sd: +sd(perWindow.map(p => p.F)).toFixed(5),
    R_num_expected_mean: +mean(perWindow.map(p => p.R_num_mean)).toFixed(5),
    R_rev_expected_mean: +mean(perWindow.map(p => p.R_rev_mean)).toFixed(5),
  },
};
writeFileSync(new URL('./arrow1_numogram_reference.output.json', import.meta.url), JSON.stringify(out_, null, 1));
console.log(JSON.stringify({
  edges: edgeList.length,
  sigma_exact: { R_num: out_.chains.R_num.entropy_production_exact, R_rev: out_.chains.R_rev.entropy_production_exact },
  her: out_.her_calibration_week,
  refs: { R_num: refs.R_num, R_rev: refs.R_rev },
  per_window_summary: out_.per_window_summary,
}, null, 1));

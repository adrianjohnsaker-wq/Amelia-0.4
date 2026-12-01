// EXPLORATORY diagnostic, not a registered test. Does her recorded calibration week (12-18 Nov, one contiguous run of
// 9,355 steps) exceed a reversible reference that matches her own occupancy? Reference: a Metropolis chain with uniform
// proposals and stationary distribution equal to her empirical occupancy (detailed balance holds by construction).
import { readFileSync } from 'node:fs';
const K = 10;
const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const N = seq.length;

function counts(s) {
  const n = Array.from({ length: K }, () => Array(K).fill(0));
  for (let t = 1; t < s.length; t++) n[s[t - 1]][s[t]]++;
  return n;
}
function S(n) { // symmetry statistic over pairs i < j
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) {
    const m = n[i][j] + n[j][i];
    if (m > 0) s += ((n[i][j] - n[j][i]) ** 2) / m;
  }
  return s;
}
function entropyEstimate(n) { // plug-in entropy production per step, add-half smoothing
  const tot = n.flat().reduce((a, b) => a + b, 0) + 0.5 * K * K;
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = 0; j < K; j++) {
    const pij = (n[i][j] + 0.5) / tot, pji = (n[j][i] + 0.5) / tot;
    s += pij * Math.log(pij / pji);
  }
  return s;
}
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const occ = Array(K).fill(0);
seq.forEach(z => occ[z]++);
const pi = occ.map(c => Math.max(c / N, 1e-9));
const piSum = pi.reduce((a, b) => a + b, 0);
const piN = pi.map(p => p / piSum);

// Metropolis reference: propose uniformly, accept with min(1, pi_j / pi_i); detailed balance holds by construction
function simulateReversible(rnd) {
  const x = new Array(N);
  let c = Math.floor(rnd() * K);
  for (let t = 0; t < N; t++) {
    const j = Math.floor(rnd() * K);
    if (rnd() < Math.min(1, piN[j] / piN[c])) c = j;
    x[t] = c;
  }
  return x;
}

const obsCounts = counts(seq);
const Sobs = S(obsCounts);
const Eobs = entropyEstimate(obsCounts);
const rnd = mulberry32(1584500 + N);
const refS = [], refE = [];
const REPS = 2000;
for (let r = 0; r < REPS; r++) {
  const n = counts(simulateReversible(rnd));
  refS.push(S(n));
  refE.push(entropyEstimate(n));
}
const share = (xs, v) => xs.filter(x => x >= v).length / xs.length;
const q = (xs, p) => [...xs].sort((a, b) => a - b)[Math.floor(p * xs.length)];
const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;

console.log(JSON.stringify({
  note: 'exploratory diagnostic on the calibration week; not a registered test; no interpretation is drawn from it here',
  steps: N,
  occupancy_share: occ.map(c => +(c / N).toFixed(4)),
  symmetry_statistic_observed: +Sobs.toFixed(2),
  reversible_reference_95th: +q(refS, 0.95).toFixed(2),
  reversible_reference_mean: +mean(refS).toFixed(2),
  share_of_reversible_sims_at_or_above_observed: +share(refS, Sobs).toFixed(3),
  entropy_estimate_observed: +Eobs.toFixed(4),
  entropy_estimate_reversible_mean: +mean(refE).toFixed(4),
  entropy_estimate_reversible_95th: +q(refE, 0.95).toFixed(4),
}, null, 1));

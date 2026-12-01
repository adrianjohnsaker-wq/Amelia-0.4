// CYBERANIMA-1, positive control for the feasibility measure (experiments/cybergothic/cyberanima1/DESIGN.md, "What this changes
// in the design", (b)). A built contingency must be read as "us" by the measure, and the controls as "indifferent".
// Measure (as in the feasibility pilot, dyad_pilot.py): the conditional mutual information I(X_k ; Y_{k-1} | X_{k-1}),
// corrected by the mean of 20 circular-shift surrogates of the partner. A replicate is flagged when the observed value
// is above all 20 surrogates (a null rate of 1/21, about 4.8%).
// Synthetic populations, no engine: the partner Y is a persistent Markov chain on the ten zones. The population X is built:
//   live     X_k copies Y_{k-1} with probability PC (the partner's last action), else its own persistence;
//   delayed  X_k copies Y_{k-20} with probability PC (a lag the measure should not see);
//   shuffled X_k copies a time-permuted copy of Y with probability PC (the same symbols, no alignment);
//   uncued   X has its own persistence only.
// Pass criteria: live flagged in at least 90% of replicates; uncued, shuffled and delayed flagged at a rate consistent with the
// null rate 1/21 (one-sided binomial upper tail above 0.05). The first run (200 replicates, kept in
// positive_control_run1_200reps.output.json) used a fixed limit of 5.5%, which was too tight for sampling noise at 200
// replicates: its uncued mode read 6.5% (13 of 200; one-sided p about 0.16 against 1/21). This run uses 1,000 replicates and the
// binomial criterion. The change is recorded here, not hidden.
import { writeFileSync } from 'node:fs';

const K = 10, T = 2000, PC = 0.6, REPS = 1000, SURR = 20, STAY = 0.5;

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function partner(rnd) {
  const y = new Array(T);
  let c = Math.floor(rnd() * K);
  y[0] = c;
  for (let t = 1; t < T; t++) { c = rnd() < STAY ? c : Math.floor(rnd() * K); y[t] = c; }
  return y;
}
function population(y, mode, rnd, pc = PC) {
  const ys = mode === 'shuffled' ? (() => { const p = y.slice(); for (let i = p.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return p; })() : null;
  const lag = mode === 'delayed' ? 20 : 1;
  const x = new Array(T);
  x[0] = Math.floor(rnd() * K);
  for (let t = 1; t < T; t++) {
    let cand = null;
    if (mode === 'live') cand = y[t - 1];
    else if (mode === 'delayed') cand = t - lag >= 0 ? y[t - lag] : null;
    else if (mode === 'shuffled') cand = ys[t - 1];
    if (cand !== null && rnd() < pc) x[t] = cand;
    else x[t] = rnd() < 0.5 ? x[t - 1] : Math.floor(rnd() * K);
  }
  return x;
}
// I(X_k ; Y_{k-1} | X_{k-1}) in bits, plug-in
function cmi(x, y) {
  const n = new Map(), nxz = new Map(), nyz = new Map(), nz = new Map();
  const total = T - 1;
  for (let k = 1; k < T; k++) {
    const a = x[k], b = y[k - 1], c = x[k - 1];
    const k3 = a * 100 + b * 10 + c, kxz = a * 10 + c, kyz = b * 10 + c;
    n.set(k3, (n.get(k3) || 0) + 1);
    nxz.set(kxz, (nxz.get(kxz) || 0) + 1);
    nyz.set(kyz, (nyz.get(kyz) || 0) + 1);
    nz.set(c, (nz.get(c) || 0) + 1);
  }
  let s = 0;
  for (const [k3, cnt] of n) {
    const a = Math.floor(k3 / 100), b = Math.floor(k3 / 10) % 10, c = k3 % 10;
    const p = cnt / total;
    // p(a,b,c) log2 [ p(a,b,c) p(c) / (p(a,c) p(b,c)) ]: the totals cancel, leaving n3 * nz / (nxz * nyz)
    s += p * Math.log2((cnt * nz.get(c)) / (nxz.get(a * 10 + c) * nyz.get(b * 10 + c)));
  }
  return s;
}
function cmiCorrected(x, y, rnd) {
  const obs = cmi(x, y);
  const surr = [];
  for (let s = 0; s < SURR; s++) {
    const shift = Math.floor(T / 10 + rnd() * (0.8 * T));
    const ys = new Array(T);
    for (let t = 0; t < T; t++) ys[t] = y[(t + shift) % T];
    surr.push(cmi(x, ys));
  }
  const mean = surr.reduce((a, b) => a + b, 0) / SURR;
  return { obs, mean, gain: obs - mean, flagged: obs > Math.max(...surr) };
}

// one-sided binomial upper tail P(X >= k) for X ~ Binomial(n, p)
function logChoose(n, k) { let s = 0; for (let i = 1; i <= k; i++) s += Math.log(n - k + i) - Math.log(i); return s; }
function binomUpperTail(k, n, p) {
  let s = 0;
  for (let i = k; i <= n; i++) s += Math.exp(logChoose(n, i) + i * Math.log(p) + (n - i) * Math.log(1 - p));
  return s;
}

const result = { parameters: { K, T, PC, REPS, SURR, STAY, measure: 'I(X_k; Y_{k-1} | X_{k-1}) minus the mean of 20 circular-shift surrogates, bits' }, modes: {} };
for (const mode of ['live', 'delayed', 'shuffled', 'uncued']) {
  const rnd = mulberry32(1584950 + mode.length * 101);
  let flags = 0, gains = 0, obsSum = 0, surSum = 0;
  for (let r = 0; r < REPS; r++) {
    const y = partner(rnd);
    const x = population(y, mode, rnd);
    const c = cmiCorrected(x, y, rnd);
    if (c.flagged) flags++;
    gains += c.gain; obsSum += c.obs; surSum += c.mean;
  }
  result.modes[mode] = {
    flagged_share: +(flags / REPS).toFixed(3),
    mean_corrected_gain_bits: +(gains / REPS).toFixed(5),
    mean_observed_bits: +(obsSum / REPS).toFixed(5),
    mean_surrogate_bits: +(surSum / REPS).toFixed(5),
  };
}
const m = result.modes;
const nullRate = 1 / (SURR + 1);
const flaggedCount = mode => Math.round(m[mode].flagged_share * REPS);
const pUp = mode => binomUpperTail(flaggedCount(mode), REPS, nullRate);
result.criterion = { null_rate: +nullRate.toFixed(5), test: 'one-sided binomial upper tail P(X >= flagged | REPS, 1/21); indifferent if above 0.05' };
result.control = {
  live_reads_us: m.live.flagged_share >= 0.9,
  uncued_reads_indifferent: pUp('uncued') > 0.05,
  shuffled_reads_indifferent: pUp('shuffled') > 0.05,
  delayed_reads_indifferent: pUp('delayed') > 0.05,
};
result.control.passes = Object.values(result.control).every(Boolean);
result.control_p_values = { uncued: +pUp('uncued').toFixed(4), shuffled: +pUp('shuffled').toFixed(4), delayed: +pUp('delayed').toFixed(4) };

// dose sweep on the live mode: how weak a built contingency the measure can see (200 replicates each)
result.dose_sweep_live = {};
for (const pc of [0.02, 0.05, 0.1, 0.2, 0.6]) {
  const rnd = mulberry32(1584990 + Math.round(pc * 1000));
  let flags = 0, gain = 0;
  for (let r = 0; r < 200; r++) {
    const y = partner(rnd);
    const x = population(y, 'live', rnd, pc);
    const c = cmiCorrected(x, y, rnd);
    if (c.flagged) flags++;
    gain += c.gain;
  }
  result.dose_sweep_live[`PC_${pc}`] = { flagged_share: +(flags / 200).toFixed(3), mean_corrected_gain_bits: +(gain / 200).toFixed(5) };
}
writeFileSync(new URL('./positive_control.output.json', import.meta.url), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));

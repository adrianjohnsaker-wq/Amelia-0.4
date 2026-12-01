// EXPLORATORY diagnostic, not a registered test. (1) Which transitions carry the asymmetry in the calibration week.
// (2) A surrogate that keeps her run structure: her own sequence cut into blocks, each block reversed with probability 1/2.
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
function S(n) {
  let s = 0;
  for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) {
    const m = n[i][j] + n[j][i];
    if (m > 0) s += ((n[i][j] - n[j][i]) ** 2) / m;
  }
  return s;
}
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const n = counts(seq);
const contrib = [];
for (let i = 0; i < K; i++) for (let j = i + 1; j < K; j++) {
  const m = n[i][j] + n[j][i];
  if (m > 0) contrib.push({ pair: `${i}-${j}`, forward_i_to_j: n[i][j], backward_j_to_i: n[j][i], contribution: +(((n[i][j] - n[j][i]) ** 2) / m).toFixed(2) });
}
contrib.sort((a, b) => b.contribution - a.contribution);

function blockReverseSurrogate(rnd, L) {
  const out = [];
  for (let s = 0; s < N; s += L) {
    const block = seq.slice(s, Math.min(N, s + L));
    if (rnd() < 0.5) block.reverse();
    out.push(...block);
  }
  return out;
}
const result = { note: 'exploratory diagnostic on the calibration week; not a registered test', steps: N, S_observed: +S(n).toFixed(2), top_pairs: contrib.slice(0, 8), surrogates: {} };
for (const L of [50, 200]) {
  const rnd = mulberry32(1584600 + L);
  const xs = [];
  for (let r = 0; r < 1000; r++) xs.push(S(counts(blockReverseSurrogate(rnd, L))));
  xs.sort((a, b) => a - b);
  result.surrogates[`block_${L}`] = {
    mean: +(xs.reduce((a, b) => a + b, 0) / xs.length).toFixed(2),
    p95: +xs[Math.floor(0.95 * xs.length)].toFixed(2),
    share_at_or_above_observed: xs.filter(x => x >= S(n)).length / xs.length,
  };
}
console.log(JSON.stringify(result, null, 1));

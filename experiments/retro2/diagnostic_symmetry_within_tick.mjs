// EXPLORATORY robustness check, not a registered test: does the asymmetry survive reversing the step order within each tick?
import { readFileSync } from 'node:fs';
const K = 10;
const cal = JSON.parse(readFileSync(new URL('../wheeler2/data/calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8'));
const seq = [...cal.windows.map(w => w.path).join('')].map(Number);
const steps = JSON.parse(readFileSync(new URL('./export/steps-calibration-2026-11-12T18-to-2026-11-18T18.json', import.meta.url), 'utf8')).steps;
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
let pos = 0;
const ticks = steps.map(([f, t]) => { const len = t - f; const seg = seq.slice(pos, pos + len); pos += len; return seg; });
const reversedWithinTick = ticks.flatMap(seg => seg.slice().reverse());
const tickOrderReversed = ticks.slice().reverse().flat();
console.log(JSON.stringify({
  note: 'exploratory robustness check on the calibration week; not a registered test',
  ticks: ticks.length,
  length_check: pos === seq.length,
  S_as_stored: +S(counts(seq)).toFixed(2),
  S_steps_reversed_within_each_tick: +S(counts(reversedWithinTick)).toFixed(2),
  S_tick_order_reversed: +S(counts(tickOrderReversed)).toFixed(2),
}, null, 1));

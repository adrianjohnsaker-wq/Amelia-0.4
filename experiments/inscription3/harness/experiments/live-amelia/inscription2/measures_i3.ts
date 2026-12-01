/**
 * INSCRIPTION-3 response measures R1 to R7 (Amendment 8). Descriptive: each returns numbers and gates nothing.
 * Inputs are the run outputs of replay_i2.ts. Days are 1-based: the input days are 1 to 7 and the silent day is 8.
 * A hop is coded t*100 + a*10 + b: her directed passage from zone a to zone b at step t.
 * Regimes (proposed in Amendment 8, pending approval): Warp = zones 3 and 6; Plex = zones 0 and 9.
 */
import { dayStart, m2 } from '../inscription1/analyse_i';
import { retention } from './analyse_i2';

const mean = (a: number[]) => { const b = a.filter(Number.isFinite); return b.length ? b.reduce((u, v) => u + v, 0) / b.length : NaN; };
const tOf = (x: number) => Math.floor(x / 100);
const dirOf = (x: number) => `${Math.floor(x / 10) % 10}>${x % 10}`;

/** R1 connections made: directed crossings used for the first time on the input days, per 1,000 steps, and the share of those
 *  still used on the silent day 8 (persistence). */
export function R1(r: any) {
  const d8 = dayStart(r, 8), d9 = dayStart(r, 9);
  const first = new Set<string>();
  const made = new Set<string>();
  for (const x of r.hops) { const t = tOf(x); if (t < d8) { const k = dirOf(x); if (!first.has(k)) { first.add(k); made.add(k); } } }
  const used8 = new Set<string>();
  for (const x of r.hops) { const t = tOf(x); if (t >= d8 && t < d9) used8.add(dirOf(x)); }
  const again = [...made].filter(k => used8.has(k)).length;
  return { made: made.size, madePer1000: d8 > 0 ? (1000 * made.size) / d8 : NaN, persistShare: made.size ? again / made.size : NaN };
}

/** R2 difference: the share of 3-step zone words that are new in each input day (not seen earlier in her path), and the entropy
 *  (bits) of the day's distribution of directed crossings, both averaged over the input days. */
export function R2(r: any) {
  const ends = [0, ...r.daily.map((d: any) => d.tEnd)];
  const seen = new Set<string>();
  const newShare: number[] = [];
  const entropy: number[] = [];
  for (let d = 1; d <= 7; d++) {
    const s = ends[d - 1], e = ends[d];
    const words: string[] = [];
    for (let i = s; i + 3 <= e && i + 3 <= r.path.length; i++) words.push(r.path.slice(i, i + 3));
    if (words.length) newShare.push(words.filter(w => !seen.has(w)).length / words.length);
    for (const w of words) seen.add(w);
    const cnt = new Map<string, number>();
    let n = 0;
    for (const x of r.hops) { const t = tOf(x); if (t >= s && t < e) { const k = dirOf(x); cnt.set(k, (cnt.get(k) ?? 0) + 1); n++; } }
    if (n) { let H = 0; for (const v of cnt.values()) { const p = v / n; H -= p * Math.log2(p); } entropy.push(H); }
  }
  return { newWordShare: mean(newShare), entropyBits: mean(entropy) };
}

/** R3 trace return: the slope of the silent day's shift on the input-day shift, against the twin (INSCRIPTION-2's M1'). */
export function R3(r: any, u: any) { return retention(r, u); }

/** R4 self-initiated share: zone changes that begin with no displacement, no block and no reading written in the 12 steps before. */
export function R4(r: any) {
  const N = r.path.length;
  const mark = new Uint32Array(N + 1);
  for (const p of r.perturb) if (p.t >= 0 && p.t < N) mark[p.t] = 1;
  if (r.block && r.block.t0 >= 0 && r.block.t0 < N) mark[r.block.t0] = 1;
  for (const l of r.log) if (l.t >= 0 && l.t < N) mark[l.t] = 1;
  const pre = new Uint32Array(N + 2);
  for (let i = 0; i <= N; i++) pre[i + 1] = pre[i] + mark[i];
  let total = 0, self = 0;
  for (let t = 1; t < N; t++) {
    if (r.path[t] === r.path[t - 1]) continue;
    total++;
    const lo = Math.max(0, t - 12);
    if (pre[t + 1] - pre[lo] === 0) self++;
  }
  return { transitions: total, selfShare: total ? self / total : NaN };
}

/** R5 goal transitions (CLAUDE.md rule 8), reported as an estimate: restoration steps after the day-9 displacement. The rewritten-span
 *  measure is not part of this design (no rewrite arm). */
export function R5(r: any) { return { restorationSteps: m2(r).steps }; }

/** R6 dose: the share of steps in Warp, and the number and mean length of her Warp runs. No margin; reported beside every arm. */
export function R6(r: any) {
  const isW = (c: string) => c === '3' || c === '6';
  let inW = 0, cur = 0;
  const runs: number[] = [];
  for (const c of r.path as string) { if (isW(c)) { inW++; cur++; } else if (cur) { runs.push(cur); cur = 0; } }
  if (cur) runs.push(cur);
  return { warpShare: inW / r.path.length, warpRuns: runs.length, meanWarpRun: mean(runs) };
}

/** R7 first-passage times: steps from entering one regime until first entering the other; entries never followed are censored. */
export function R7(r: any) {
  const isW = (c: string) => c === '3' || c === '6', isP = (c: string) => c === '0' || c === '9';
  const path = r.path as string, N = path.length;
  const nextIndex = (pred: (c: string) => boolean) => {
    const nx = new Int32Array(N + 1);
    nx[N] = -1;
    for (let i = N - 1; i >= 0; i--) nx[i] = pred(path[i]) ? i : nx[i + 1];
    return nx;
  };
  const nxP = nextIndex(isP), nxW = nextIndex(isW);
  const fpt = (from: (c: string) => boolean, nx: Int32Array) => {
    const times: number[] = [];
    let censored = 0;
    for (let t = 1; t < N; t++) if (from(path[t]) && !from(path[t - 1])) { const f = nx[t + 1]; if (f < 0) censored++; else times.push(f - t); }
    return { n: times.length, meanSteps: mean(times), censored };
  };
  return { warpToPlex: fpt(isW, nxP), plexToWarp: fpt(isP, nxW) };
}

/** All seven measures for one run; R3 needs the twin's run. */
export function allMeasures(r: any, u?: any) {
  return { R1: R1(r), R2: R2(r), R3: u ? R3(r, u) : null, R4: R4(r), R5: R5(r), R6: R6(r), R7: R7(r) };
}

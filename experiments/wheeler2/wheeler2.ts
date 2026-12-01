/**
 * WHEELER-2 machinery (experiments/wheeler2/REGISTRATION.md). Pure functions, no network.
 * Readings of a window's passage (A, B, Warp share), the fixed reference from the calibration windows, the delayed
 * choice from drand, the one-sided Monte Carlo sign test (10^6 seeded patterns, add-one p), and the lag-one check S0.
 * Windows below MIN_STEPS steps, empty windows included, are excluded from every statistic (amendment 1, 1 December 2026).
 * WHEELER-1L's readings gave A = 1 for an empty window and for a 15-step window, so the floor is applied here.
 */
import { createHash } from 'node:crypto';

export const WINDOWS = 48;
export const HOURS = 3;
export const LABEL = 'WHEELER-2';
export const CALIBRATION_START = '2026-11-12T18:00:00Z';
export const STUDY_START = '2026-12-02T00:00:00Z';
export const QUICKNET = '52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971';
export const GENESIS = 1692803367;
export const PERIOD = 3;
export const MC_PATTERNS = 1_000_000;
export const SEEDS = { mcNull: 1584800, typeI: 1584600, planted: 1584700, shuffle: 1584900 };
export const ALPHA = 0.05;
export const TYPE_I_MAX = 0.055;
export const POWER_LEVEL = 0.8;
export const MIN_STEPS = 50; // amendment 1 (1 December 2026): a window with fewer steps is excluded from every statistic

const syz = (z: number) => Math.min(z, 9 - z); // 0::9 -> 0, 1::8 -> 1, 2::7 -> 2, 3::6 -> 3, 4::5 -> 4

export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Window w of a series that opens at `start`: [start + 3(w-1) h, start + 3w h). */
export function windowOf(start: string, w: number) {
  const t0 = Date.parse(start);
  return { from: new Date(t0 + (w - 1) * HOURS * 3600e3), to: new Date(t0 + w * HOURS * 3600e3) };
}

/** The first drand quicknet round at or after the window's end plus 10 minutes. */
export function roundOf(start: string, w: number): number {
  const endS = windowOf(start, w).to.getTime() / 1000;
  return Math.ceil((endS + 600 - GENESIS) / PERIOD) + 1;
}

/** UTC seconds at which drand round r is published. */
export function roundTimeS(r: number): number {
  return GENESIS + (r - 1) * PERIOD;
}

/**
 * A: definiteness, 1 - H / ln 5 over the five syzygies. B: the share of zone changes that go to the syzygetic partner
 * (B = 0 when there is no zone change). Warp share: the share of steps in 3::6. Returns null for a window below MIN_STEPS steps.
 */
export function readings(path: string) {
  if (!/^[0-9]*$/.test(path)) throw new Error('zones must be digits 0-9');
  const steps = path.length;
  if (steps < MIN_STEPS) return null; // excluded from every statistic (amendment 1)
  const z = [...path].map(Number);
  const occ = [0, 0, 0, 0, 0];
  let changes = 0;
  let partner = 0;
  z.forEach((x, i) => {
    occ[syz(x)]++;
    if (i > 0 && z[i - 1] !== x) {
      changes++;
      if (z[i - 1] + x === 9) partner++;
    }
  });
  let H = 0;
  for (const c of occ) if (c > 0) {
    const p = c / steps;
    H -= p * Math.log(p);
  }
  return { steps, A: 1 - H / Math.log(5), B: changes ? partner / changes : 0, changes, warpShare: occ[3] / steps };
}

/** The fixed reference: mean and sample SD of A and B over the calibration windows (no post hoc centring). */
export function reference(rs: Array<{ A: number; B: number }>) {
  const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;
  const sd = (xs: number[], m: number) => Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (xs.length - 1));
  const A = rs.map(r => r.A);
  const B = rs.map(r => r.B);
  const mA = mean(A);
  const mB = mean(B);
  return { n: rs.length, meanA: mA, sdA: sd(A, mA), meanB: mB, sdB: sd(B, mB) };
}

export type Reference = ReturnType<typeof reference>;

export function contrasts(rs: Array<{ A: number; B: number }>, ref: Reference) {
  return rs.map(r => {
    const zA = (r.A - ref.meanA) / ref.sdA;
    const zB = (r.B - ref.meanB) / ref.sdB;
    return { zA, zB, D: zA - zB };
  });
}

/** The delayed choice: +1 (path) if the last byte of SHA-256(randomness bytes || "WHEELER-2:w") is even, -1 if odd. */
export function choiceOf(randomnessHex: string, w: number): 1 | -1 {
  const h = createHash('sha256')
    .update(Buffer.concat([Buffer.from(randomnessHex, 'hex'), Buffer.from(`${LABEL}:${w}`)]))
    .digest();
  return h[h.length - 1] % 2 === 0 ? 1 : -1;
}

/** The sign-flip null: sums of +/- x over N seeded patterns, sorted ascending. */
export function nullSums(x: number[], N = MC_PATTERNS, seed = SEEDS.mcNull): Float64Array {
  const rnd = mulberry32(seed);
  const n = x.length;
  const out = new Float64Array(N);
  for (let k = 0; k < N; k++) {
    let t = 0;
    for (let i = 0; i < n; i++) t += rnd() < 0.5 ? x[i] : -x[i];
    out[k] = t;
  }
  return out.sort();
}

/** One-sided add-one Monte Carlo p = (1 + #{patterns with sum >= T}) / (1 + N). */
export function mcP(sorted: Float64Array, T: number): number {
  const thr = T - 1e-9;
  let lo = 0;
  let hi = sorted.length;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (sorted[mid] < thr) lo = mid + 1;
    else hi = mid;
  }
  return (1 + (sorted.length - lo)) / (1 + sorted.length);
}

export function signTest(signs: number[], x: number[], sorted: Float64Array) {
  const T = signs.reduce((a, s, i) => a + s * x[i], 0);
  return { T, p: mcP(sorted, T) };
}

/** Control: the same test on the observed choices shuffled across windows (seeded). Returns the rejection share. */
export function shuffleControl(signs: number[], x: number[], sorted: Float64Array, sims = 10000, seed = SEEDS.shuffle) {
  const rnd = mulberry32(seed);
  let rej = 0;
  for (let s = 0; s < sims; s++) {
    const p = signs.slice();
    for (let i = p.length - 1; i > 0; i--) {
      const j = Math.floor(rnd() * (i + 1));
      [p[i], p[j]] = [p[j], p[i]];
    }
    if (signTest(p, x, sorted).p <= ALPHA) rej++;
  }
  return rej / sims;
}

/** S0 on the choice sequence: two-sided exact binomial test of equal adjacent pairs against 1/2. Pass if p >= 0.05. */
export function s0LagOne(signs: number[]) {
  const m = signs.length - 1;
  let equal = 0;
  for (let i = 0; i < m; i++) if (signs[i] === signs[i + 1]) equal++;
  const binom = (k: number) => {
    let c = 1;
    for (let i = 1; i <= k; i++) c = (c * (m - k + i)) / i;
    return c;
  };
  const pmf = (k: number) => binom(k) / 2 ** m;
  let low = 0;
  let high = 0;
  for (let k = 0; k <= equal; k++) low += pmf(k);
  for (let k = equal; k <= m; k++) high += pmf(k);
  const p = Math.min(1, 2 * Math.min(low, high));
  return { pairs: m, equal, p, pass: p >= ALPHA };
}

export function pearson(a: number[], b: number[]): number {
  const n = a.length;
  const ma = a.reduce((s, v) => s + v, 0) / n;
  const mb = b.reduce((s, v) => s + v, 0) / n;
  let sab = 0;
  let saa = 0;
  let sbb = 0;
  for (let i = 0; i < n; i++) {
    const da = a[i] - ma;
    const db = b[i] - mb;
    sab += da * db;
    saa += da * da;
    sbb += db * db;
  }
  return sab / Math.sqrt(saa * sbb);
}

/**
 * Step-adjusted definiteness (pre-registered secondary check). A is regressed on the window's step count over the
 * calibration windows only; the fit (a, b) and the residual SD are then fixed. Adjusted z = residual / fixed SD.
 */
export function adjustedFit(rs: Array<{ A: number; steps: number }>) {
  const n = rs.length;
  const mx = rs.reduce((s, r) => s + r.steps, 0) / n;
  const my = rs.reduce((s, r) => s + r.A, 0) / n;
  let sxy = 0;
  let sxx = 0;
  for (const r of rs) {
    sxy += (r.steps - mx) * (r.A - my);
    sxx += (r.steps - mx) ** 2;
  }
  const b = sxy / sxx;
  const a = my - b * mx;
  const ss = rs.reduce((s, r) => s + (r.A - (a + b * r.steps)) ** 2, 0);
  return { a, b, sd: Math.sqrt(ss / (n - 1)) };
}

export function adjustedZ(r: { A: number; steps: number }, fit: { a: number; b: number; sd: number }): number {
  return (r.A - (fit.a + fit.b * r.steps)) / fit.sd;
}

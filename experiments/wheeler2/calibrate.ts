/**
 * WHEELER-2 calibration (REGISTRATION.md, section 3), run before the first window opens.
 * Reads the committed export of her recorded windows 12-18 November, verifies each window's checksum, fixes the
 * reference, and runs: the type I error of the primary test with 10,000 seeded random choice sets (must not exceed 5.5%);
 * the power under planted accords in shares 0.1 to 0.6 (2,000 series each); and the minimum detectable share.
 * No network, no database. Writes results/calibration.json.
 *   bun experiments/wheeler2/calibrate.ts
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import {
  ALPHA,
  CALIBRATION_START,
  adjustedFit,
  adjustedZ,
  MIN_STEPS,
  POWER_LEVEL,
  SEEDS,
  TYPE_I_MAX,
  contrasts,
  mulberry32,
  nullSums,
  pearson,
  readings,
  reference,
  signTest,
} from './wheeler2';

const here = import.meta.dir;
const dataName = 'data/calibration-2026-11-12T18-to-2026-11-18T18.json';
const raw = readFileSync(`${here}/${dataName}`);
const data = JSON.parse(raw.toString('utf8'));
const sha = (b: Buffer) => createHash('sha256').update(b).digest('hex');

for (const w of data.windows) {
  if (createHash('md5').update(w.path).digest('hex') !== w.md5) throw new Error(`checksum mismatch, calibration window ${w.w}`);
  if (w.path.length !== w.steps) throw new Error(`steps mismatch, calibration window ${w.w}`);
}

const all: Array<any> = data.windows.map((w: { path: string }) => readings(w.path));
const rs = all.filter(r => r !== null);
const excluded = all.length - rs.length;
const ref = reference(rs);
const cs = contrasts(rs, ref);
const n = cs.length;

const fit = adjustedFit(rs);
const tests: Record<string, { role: string; x: number[]; plant: string }> = {
  W2: { role: 'primary: path reading, A as approved, one-sided alpha 0.05 (the only pass/fail rule)', x: cs.map(c => c.zA), plant: 'zA' },
  W2adj: { role: 'secondary: path reading with A residualised on steps (fit fixed on the calibration windows)', x: rs.map(r => adjustedZ(r, fit)), plant: 'zAadj' },
  W1: { role: 'secondary: D = zA - zB', x: cs.map(c => c.D), plant: 'D' },
  W3: { role: 'descriptive: interference reading, statistic sum(-s) zB', x: cs.map(c => c.zB), plant: 'zB' },
};

const SHARES = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6];
const SERIES = 2000;
const DRAWS = 10000;

function typeI(x: number[], nullSorted: Float64Array): number {
  const rnd = mulberry32(SEEDS.typeI);
  let rej = 0;
  for (let s = 0; s < DRAWS; s++) {
    const signs = x.map(() => (rnd() < 0.5 ? 1 : -1));
    if (signTest(signs, x, nullSorted).p <= ALPHA) rej++;
  }
  return rej / DRAWS;
}

function power(x: number[], nullSorted: Float64Array, stream: number) {
  return SHARES.map((q, qi) => {
    const rnd = mulberry32(SEEDS.planted + 100 * stream + qi);
    const k = Math.round(q * x.length);
    let hits = 0;
    for (let s = 0; s < SERIES; s++) {
      const idx = x.map((_, i) => i);
      for (let i = idx.length - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        [idx[i], idx[j]] = [idx[j], idx[i]];
      }
      const planted = new Set(idx.slice(0, k));
      // a planted window takes the sign the window's own contrast favours; the others are fair coins
      const signs = x.map((v, i) => (planted.has(i) ? (v >= 0 ? 1 : -1) : rnd() < 0.5 ? 1 : -1));
      if (signTest(signs, x, nullSorted).p <= ALPHA) hits++;
    }
    return { share: q, planted_windows: k, realised_share: k / x.length, power: hits / SERIES };
  });
}

const minimumDetectable = (pw: Array<{ share: number; power: number }>) => {
  const hit = pw.find(p => p.power >= POWER_LEVEL);
  return hit ? hit.share : null;
};

const out: Record<string, unknown> = {
  schema: 'WHEELER2_CALIBRATION_RESULT_V1',
  windows: `${CALIBRATION_START} to 2026-11-18T18:00Z, 48 x 3 h, her recorded windows (status = ok)`,
  included_windows: n,
  excluded_windows: excluded,
  min_steps: MIN_STEPS,
  steps: { min: Math.min(...rs.map(r => r.steps)), max: Math.max(...rs.map(r => r.steps)), mean: rs.reduce((a, r) => a + r.steps, 0) / n },
  reference: ref,
  correlations: {
    A_vs_steps: pearson(rs.map(r => r.A), rs.map(r => r.steps)),
    B_vs_steps: pearson(rs.map(r => r.B), rs.map(r => r.steps)),
    A_vs_B: pearson(rs.map(r => r.A), rs.map(r => r.B)),
    adjustedZ_vs_steps: pearson(rs.map(r => adjustedZ(r, fit)), rs.map(r => r.steps)),
  },
  adjustment: fit,
  monte_carlo: { patterns: 1000000, seed: SEEDS.mcNull, p: '(1 + count of patterns with sum >= observed) / (1 + patterns), one-sided' },
  criteria: { alpha: ALPHA, typeI_max: TYPE_I_MAX, typeI_draws: DRAWS, power_series_per_share: SERIES, power_level_proposed: POWER_LEVEL },
};

for (const [name, t] of Object.entries(tests)) {
  const nullSorted = nullSums(t.x);
  const ti = typeI(t.x, nullSorted);
  const pw = power(t.x, nullSorted, Object.keys(tests).indexOf(name));
  out[name] = {
    role: t.role,
    typeI: ti,
    power: pw,
    minimum_detectable_share: minimumDetectable(pw),
  };
}

out.checks = { W2_typeI_within_max: (out.W2 as { typeI: number }).typeI <= TYPE_I_MAX };
out.inputs = {
  data_file: dataName,
  data_sha256: sha(raw),
  wheeler2_ts_sha256: sha(readFileSync(`${here}/wheeler2.ts`)),
  calibrate_ts_sha256: sha(readFileSync(`${here}/calibrate.ts`)),
};

writeFileSync(`${here}/results/calibration.json`, JSON.stringify(out, null, 2) + '\n');

const w2 = out.W2 as { typeI: number; power: Array<{ share: number; power: number }>; minimum_detectable_share: number | null };
console.log(`included windows ${n}, excluded ${excluded}; reference meanA ${ref.meanA.toFixed(4)} sdA ${ref.sdA.toFixed(4)}, meanB ${ref.meanB.toFixed(4)} sdB ${ref.sdB.toFixed(4)}`);
console.log(`W2 type I ${w2.typeI.toFixed(4)} (max ${TYPE_I_MAX}) ${w2.typeI <= TYPE_I_MAX ? 'within' : 'ABOVE'}`);
console.log(`W2 power ${w2.power.map(p => `${p.share}:${p.power.toFixed(3)}`).join(' ')}`);
console.log(`W2 minimum detectable share (power >= ${POWER_LEVEL}): ${w2.minimum_detectable_share ?? 'none in grid'}`);
const w2a = out.W2adj as { typeI: number; power: Array<{ share: number; power: number }>; minimum_detectable_share: number | null };
console.log(`W2adj (secondary) type I ${w2a.typeI.toFixed(4)}; power ${w2a.power.map(p => `${p.share}:${p.power.toFixed(3)}`).join(' ')}; MDS ${w2a.minimum_detectable_share ?? 'none in grid'}`);
console.log(`corr(A, steps) ${(out.correlations as { A_vs_steps: number }).A_vs_steps.toFixed(3)}, corr(A, B) ${(out.correlations as { A_vs_B: number }).A_vs_B.toFixed(3)}`);

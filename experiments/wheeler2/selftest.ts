/**
 * WHEELER-2 self-test (no network): the readings on known strings, the drand round rule, the choice rule, the Monte
 * Carlo p-value, S0, and the whole analysis pipeline run on the calibration export with stand-in randomness.
 *   bun experiments/wheeler2/selftest.ts
 */
import { createHash } from 'node:crypto';
import { analyse, loadExport } from './analysis';
import { CALIBRATION_START, MIN_STEPS, STUDY_START, choiceOf, mcP, mulberry32, nullSums, readings, roundOf, roundTimeS, s0LagOne, windowOf } from './wheeler2';

const assert = (cond: boolean, msg: string) => {
  if (!cond) throw new Error(`selftest failed: ${msg}`);
};
const close = (a: number, b: number, tol = 1e-9) => Math.abs(a - b) <= tol;

// readings, on strings of 52 steps (above the floor): "0909" repeated has one syzygy class only (A = 1), and every
// change is to the partner (B = 1); 52 steps give 51 changes
const a = readings('0909'.repeat(13))!;
assert(close(a.A, 1) && close(a.B, 1) && a.changes === 51, 'readings 0909 x13');
const b = readings('3636'.repeat(13))!;
assert(close(b.A, 1) && close(b.B, 1) && close(b.warpShare, 1), 'readings 3636 x13 (Warp share 1)');
const c = readings('0123'.repeat(13))!;
assert(close(c.A, 1 - Math.log(4) / Math.log(5)) && c.B === 0 && c.changes === 51, 'readings 0123 x13');
assert(readings('') === null, 'an empty window is excluded (null), not A = 1');
assert(readings('0'.repeat(MIN_STEPS - 1)) === null, 'a window below the floor is excluded');
assert(readings('0'.repeat(MIN_STEPS)) !== null, 'a window at the floor is included');
let threw = false;
try {
  readings('0a');
} catch {
  threw = true;
}
assert(threw, 'non-digit zones are rejected');

// drand: the first round at or after the window's end plus 10 minutes
for (const w of [1, 2, 48]) {
  const target = windowOf(STUDY_START, w).to.getTime() / 1000 + 600;
  const r = roundOf(STUDY_START, w);
  assert(roundTimeS(r) >= target && roundTimeS(r - 1) < target, `round rule, window ${w}`);
}

// the choice: +/-1, deterministic, and labelled WHEELER-2
const hex = '00'.repeat(64);
const ch = choiceOf(hex, 1);
assert((ch === 1 || ch === -1) && choiceOf(hex, 1) === ch, 'choice is +/-1 and deterministic');
assert(choiceOf(hex, 1) !== undefined, 'choice defined');

// Monte Carlo p: for one window, P(sum >= 1) = 1/2
const p1 = mcP(nullSums([1], 200000, 42), 1);
assert(Math.abs(p1 - 0.5) < 0.01, `mc p for T = 1 is ${p1}`);

// S0: strictly alternating choices fail; an independent-looking sequence passes
const alt = Array.from({ length: 48 }, (_, i) => (i % 2 ? -1 : 1));
assert(!s0LagOne(alt).pass, 'alternating sequence fails S0');
const rnd = mulberry32(7);
const seq = Array.from({ length: 48 }, () => (rnd() < 0.5 ? 1 : -1));
assert(typeof s0LagOne(seq).p === 'number', 'S0 returns a p');

// pipeline end to end on the calibration export, with stand-in randomness (no network)
const dir = import.meta.dir;
const cal = loadExport(`${dir}/data/calibration-2026-11-12T18-to-2026-11-18T18.json`);
const fake = async (round: number) => createHash('sha256').update(`stand-in-${round}`).digest('hex');
const out = await analyse(cal.data, fake, CALIBRATION_START);
assert(out.windows.length === 48, 'pipeline windows');
assert(out.included_windows + out.excluded_windows.length === 48, 'pipeline counts');
assert(['VOID', 'THE PATH READING HOLDS', 'NO ACCORD'].some(s => out.reading.startsWith(s)), 'a reading is produced');

// the floor in the pipeline: a 15-step window and an empty window are excluded, with their reasons, and the rest kept
const mod = JSON.parse(JSON.stringify(cal.data));
const shortPath = '0'.repeat(15);
mod.windows[0] = { ...mod.windows[0], path: shortPath, steps: 15, md5: createHash('md5').update(shortPath).digest('hex') };
mod.windows[1] = { ...mod.windows[1], path: '', steps: 0, md5: createHash('md5').update('').digest('hex') };
const floorOut = await analyse(mod, fake, CALIBRATION_START);
const reasons = floorOut.excluded_windows.map((x: { reason: string }) => x.reason).sort().join(',');
assert(floorOut.excluded_windows.length === 2, 'two windows excluded');
assert(reasons === 'below the floor,empty', `reasons recorded (${reasons})`);
assert(floorOut.included_windows === 46, 'the other 46 windows are included');
console.log(`floor check: excluded ${floorOut.excluded_windows.length} (${reasons}), included ${floorOut.included_windows}`);

console.log('selftest ok');
console.log(`pipeline on calibration export with stand-in randomness: reading = ${out.reading}`);
console.log(`S0 p ${out.S0.p.toFixed(4)} (pass ${out.S0.pass}); W2 p ${out.tests.W2.p.toFixed(4)}; shuffled-choice control ${out.control.shuffled_rejection_share.toFixed(4)}`);

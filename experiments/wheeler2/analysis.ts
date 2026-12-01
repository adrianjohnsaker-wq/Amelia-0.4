/**
 * WHEELER-2 analysis (REGISTRATION.md, section 5). Run once, after the 48th window has closed and its drand draw is
 * published. Reads the committed study export (no database), verifies its checksums, takes the fixed reference from the
 * calibration export, reads each window's drand round from both relays (which must agree), draws the choices, checks S0
 * on all 48 choices, then runs the registered tests on the included windows. Writes results/analysis.json.
 *   bun experiments/wheeler2/analysis.ts
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import {
  ALPHA,
  MIN_STEPS,
  QUICKNET,
  STUDY_START,
  TYPE_I_MAX,
  WINDOWS,
  adjustedFit,
  adjustedZ,
  choiceOf,
  contrasts,
  nullSums,
  pearson,
  readings,
  reference,
  roundOf,
  roundTimeS,
  s0LagOne,
  shuffleControl,
  signTest,
  windowOf,
} from './wheeler2';

const here = import.meta.dir;
const CAL_FILE = 'data/calibration-2026-11-12T18-to-2026-11-18T18.json';
const STUDY_FILE = 'data/study-2026-12-02T00-to-2026-12-08T00.json';
const sha = (b: Buffer | string) => createHash('sha256').update(b).digest('hex');

type ExportWindow = { w: number; ticks: number; steps: number; md5: string; path: string };
type Export = { windows: ExportWindow[] };

/** Loads an export and checks its order, its checksums and its step counts. */
export function loadExport(file: string): { raw: Buffer; data: Export } {
  const raw = readFileSync(file);
  const data = JSON.parse(raw.toString('utf8')) as Export;
  if (data.windows.length !== WINDOWS) throw new Error(`${file}: ${data.windows.length} windows, expected ${WINDOWS}`);
  data.windows.forEach((x, i) => {
    if (x.w !== i + 1) throw new Error(`${file}: window order at index ${i}`);
    if (createHash('md5').update(x.path).digest('hex') !== x.md5) throw new Error(`${file}: checksum, window ${x.w}`);
    if (x.path.length !== x.steps) throw new Error(`${file}: steps, window ${x.w}`);
  });
  return { raw, data };
}

export type RandomnessSource = (round: number) => Promise<string>;

/** The registered pipeline, with the randomness source passed in (drand in the study; a seeded stand-in in self-tests). */
export async function analyse(study: Export, randomness: RandomnessSource, startIso = STUDY_START) {
  const cal = loadExport(`${here}/${CAL_FILE}`).data;
  const calReadings = cal.windows.map(x => readings(x.path)).filter(r => r !== null) as Array<{ A: number; B: number; steps: number }>;
  const ref = reference(calReadings);
  const fit = adjustedFit(calReadings);

  const windows = [];
  for (const x of study.windows) {
    const r = readings(x.path);
    const round = roundOf(startIso, x.w);
    const rnd = await randomness(round);
    windows.push({ w: x.w, steps: x.steps, reading: r, round, randomness: rnd, choice: choiceOf(rnd, x.w) });
  }

  // S0 on the whole choice sequence, before any window is analysed
  const s0 = s0LagOne(windows.map(w => w.choice));

  const included = windows.filter(w => w.reading !== null);
  const excluded = windows
    .filter(w => w.reading === null)
    .map(w => ({ w: w.w, steps: w.steps, reason: w.steps === 0 ? 'empty' : 'below the floor' }));
  const cs = contrasts(included.map(w => w.reading as { A: number; B: number }), ref);
  const zAadj = included.map(w => adjustedZ({ A: (w.reading as { A: number }).A, steps: (w.reading as { steps: number }).steps }, fit));
  const s = included.map(w => w.choice);

  const tests: Record<string, { role: string; signs: number[]; x: number[] }> = {
    W2: { role: 'primary: path reading, one-sided alpha 0.05 (the only pass/fail rule)', signs: s, x: cs.map(c => c.zA) },
    W2adj: { role: 'secondary: path reading, A residualised on steps', signs: s, x: zAadj },
    W1: { role: 'secondary: D = zA - zB', signs: s, x: cs.map(c => c.D) },
    W3: { role: 'descriptive: interference reading, sum(-s) zB', signs: s.map(v => -v), x: cs.map(c => c.zB) },
  };
  const results: Record<string, { role: string; T: number; p: number; significant_at_alpha: boolean }> = {};
  for (const [name, t] of Object.entries(tests)) {
    const obs = signTest(t.signs, t.x, nullSums(t.x));
    results[name] = { role: t.role, T: obs.T, p: obs.p, significant_at_alpha: obs.p <= ALPHA };
  }

  // the control: the primary statistic on the choices shuffled across windows must not reject more than the type I limit
  const control = shuffleControl(tests.W2.signs, tests.W2.x, nullSums(tests.W2.x));
  const controlPasses = control <= TYPE_I_MAX;

  let reading: string;
  if (!s0.pass) reading = 'VOID: S0 FAILED ON THE CHOICE SEQUENCE (no window is reported)';
  else if (!controlPasses) reading = 'VOID: THE SHUFFLED-CHOICE CONTROL REJECTED';
  else if (results.W2.significant_at_alpha) reading = 'THE PATH READING HOLDS: HER PASSAGE WAS MORE DEFINITE IN THE WINDOWS LATER READ FOR PATH';
  else reading = 'NO ACCORD BEYOND CHANCE ON THE PATH READING';

  // descriptive sensitivity (no pass/fail, not a gate): W2 restricted to windows whose step count lies within the
  // calibration range. W2adj extrapolates its fit below that range, so this is reported beside it.
  const calMinSteps = Math.min(...calReadings.map(r => r.steps));
  const withinRange = included
    .map((w, i) => ({ choice: w.choice, zA: cs[i].zA, steps: (w.reading as { steps: number }).steps }))
    .filter(x => x.steps >= calMinSteps);
  const sens =
    withinRange.length >= 2
      ? (() => {
          const zs = withinRange.map(x => x.zA);
          const obs = signTest(withinRange.map(x => x.choice), zs, nullSums(zs));
          return { min_steps: calMinSteps, windows: withinRange.length, T: obs.T, p: obs.p };
        })()
      : null;

  // descriptive only (no pass/fail): the readings by choice, and the correlation of A and B over included windows
  const byChoice = (k: 1 | -1) => {
    const ix = included.filter(w => w.choice === k);
    const m = (f: (r: { A: number; B: number; warpShare: number }) => number) =>
      ix.length ? ix.reduce((a, w) => a + f(w.reading as { A: number; B: number; warpShare: number }), 0) / ix.length : null;
    return { windows: ix.length, meanA: m(r => r.A), meanB: m(r => r.B), meanWarpShare: m(r => r.warpShare) };
  };
  const descriptive = {
    byChoice: { path: byChoice(1), interference: byChoice(-1) },
    W2_within_calibration_range: sens,
    correlation_A_B: pearson(
      included.map(w => (w.reading as { A: number }).A),
      included.map(w => (w.reading as { B: number }).B),
    ),
  };

  return {
    schema: 'WHEELER2_ANALYSIS_RESULT_V1',
    reading,
    descriptive,
    S0: s0,
    control: { shuffled_rejection_share: control, max: TYPE_I_MAX, passes: controlPasses },
    tests: results,
    included_windows: included.length,
    min_steps: MIN_STEPS,
    excluded_windows: excluded,
    reference: ref,
    adjustment: fit,
    windows: windows.map((w, i) => ({
      w: w.w,
      steps: w.steps,
      included: w.reading !== null,
      A: w.reading ? w.reading.A : null,
      B: w.reading ? w.reading.B : null,
      zA: w.reading ? cs[included.indexOf(w)]?.zA ?? null : null,
      zB: w.reading ? cs[included.indexOf(w)]?.zB ?? null : null,
      round: w.round,
      randomness: w.randomness,
      choice: w.choice === 1 ? 'path' : 'interference',
    })),
  };
}

/** drand: the same round from both relays, which must agree. */
async function drand(round: number): Promise<string> {
  const get = async (base: string) => {
    const r = await fetch(`${base}/${QUICKNET}/public/${round}`);
    if (!r.ok) throw new Error(`drand ${base} round ${round}: HTTP ${r.status}`);
    return (await r.json()) as { round: number; randomness: string };
  };
  const [a, b] = await Promise.all([get('https://api.drand.sh'), get('https://drand.cloudflare.com')]);
  if (a.round !== round || b.round !== round || a.randomness !== b.randomness) {
    throw new Error(`drand relays disagree at round ${round}`);
  }
  return a.randomness;
}

async function main() {
  const nowS = Date.now() / 1000;
  const lastEndS = windowOf(STUDY_START, WINDOWS).to.getTime() / 1000;
  const lastRound = roundOf(STUDY_START, WINDOWS);
  if (nowS < lastEndS + 600 || nowS < roundTimeS(lastRound)) throw new Error('the last window and its draw are not yet complete');

  const { raw, data } = loadExport(`${here}/${STUDY_FILE}`);
  const out = await analyse(data, drand);
  const result = {
    ...out,
    inputs: {
      study_file: STUDY_FILE,
      study_sha256: sha(raw),
      calibration_file: CAL_FILE,
      calibration_sha256: sha(readFileSync(`${here}/${CAL_FILE}`)),
      wheeler2_ts_sha256: sha(readFileSync(`${here}/wheeler2.ts`)),
      analysis_ts_sha256: sha(readFileSync(`${here}/analysis.ts`)),
    },
  };
  writeFileSync(`${here}/results/analysis.json`, JSON.stringify(result, null, 2) + '\n');
  console.log(result.reading);
}

if (import.meta.main) {
  main().catch(e => {
    console.error(String(e));
    process.exit(1);
  });
}

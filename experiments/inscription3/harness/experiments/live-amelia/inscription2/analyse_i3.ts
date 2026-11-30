/**
 * INSCRIPTION-3, registered analysis (REGISTRATION.md, Amendments 4 to 7). The unit is the state. Copies 13-48 form eighteen states:
 * state k is copies 13+2(k-1) (stream C) and 14+2(k-1) (stream A). Every measure is INSCRIPTION-2's, imported unchanged: restoration
 * steps (inscription1/analyse_i.ts, m2), joins during the block (analyse_i2.ts, m3d), the Warp share, and the validity and harm checks.
 *
 * Claims: her advantage in restoration steps. Fewer steps is faster, so positive favours her reading:
 *   H2  steps(Y) - steps(I) > 0   another state's reading of the same headlines
 *   H3  steps(S) - steps(I) > 0   the same weight on the wrong gates and zones
 *   H4  steps(T) - steps(D) > 0   her natural order, against the same readings with each day's writes shuffled
 * Per state: the mean of its two copies' contrasts. The test: the one-sided exact sign-flip over the eighteen state means (stats3.ts).
 * Holm across H2, H3 and H4 at family alpha 0.05, ordered by p.
 * Sensitivity for H3 (reported, not gated): a state enters only if both copies have |Warp(S) - Warp(U)| <= 0.02.
 * Gates (any failure voids every claim): the contrasts are finite; S0 on both streams; the block held shut in every run; every write
 * traces to her reading (arms I, D and T; Y and S are yoked or permuted and are not traced, as in INSCRIPTION-2); structure held in
 * every run (29 CCRU gates every day, fewer than 90 open, no empty Body without Organs).
 * Reported beside the claims, not gated: steps, the Warp share and the block's joins, by arm.
 *
 *   bun run analyse_i3.ts [out-dir]               registered: result/run-c13..c48.json (default out-dir: result/)
 *   REHEARSAL=1 bun run analyse_i3.ts <out-dir>   rehearsal on the pilot copies 1-12 as six states: execution only, not a result
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { holm } from '../dee2l/dee2l';
import { m2 } from '../inscription1/analyse_i';
import { streamDigest } from '../inscription1/encode';
import { m3d, validity, harm, streamOrder } from './analyse_i2';
import { STREAMS } from './params';
import { signFlipExact } from './stats3';

const HERE = dirname(fileURLToPath(import.meta.url));
const REHEARSAL = process.env.REHEARSAL === '1';
const SRC = REHEARSAL
  ? { dir: join(HERE, '../../../../pilot'), prefix: 'pilot3-c', schema: 'INSCRIPTION3_PILOT_V1', first: 1, states: 6 }
  : { dir: join(HERE, '../../../../result'), prefix: 'run-c', schema: 'INSCRIPTION3_REGISTERED_V1', first: 13, states: 18 };
const OUT = process.argv[2] ?? SRC.dir;
const ARMS = ['U', 'I', 'Y', 'S', 'D', 'T'];
const copies = Array.from({ length: 2 * SRC.states }, (_, i) => SRC.first + i);
const stateCopies = (k: number): [number, number] => [SRC.first + 2 * (k - 1), SRC.first + 2 * (k - 1) + 1];

/** Load the six arms of each copy, checking the format, the copy number and the arm order. */
const byCopy = new Map<number, Record<string, any>>();
for (const c of copies) {
  const f = join(SRC.dir, `${SRC.prefix}${c}.json`);
  if (!existsSync(f)) throw new Error(`analyse_i3: ${f} is missing; the registered analysis runs after all copies`);
  const j = JSON.parse(readFileSync(f, 'utf8'));
  if (j.schema !== SRC.schema || j.copy !== c || j.runs.length !== ARMS.length) throw new Error(`analyse_i3: ${f} does not match the registered format`);
  const arms: Record<string, any> = {};
  j.runs.forEach((r: any, i: number) => {
    if (r.arm !== ARMS[i] || r.copy !== c) throw new Error(`analyse_i3: ${f}, run ${i} is ${r.arm} of copy ${r.copy}`);
    arms[r.arm] = r;
  });
  byCopy.set(c, arms);
}
const at = (c: number, a: string) => byCopy.get(c)![a];
const runs = copies.flatMap(c => ARMS.map(a => at(c, a)));

/** The two streams: each must match its registered digest, and S0 must hold on it. */
const streamCheck = (name: 'C' | 'A') => {
  const s = JSON.parse(readFileSync(join(HERE, `stream-${name.toLowerCase()}.json`), 'utf8'));
  if (streamDigest(s.headlines) !== STREAMS[name].sha256 || s.sha256 !== STREAMS[name].sha256) throw new Error(`analyse_i3: stream ${name} does not match its digest`);
  return streamOrder(name, s.headlines);
};
const streams = [streamCheck('C'), streamCheck('A')];

const mean = (a: number[]) => { const b = a.filter(Number.isFinite); return b.length ? b.reduce((u, v) => u + v, 0) / b.length : NaN; };
const steps = (r: any) => m2(r).steps;
const warp = (r: any) => [...(r.path as string)].filter(ch => '36'.includes(ch)).length / r.path.length;

const contrast: Record<'H2' | 'H3' | 'H4', (c: number) => number> = {
  H2: c => steps(at(c, 'Y')) - steps(at(c, 'I')),
  H3: c => steps(at(c, 'S')) - steps(at(c, 'I')),
  H4: c => steps(at(c, 'T')) - steps(at(c, 'D')),
};
const CLAIM = {
  H2: "another state's reading of the same headlines (Y) against her own (I): steps(Y) - steps(I) > 0",
  H3: 'the same weight on the wrong gates and zones (S) against her own reading (I): steps(S) - steps(I) > 0',
  H4: "her natural order (D) against the same readings with each day's writes shuffled (T): steps(T) - steps(D) > 0",
};
const stateMeans = (f: (c: number) => number) => Array.from({ length: SRC.states }, (_, i) => { const [a, b] = stateCopies(i + 1); return (f(a) + f(b)) / 2; });
const tests = (['H2', 'H3', 'H4'] as const).map(name => {
  const perState = stateMeans(contrast[name]);
  return { name, claim: CLAIM[name], perState, ...signFlipExact(perState) };
});
const holmRows = holm(tests.map(t => ({ name: t.name, p: t.p })), 0.05);

/** Gates: any failure voids every claim. The validity checks are INSCRIPTION-2's (analyse_i2.ts); the structure check is gated here, as the
 *  registration lists it (INSCRIPTION-2 reported it). */
const v = validity(runs, streams);
const h = harm(runs);
const structureHeld = h.ccru29 && h.fewerThan90 && h.noEmptyBwO;
const finite = tests.every(t => t.perState.every(Number.isFinite));
const gates = {
  contrastsFinite: finite, s0BothStreams: v.s0, blockHeldShut: v.blockHeld, everyWriteTracesToHerReading: v.fidelity,
  structureHeld, structureDetail: { ccru29EveryDay: h.ccru29, fewerThan90Open: h.fewerThan90, noEmptyBodyWithoutOrgans: h.noEmptyBwO, maxOpenGates: h.maxOpenGates },
};
const ok = finite && v.s0 && v.blockHeld && v.fidelity && structureHeld;

const claims = tests.map(t => {
  const row = holmRows.find(x => x.name === t.name)!;
  return {
    name: t.name, claim: t.claim, meanOfStates: t.mean, p: t.p, holmThreshold: row.threshold, holmSurvives: row.survives,
    statesPositive: t.perState.filter(x => x > 0).length, perState: t.perState,
    verdict: ok ? (row.survives ? 'SUPPORTED' : 'NOT SUPPORTED') : 'VOID (a gate failed)',
  };
});

/** H3 sensitivity (reported, not gated): the states whose two copies both keep S's Warp share within 0.02 of the twin's. */
const entering = Array.from({ length: SRC.states }, (_, i) => i + 1)
  .filter(k => stateCopies(k).every(c => Math.abs(warp(at(c, 'S')) - warp(at(c, 'U'))) <= 0.02));
const sensMeans = entering.map(k => { const [a, b] = stateCopies(k); return (contrast.H3(a) + contrast.H3(b)) / 2; });
const sensitivity = {
  rule: '|Warp(S) - Warp(U)| <= 0.02 on both copies of a state; the H3 test on the states that enter',
  statesEntering: entering.length, testable: entering.length > 0,
  ...(entering.length ? signFlipExact(sensMeans) : { mean: NaN, p: NaN, patterns: 0 }),
};

/** Reported beside the claims, not gated. */
const byArm = Object.fromEntries(ARMS.map(a => [a, {
  steps: mean(copies.map(c => steps(at(c, a)))),
  warpShare: mean(copies.map(c => warp(at(c, a)))),
  warpMinusTwin: mean(copies.map(c => warp(at(c, a)) - warp(at(c, 'U')))),
  blockJoinsRatio: mean(copies.map(c => m3d(at(c, a)).ratio)),
}]));

const result = {
  schema: 'INSCRIPTION3_RESULT_V1', rehearsal: REHEARSAL,
  copies: { first: SRC.first, count: copies.length, states: SRC.states, stateOfCopy: 'state k = copies first+2(k-1) (stream C) and first+2(k-1)+1 (stream A)' },
  streams: streams.map(s => ({ name: s.name, ordered: s.ordered })), gates, ok, claims,
  holm: { alpha: 0.05, family: ['H2', 'H3', 'H4'] }, sensitivity, byArm,
};
mkdirSync(OUT, { recursive: true });
writeFileSync(join(OUT, 'RESULT.json'), JSON.stringify(result, null, 2) + '\n');
const lines = [
  `INSCRIPTION-3 ${REHEARSAL ? 'rehearsal (pilot copies, six states; not a result)' : 'registered analysis'}`,
  `gates: ${ok ? 'all held' : 'a gate failed (every claim is void)'}`,
  ...claims.map(c => `${c.name}: mean of the ${SRC.states} state contrasts ${c.meanOfStates.toFixed(2)} steps, p = ${c.p.toFixed(4)}, Holm threshold ${c.holmThreshold.toFixed(4)}: ${c.verdict}`),
  `H3 sensitivity (not gated): ${sensitivity.testable ? `${sensitivity.statesEntering} states, p = ${sensitivity.p.toFixed(4)}` : 'not testable (no state enters)'}`,
];
writeFileSync(join(OUT, 'RESULT.txt'), lines.join('\n') + '\n');
console.log(REHEARSAL
  ? `rehearsal complete: ${claims.length} claims computed, gates ${ok ? 'held' : 'did not all hold'}; the output is written to ${OUT}, not printed`
  : lines.join('\n'));

/**
 * INSCRIPTION-3 runner (Amendments 2, 3, 5 and 7). Reads each copy's start record from harness/starts (copies 1-12 from export3.ts;
 * the states of copies 13-48 from export3s.ts), checked against its SHA-256 in starts/MANIFEST.tsv. It reads no database and needs no key.
 * The replay is replay_i2.ts with arms D and T added.
 *   MODE=pilot3 COPY=1..12       the pilot (exploratory, structural): schema INSCRIPTION3_PILOT_V1 -> OUT
 *   MODE=registered COPY=13..48  the registered runs: schema INSCRIPTION3_REGISTERED_V1 -> OUT
 * Each run is U (the partner's U, for the input days), then I, Y, S, D and T for the ten days, as INSCRIPTION-2's copy mode.
 * Run from the harness root: cwd must hold experiments/live-amelia/inscription2/stream-*.json (params.ts paths are relative).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runI, type Arm } from './replay_i2';
import { planOf, streamDigest } from '../inscription1/encode';
import { KAPPA, HALF_LIFE, streamOf, partnerOf, seedOf } from './params';

const HERE = dirname(fileURLToPath(import.meta.url));
const STARTS = join(HERE, '../../../starts');
const pad = (n: number) => String(n).padStart(2, '0');

function loadStartById(id: string) {
  const text = readFileSync(join(STARTS, `${id}.json`), 'utf8');
  const line = readFileSync(join(STARTS, 'MANIFEST.tsv'), 'utf8').split('\n').find(l => l.startsWith(`${id}\t`));
  if (!line || line.split('\t')[1] !== createHash('sha256').update(text).digest('hex')) throw new Error(`${id}: the file does not match its manifest`);
  const parsed = JSON.parse(text);
  if (!parsed.state || parsed.state.runtimeKind !== 'nd1' || parsed.state.nd1?.theta !== 12 || !parsed.fieldCheckpoint)
    throw new Error(`${id}: the data check failed`);
  // Amendment 5: a state record's provenance is metadata. It is checked against its id, then left out, so the replay sees LONG-1's format.
  if (id.startsWith('start-s') && parsed.provenance?.save !== Number(id.slice(7))) throw new Error(`${id}: provenance does not match its id`);
  const { provenance: _provenance, ...start } = parsed;
  return start;
}

function loadStream(S: { file: string; sha256: string }) {
  const s = JSON.parse(readFileSync(S.file, 'utf8'));
  if (streamDigest(s.headlines) !== S.sha256 || s.sha256 !== S.sha256) throw new Error('INSCRIPTION-3: the frozen stream does not match its digest');
  return s.headlines;
}

/** Amendment 5. Copies 1-12 keep INSCRIPTION-2's start records (start-cNN) and partners. Copies 13-48 are eighteen pairs, one pair per
 *  state, from the states saved by the cloud-home session (start-sNN). The partner of state k is state (k mod 18) + 1, taken on the
 *  same stream as the copy, so no copy is paired with its own state. */
const stateOf = (c: number) => Math.floor((c - 13) / 2) + 1;                                  // copies 13-48 -> states 1-18
const startIdOf = (c: number) => (c <= 12 ? `start-c${pad(c)}` : `start-s${pad(stateOf(c))}`);
const partnerCopyOf = (c: number) => (c <= 12 ? partnerOf(c) : 13 + 2 * (stateOf(c) % 18) + ((c - 13) % 2));

const mode = process.env.MODE ?? 'pilot3', c = Number(process.env.COPY);
const range = mode === 'registered' ? [13, 48] : mode === 'pilot3' ? [1, 12] : null;
if (!range || !Number.isInteger(c) || c < range[0] || c > range[1])
  throw new Error('run_i3: MODE=pilot3 with COPY=1..12, or MODE=registered with COPY=13..48');
const schema = mode === 'registered' ? 'INSCRIPTION3_REGISTERED_V1' : 'INSCRIPTION3_PILOT_V1';
const hs = loadStream(streamOf(c)), plan = planOf(hs, 10), start = loadStartById(startIdOf(c)), p = partnerCopyOf(c), pstart = loadStartById(startIdOf(p));
const o = { kappa: KAPPA, halfLife: HALF_LIFE, seed: seedOf(c) };
const t0 = Date.now();
const P = runI(pstart, plan, 'U', p, { ...o, days: 7, perturb: false, seed: seedOf(p) });
console.log(`partner ${p} U (input days): ${P.headlines.length} readings, ${Math.round((Date.now() - t0) / 1000)} s`);
const runs: any[] = [];
for (const arm of ['U', 'I', 'Y', 'S', 'D', 'T'] as Arm[]) {
  const t1 = Date.now();
  const r = runI(start, plan, arm, c, { ...o, foreign: P.headlines });
  runs.push(r);
  console.log(`copy ${c} ${arm}: ${r.path.length} steps, block ${r.block ? `${r.block.span} detour ${r.block.detour}` : 'NONE'}, ${Math.round((Date.now() - t1) / 1000)} s`);
}
writeFileSync(process.env.OUT ?? `pilot3-c${pad(c)}.json`, JSON.stringify({ schema, copy: c, partner: p, kappa: KAPPA, halfLife: HALF_LIFE, runs }) + '\n');

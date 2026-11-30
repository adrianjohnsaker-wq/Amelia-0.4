/**
 * INSCRIPTION-3 pilot runner (Amendments 2 and 3). Reads each copy's start record from harness/starts (written once by export3.ts,
 * SHA-256 in starts/MANIFEST.tsv). It reads no database and needs no key. The replay is replay_i2.ts with arms D and T added.
 *   MODE=pilot3 COPY=n   U (the partner's U, for the input days), then I, Y, S, D and T for the ten days, as INSCRIPTION-2's copy mode
 *                        -> OUT. Structural output only: no registered measure is computed here.
 * Run from the harness root: cwd must hold experiments/live-amelia/inscription2/stream-*.json (params.ts paths are relative).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runI, type Arm } from './replay_i2';
import { planOf, streamDigest } from '../inscription1/encode';
import { KAPPA, HALF_LIFE, STREAMS, streamOf, partnerOf, seedOf } from './params';

const HERE = dirname(fileURLToPath(import.meta.url));
const STARTS = join(HERE, '../../../starts');
const pad = (n: number) => String(n).padStart(2, '0');

function loadStart(c: number) {
  const id = `start-c${pad(c)}`;
  const text = readFileSync(join(STARTS, `${id}.json`), 'utf8');
  const line = readFileSync(join(STARTS, 'MANIFEST.tsv'), 'utf8').split('\n').find(l => l.startsWith(`${id}\t`));
  if (!line || line.split('\t')[1] !== createHash('sha256').update(text).digest('hex')) throw new Error(`${id}: the file does not match its manifest`);
  const start = JSON.parse(text);
  if (!start.state || start.state.runtimeKind !== 'nd1' || start.state.nd1?.theta !== 12 || !start.fieldCheckpoint)
    throw new Error(`${id}: the data check failed`);
  return start;
}

function loadStream(S: { file: string; sha256: string }) {
  const s = JSON.parse(readFileSync(S.file, 'utf8'));
  if (streamDigest(s.headlines) !== S.sha256 || s.sha256 !== S.sha256) throw new Error('INSCRIPTION-3: the frozen stream does not match its digest');
  return s.headlines;
}

const mode = process.env.MODE ?? 'pilot3', c = Number(process.env.COPY);
if (mode !== 'pilot3' || !Number.isInteger(c) || c < 1 || c > 12) throw new Error('run_i3: MODE=pilot3 and COPY=1..12 (the copies with start records)');
const hs = loadStream(streamOf(c)), plan = planOf(hs, 10), start = loadStart(c), p = partnerOf(c), pstart = loadStart(p);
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
writeFileSync(process.env.OUT ?? `pilot3-c${pad(c)}.json`, JSON.stringify({ schema: 'INSCRIPTION3_PILOT_V1', copy: c, partner: p, kappa: KAPPA, halfLife: HALF_LIFE, runs }) + '\n');

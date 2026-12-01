/**
 * INSCRIPTION-3 runner (Amendments 2, 3, 5, 7 and 8). Each copy's start record comes from harness/starts (copies 1-12 from export3.ts;
 * the states of copies 13-48 from export3s.ts), checked against its SHA-256 in starts/MANIFEST.tsv. It reads no database and needs no key.
 * The replay is replay_i2.ts: arms D and T (Amendment 2), and C and N (Amendment 8).
 *   MODE=pilot3 COPY=1..12        exploratory pilot, six arms, ten days: INSCRIPTION3_PILOT_V1
 *   MODE=short COPY=1..2          short exploratory run, seven arms, three days (Amendment 8; CLAUDE.md rule 5): INSCRIPTION3_SHORT_V1
 *   MODE=zcheck COPY=1..12        instrument check Z, arms U, I and N, ten days: INSCRIPTION3_ZCHECK_V1
 *   MODE=registered COPY=13..48   the registered runs, seven arms, ten days: INSCRIPTION3_REGISTERED_V1 (not run; needs the operator's words)
 * Modes that use arm Y also run the partner's U (its input days: seven days, or the mode's days in a short run).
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

const MODES: Record<string, { range: [number, number]; arms: Arm[]; days: number; partner: boolean; schema: string }> = {
  pilot3: { range: [1, 12], arms: ['U', 'I', 'Y', 'S', 'D', 'T'], days: 10, partner: true, schema: 'INSCRIPTION3_PILOT_V1' },
  short: { range: [1, 2], arms: ['U', 'I', 'Y', 'S', 'D', 'T', 'C'], days: 3, partner: true, schema: 'INSCRIPTION3_SHORT_V1' },
  zcheck: { range: [1, 12], arms: ['U', 'I', 'N'], days: 10, partner: false, schema: 'INSCRIPTION3_ZCHECK_V1' },
  registered: { range: [13, 48], arms: ['U', 'I', 'Y', 'S', 'D', 'T', 'C'], days: 10, partner: true, schema: 'INSCRIPTION3_REGISTERED_V1' },
};
const mode = process.env.MODE ?? 'pilot3', c = Number(process.env.COPY), M = MODES[mode];
if (!M || !Number.isInteger(c) || c < M.range[0] || c > M.range[1])
  throw new Error(`run_i3: MODE=${mode} needs COPY in ${M ? `${M.range[0]}..${M.range[1]}` : 'a known mode'}`);
const hs = loadStream(streamOf(c)), plan = planOf(hs, 10), start = loadStartById(startIdOf(c));
const o = { kappa: KAPPA, halfLife: HALF_LIFE, seed: seedOf(c), days: M.days };
let p: number | null = null, P: any = null;
if (M.partner) {
  p = partnerCopyOf(c);
  const pstart = loadStartById(startIdOf(p));
  const t0 = Date.now();
  P = runI(pstart, plan, 'U', p, { ...o, days: M.days === 10 ? 7 : M.days, perturb: false, seed: seedOf(p) });
  console.log(`partner ${p} U (input days): ${P.headlines.length} readings, ${Math.round((Date.now() - t0) / 1000)} s`);
}
const runs: any[] = [];
for (const arm of M.arms) {
  const t1 = Date.now();
  const r = runI(start, plan, arm, c, { ...o, foreign: P?.headlines });
  runs.push(r);
  console.log(`copy ${c} ${arm}: ${r.path.length} steps, block ${r.block ? `${r.block.span} detour ${r.block.detour}` : 'NONE'}, ${Math.round((Date.now() - t1) / 1000)} s`);
}
writeFileSync(process.env.OUT ?? `${mode}-c${pad(c)}.json`, JSON.stringify({ schema: M.schema, copy: c, partner: p, kappa: KAPPA, halfLife: HALF_LIFE, days: M.days, runs }) + '\n');

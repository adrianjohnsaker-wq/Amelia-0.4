/**
 * INSCRIPTION-1 inputs (design: https://claude.ai/artifact/RqnsSwEkzzowyS688JgBwA). Headlines from the world-live branch,
 * reduced by the app's A1Z26 linguistic reduction exactly as the Pandemonium Feed reduces them, and the plan of iterations
 * the replay follows: each word an offer on its zone, then the result zone, then three silent iterations; days 8-10 silent.
 *   bun encode.ts <world-live dir> <from ISO> <to ISO> <out.json>   freezes the stream (sorted by seenAt, deduplicated)
 */
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { reduceLinguisticMaterial } from '../../../src/outside/LinguisticReduction';
import { ITER_PER_DAY, INPUT_DAYS, type Iter } from './replay_i';
export interface Headline { seenAt: string; source: string; id: string; text: string; zones: number[]; result: number }
export function encodeHeadlines(live: string, from: string, to: string): Headline[] {
  const seen = new Set<string>(), items: any[] = [];
  for (const f of readdirSync(`${live}/batches`).sort()) for (const x of JSON.parse(readFileSync(`${live}/batches/${f}`, 'utf8')).items ?? []) {
    const k = `${x.source}|${x.id}`; if (x.stream !== 'words' || seen.has(k) || !(x.seenAt >= from && x.seenAt < to)) continue; seen.add(k); items.push(x); }
  items.sort((a, b) => (a.seenAt < b.seenAt ? -1 : a.seenAt > b.seenAt ? 1 : a.id < b.id ? -1 : 1));
  return items.map(x => { const r = reduceLinguisticMaterial(x.text, 'A1Z26'); return { seenAt: x.seenAt, source: x.source, id: String(x.id), text: x.text, zones: r.wordReductions.map(w => w.zone as number), result: r.resultZone as number }; })
    .filter(h => h.zones.length > 0);
}
/** The plan: input days from the headlines in order (a headline cut by the end of day INPUT_DAYS is not inscribed), then silence. */
export function planOf(hs: Headline[], days: number, inputDays = INPUT_DAYS, dayLen = ITER_PER_DAY): Iter[] {   // dayLen: tests only
  const plan: Iter[] = [], nIn = inputDays * dayLen;
  for (let h = 0; h < hs.length && plan.length < nIn; h++) {
    for (const z of [...hs[h].zones, hs[h].result]) plan.push({ z, h, end: false });
    for (let k = 0; k < 3; k++) plan.push({ z: null, h, end: k === 2 }); }
  if (plan.length < nIn) throw new Error(`INSCRIPTION-1: ${hs.length} headlines fill ${plan.length} of ${nIn} input iterations`);
  plan.length = nIn; if (plan.at(-1)!.end === false) for (let i = nIn - 1; i >= 0 && plan[i].h === plan.at(-1)!.h; i--) plan[i] = { ...plan[i], end: false };
  while (plan.length < days * dayLen) plan.push({ z: null, h: -1, end: false });
  return plan;
}
export const streamDigest = (hs: Headline[]) => createHash('sha256').update(JSON.stringify(hs)).digest('hex');
if (import.meta.main) { const [live, from, to, out] = process.argv.slice(2); const hs = encodeHeadlines(live, from, to);
  writeFileSync(out, JSON.stringify({ schema: 'INSCRIPTION1_STREAM_V1', from, to, n: hs.length, sha256: streamDigest(hs), headlines: hs }) + '\n');
  console.log(`headlines ${hs.length}, words ${hs.reduce((u, h) => u + h.zones.length, 0)}, sha256 ${streamDigest(hs)}`); }

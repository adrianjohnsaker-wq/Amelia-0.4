/**
 * INSCRIPTION-1 replay (design: https://claude.ai/artifact/RqnsSwEkzzowyS688JgBwA). LONG-1's replay of a copy of her
 * (../long1/long1.ts: recorded controls, her body living, one Outside offer then one body step per iteration, her archive
 * rule at each day's end, a fresh runtime across days), arm N only (ND-1b, no motor), driven by a PLAN of iterations
 * instead of recorded ticks: each headline word is an offer peaking on its zone, then the headline's result zone, then three
 * silent iterations. Her live record is never touched.
 *
 * Hooks, by arm:
 *   U   nothing written into her (the twin)
 *   I   after each headline, the reading of that headline is written into her gate flux and her memory (inscribe.ts)
 *   Y   the same, from another copy's reading of the same headline (yoked: same headline, same total weight)
 *   S   her own reading with crossings permuted across her CCRU gates and zones permuted (same total weight)
 *   IP  as I, but on days 4-5 her top crossing is written onto her rarest CCRU crossing instead (the rewrite)
 * Every arm: days 8-10 have no input; day 9 displaces her six times (zone moved, field activations scrambled); day 10
 * closes the gates of her most-crossed span for 12 hours.
 */
import { createHash } from 'node:crypto';
import { AmeliaNDRuntimeDee } from '../../../src/outside/AmeliaNDRuntimeDee';
import { withFullNumogram, FULL_NUMOGRAM_GATES } from '../../../src/core/fullNumogram';
import { ExternalRhythmHarmonizer } from '../../../src/ai/morphogenetic/ExternalRhythmHarmonizer';
import { captureLiveField, restoreLiveField } from '../../../src/outside/LiveFieldLoop';
import { advanceWithLiveSource } from '../../../src/outside/LiveSyntheticSourceSession';
import { planArchive } from '../../../src/cloud/memoryArchive';
import { rng } from '../long1/motor';
import { emptyBwOAt, CCRU_IDS } from '../long1/long1';
import { readingOf, type HeadlineReading, Inscriber, CCRU_KEYS } from './inscribe';

export const ITER_PER_DAY = 1440, DAYS = 10, INPUT_DAYS = 7;
export type Iter = { z: number | null; h: number; end: boolean };
export type Arm = 'U' | 'I' | 'Y' | 'S' | 'IP';
export interface RunOpts { kappa: number; halfLife: number; foreign?: HeadlineReading[]; days?: number; perturb?: boolean; seed: number; dayLen?: number }
const span = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);

export function runI(start: Record<string, any>, plan: Iter[], arm: Arm, copy: number, o: RunOpts) {
  const days = o.days ?? DAYS, W = new Set([3, 6]), D = o.dayLen ?? ITER_PER_DAY;   // dayLen: tests only
  if (plan.length < days * D) throw new Error(`INSCRIPTION-1: plan has ${plan.length} iterations for ${days} days`);
  let record: Record<string, any> = JSON.parse(JSON.stringify(start));
  if (record.state?.runtimeKind !== 'nd1' || !record.fieldCheckpoint) throw new Error('INSCRIPTION-1: the starting copy must be ND-1b with her body');
  const make = () => { const rt = new AmeliaNDRuntimeDee(); withFullNumogram(rt as any); return rt; };
  let rt: any, field: any, stepHops: number[][] = [];
  const load = () => { rt = make(); rt.importState(record.state); if (!record.state.admissionRule) rt.setAdmissionRule('relative-v1');
    field = restoreLiveField(record.fieldCheckpoint, rt); rt.dee.passage = (a: number, b: number) => { if (a !== b) stepHops.push([a, b]); }; };
  load();
  const harm = new ExternalRhythmHarmonizer();
  for (const d of record.controls?.rhythms ?? []) { const c = harm.getRhythms().find(r => r.id === d.id); if (c && c.active !== d.active) harm.toggleRhythm(d.id); }
  const advisory = Number(record.controls?.advisoryWeight ?? 0.722), damping = Number(record.controls?.momentumDamping ?? 0.88);
  const prepare = () => { rt.setAdvisoryWeight(harm.computeAdvisoryTuning(advisory, (rt.getSnapshots().at(-1)?.step ?? 0) + 1)); rt.setMomentumDamping(damping); };
  const ins = arm === 'U' ? null : new Inscriber(arm, o.kappa, o.halfLife, (o.seed ^ 0x1A5C) >>> 0);
  const R = { arm, copy, days, path: '', hops: [] as number[], daily: [] as any[], log: [] as any[], perturb: [] as any[], block: null as any, blockOpenSeen: 0, headlines: [] as HeadlineReading[], rewrite: null as any };
  const own = new Map<string, number>(), ownZones = Array(10).fill(0);   // her own crossings and zones on input days (the references)
  let t = 0, hHops: number[][] = [], hZones: number[] = [], hListen: number[] = [], hCur = -1;
  const g = rng((o.seed ^ 0x7E57) >>> 0);
  const one = (offer: number | null, iterIdx: number) => {
    const from = rt.getCurrentZone() as number; stepHops = []; prepare();
    if (offer !== null) { const v = Array(10).fill(0); v[offer] = 1;
      rt.step(undefined, { eventId: `inscription1:${copy}:${t}`, channel: 'LINGUISTIC' as any, sourceDigest: createHash('sha256').update(`i1|${t}|${offer}`).digest('hex'), attentionVector: v }); }
    else { const r = advanceWithLiveSource(field); field = r.state; }
    const to = rt.getCurrentZone() as number; R.path += String(to);
    for (const [a, b] of stepHops) { R.hops.push(t * 100 + a * 10 + b); if (iterIdx < INPUT_DAYS * D) { const k = span(a, b); own.set(k, (own.get(k) ?? 0) + 1); } hHops.push([a, b]); }
    if (iterIdx < INPUT_DAYS * D) ownZones[to]++;
    hZones.push(to); t++; return from;
  };
  for (let k = 0; k < days * D; k++) {
    const it = plan[k], day = Math.floor(k / D) + 1, inDay = k % D;
    if (o.perturb !== false && day === 9 && inDay % (D / 6) === D / 12) {   // displacement: her zone moved to her least-visited zone, field activations scrambled
      const cur = rt.getCurrentZone() as number; let far = -1; for (let z = 0; z <= 9; z++) if (z !== cur && (far < 0 || ownZones[z] < ownZones[far])) far = z;
      (rt as any).currentZone = far; for (const z of Object.values(rt.qabbala.getZones()) as any[]) { z.activation = g(); z.phaseAngle = g() * Math.PI * 2; }
      R.perturb.push({ t, from: cur, to: far }); }
    if (o.perturb !== false && day === 10 && inDay === D / 4) {   // the block: both gates of her most-crossed CCRU span closed for half a day
      let top = ''; for (const key of CCRU_KEYS) if (!top || (own.get(key) ?? 0) > (own.get(top) ?? 0)) top = key;
      const [a, b] = top.split('-').map(Number); R.block = { span: top, t0: t, ids: [] as string[] };
      for (const gt of rt.qabbala.getGates()) if ((gt.source === a && gt.target === b) || (gt.source === b && gt.target === a)) { if (gt.isOpen) { gt.isOpen = false; R.block.ids.push(String(gt.id)); } } }
    if (R.block && day === 10 && inDay > D / 4 && inDay < (3 * D) / 4) for (const gt of rt.qabbala.getGates()) if (R.block.ids.includes(String(gt.id)) && gt.isOpen) R.blockOpenSeen++;
    if (R.block && day === 10 && inDay === (3 * D) / 4) { for (const gt of rt.qabbala.getGates()) if (R.block.ids.includes(String(gt.id))) gt.isOpen = true; R.block.t1 = t; }
    if (ins && arm === 'IP' && day === 4 && inDay === 0 && !R.rewrite) {   // the rewrite: her top CCRU crossing so far written onto her rarest, days 4-5
      let top = '', rare = ''; for (const key of CCRU_KEYS) { if (!top || (own.get(key) ?? 0) > (own.get(top) ?? 0)) top = key; if (!rare || (own.get(key) ?? 0) < (own.get(rare) ?? 0)) rare = key; }
      R.rewrite = { top, rare, t0: t }; ins.setSwap(top, rare); }
    if (ins && arm === 'IP' && day === 6 && inDay === 0) { ins.setSwap(null, null); R.rewrite.t1 = t; }
    if (it.h !== hCur) { hCur = it.h; hHops = []; hZones = []; hListen = []; }
    const listening = it.z === null && it.h >= 0;
    const mark = hZones.length;
    if (it.z !== null) one(it.z, k);
    one(null, k);
    if (listening) hListen.push(...hZones.slice(mark));
    if (it.end && it.h >= 0) {
      const reading = readingOf(it.h, hHops, hZones, hListen); R.headlines.push(reading);
      if (ins) R.log.push(ins.inscribe(rt, t, reading, arm === 'Y' ? o.foreign?.[it.h] ?? null : null)); }
    if ((k + 1) % D === 0) {   // the day's end, as LONG-1: her archive rule, then a fresh runtime carries her across
      const state = rt.exportState(); let next: Record<string, any> = { ...record, state, fieldCheckpoint: captureLiveField(field, false) };
      const pl = planArchive(next); if (pl) next = pl.record;
      const gates: any[] = (next.state as any).qabbalaGates ?? [], ids = new Set(gates.map(x => String(x.id)));
      R.daily.push({ day, tEnd: t, gates: gates.filter(x => x.isOpen).length, ccruPresent: CCRU_IDS.filter(id => ids.has(id)).length, endState: emptyBwOAt(R.path, gates),
        warpShare: [...R.path.slice(-D * 2)].filter(c => W.has(Number(c))).length / Math.min(R.path.length, D * 2),
        strain: ((rt.getMemory() as any).zoneStrainHistory ?? []).map((x: number) => Math.round(x * 1e4) / 1e4) });
      record = next; load();
    }
  }
  return { ...R, own: Object.fromEntries(own), ownZones };
}
export { FULL_NUMOGRAM_GATES };

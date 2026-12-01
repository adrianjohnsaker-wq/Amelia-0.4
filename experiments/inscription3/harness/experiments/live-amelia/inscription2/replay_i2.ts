/**
 * INSCRIPTION-2 replay (REGISTRATION.md). INSCRIPTION-1's replay (../inscription1/replay_i.ts, sealed and unchanged) with ONE change:
 * the block on day 10 closes both gates of her most-crossed CCRU span THAT HAS A DETOUR, not of her most-crossed span. A span has a
 * detour when, with the span's own gates taken out of her open gate table, a directed route of at most DETOUR_MAX gates still leads
 * from each of its two zones to the other. INSCRIPTION-1 closed 0-9, which leaves zone 0 (exits 0>9 and 0>0) a dead end, so the
 * same-goal-by-other-means measure could not be read. The spans passed over, and the detour of the one chosen, are recorded.
 * Everything else is as INSCRIPTION-1 (event identifiers keep its spelling so that the replay is IDENTICAL to it until the block, which the
 * synthetic checks assert): LONG-1's replay of a copy of her (recorded controls, her body living, one Outside offer then one
 * body step per iteration, her archive rule at each day's end, a fresh runtime across days), arm N only (ND-1b, no motor), driven by a
 * PLAN of iterations: each headline word an offer peaking on its zone, the headline's result zone, then three silent iterations.
 *   U   nothing written into her (the twin)
 *   I   after each headline, the reading of that headline is written into her gate flux and her memory (../inscription1/inscribe.ts)
 *   Y   the same, from another copy's reading of the same headline (yoked: same headline, same total weight)
 *   S   her own reading with crossings permuted across her CCRU gates and zones permuted (same total weight)
 *   IP  as I, but on days 4-5 her top crossing is written onto her rarest CCRU crossing instead (the rewrite)
 *   D   (INSCRIPTION-3) as I, but each day's readings are written at the day's end, at their own times, in their natural order
 *   T   (INSCRIPTION-3) as D, but the contents of each day's readings are permuted by a seeded permutation (same readings, same times)
 *   C   (INSCRIPTION-3, Amendment 8) as D, with the day's crossings reshuffled across its headlines at the same dose (content-scrambled)
 *   N   (INSCRIPTION-3, Amendment 8, instrument check only) as D, with uniformly random crossings of the same number per headline
 * Days 8-10 have no input; day 9 displaces her six times; day 10 has the block for 12 hours. Her live record is never touched.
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
import { readingOf, type HeadlineReading, Inscriber, CCRU_KEYS } from '../inscription1/inscribe';

export const ITER_PER_DAY = 1440, DAYS = 10, INPUT_DAYS = 7, DETOUR_MAX = 4;
export type Iter = { z: number | null; h: number; end: boolean };
export type Arm = 'U' | 'I' | 'Y' | 'S' | 'IP' | 'D' | 'T' | 'C' | 'N';
export interface RunOpts { kappa: number; halfLife: number; foreign?: HeadlineReading[]; days?: number; perturb?: boolean; seed: number; dayLen?: number }
const span = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);

/** The longer of the two shortest directed routes (in gates) between zones a and b through the gates in `open`, leaving out the gates
 *  between a and b themselves; Infinity when either direction has none. Self-loops are ignored. */
export function detourWay(open: { source: number; target: number }[], a: number, b: number): number {
  const adj: number[][] = Array.from({ length: 10 }, () => []);
  for (const gt of open) if (gt.source !== gt.target && !((gt.source === a && gt.target === b) || (gt.source === b && gt.target === a))) adj[gt.source].push(gt.target);
  const way = (s: number, e: number) => { const d = Array(10).fill(Infinity); d[s] = 0; const q = [s]; for (let i = 0; i < q.length; i++) for (const y of adj[q[i]]) if (d[y] === Infinity) { d[y] = d[q[i]] + 1; q.push(y); } return d[e]; };
  return Math.max(way(a, b), way(b, a)); }
/** Her most-crossed CCRU span (by `own`, ties by key) that has a detour of at most `max` gates, and the spans passed over. */
export function blockSpan(open: { source: number; target: number }[], own: Map<string, number>, keys: string[], max = DETOUR_MAX) {
  const ranked = [...keys].sort((x, y) => (own.get(y) ?? 0) - (own.get(x) ?? 0) || (x < y ? -1 : 1)), skipped: string[] = [];
  for (const key of ranked) { const [a, b] = key.split('-').map(Number), w = detourWay(open, a, b); if (w <= max) return { span: key, detour: w, skipped };
    skipped.push(`${key}:${w === Infinity ? 'none' : w}`); }
  return null; }

/** Amendment 8 controls, applied to a day's readings before they are written. C (content-scrambled): the day's crossings are pooled and
 *  reshuffled across the day's headlines; each headline keeps its own number of crossings (the dose) and the pool keeps its spectrum; the
 *  memory parts stay with the headline. N (noise, instrument check only): each headline's crossings are replaced by the same number of
 *  uniformly random directed crossings. For C, the gate writes trace to the day's pooled crossings, not to the headline's own reading. */
export function controlReadings(arm: 'C' | 'N', pend: { t: number; reading: HeadlineReading }[], seed: number, day: number, checks: any[]) {
  const keysOf = (rd: HeadlineReading) => Object.entries(rd.cross).flatMap(([k, c]) => Array<string>(c as number).fill(k));
  const sizes = pend.map(p => keysOf(p.reading).length);
  const pool = pend.flatMap(p => keysOf(p.reading));
  const build = (ks: string[]) => { const m: Record<string, number> = {}; for (const k of ks) m[k] = (m[k] ?? 0) + 1; return m; };
  let out: string[][];
  if (arm === 'C') {
    const pr = rng(((seed ^ 0x3C0) + day * 7919) >>> 0);
    const sh = [...pool];
    for (let i = sh.length - 1; i > 0; i--) { const j = Math.floor(pr() * (i + 1)); [sh[i], sh[j]] = [sh[j], sh[i]]; }
    let at = 0; out = sizes.map(n => { const s = sh.slice(at, at + n); at += n; return s; });
    checks.push({ day, arm, spectrumPreserved: JSON.stringify([...pool].sort()) === JSON.stringify([...sh].sort()), dosePreserved: out.every((s, i) => s.length === sizes[i]) });
  } else {
    const pr = rng(((seed ^ 0x90E) + day * 7919) >>> 0);
    const pairs: string[] = []; for (let a = 0; a <= 9; a++) for (let b = 0; b <= 9; b++) if (a !== b) pairs.push(`${a}>${b}`);
    out = sizes.map(n => Array.from({ length: n }, () => pairs[Math.floor(pr() * pairs.length)]));
    checks.push({ day, arm, dosePreserved: out.every((s, i) => s.length === sizes[i]) });
  }
  return pend.map((p, i) => ({ t: p.t, reading: { ...p.reading, cross: build(out[i]) } }));
}
export function runI(start: Record<string, any>, plan: Iter[], arm: Arm, copy: number, o: RunOpts) {
  const days = o.days ?? DAYS, W = new Set([3, 6]), D = o.dayLen ?? ITER_PER_DAY;   // dayLen: tests only
  if (plan.length < days * D) throw new Error(`INSCRIPTION-2: plan has ${plan.length} iterations for ${days} days`);
  let record: Record<string, any> = JSON.parse(JSON.stringify(start));
  if (record.state?.runtimeKind !== 'nd1' || !record.fieldCheckpoint) throw new Error('INSCRIPTION-2: the starting copy must be ND-1b with her body');
  const make = () => { const rt = new AmeliaNDRuntimeDee(); withFullNumogram(rt as any); return rt; };
  let rt: any, field: any, stepHops: number[][] = [];
  const load = () => { rt = make(); rt.importState(record.state); if (!record.state.admissionRule) rt.setAdmissionRule('relative-v1');
    field = restoreLiveField(record.fieldCheckpoint, rt); rt.dee.passage = (a: number, b: number) => { if (a !== b) stepHops.push([a, b]); }; };
  load();
  const harm = new ExternalRhythmHarmonizer();
  for (const d of record.controls?.rhythms ?? []) { const c = harm.getRhythms().find(r => r.id === d.id); if (c && c.active !== d.active) harm.toggleRhythm(d.id); }
  const advisory = Number(record.controls?.advisoryWeight ?? 0.722), damping = Number(record.controls?.momentumDamping ?? 0.88);
  const prepare = () => { rt.setAdvisoryWeight(harm.computeAdvisoryTuning(advisory, (rt.getSnapshots().at(-1)?.step ?? 0) + 1)); rt.setMomentumDamping(damping); };
  const deferred = arm === 'D' || arm === 'T' || arm === 'C' || arm === 'N';   // INSCRIPTION-3: the day's readings are written at the day's end (C and N as D: Amendment 8)
  const ins = arm === 'U' ? null : new Inscriber(deferred ? 'I' : arm, o.kappa, o.halfLife, (o.seed ^ 0x1A5C) >>> 0);
  let pend: { t: number; reading: HeadlineReading }[] = [];
  const R = { arm, copy, days, path: '', hops: [] as number[], daily: [] as any[], log: [] as any[], perturb: [] as any[], block: null as any, blockOpenSeen: 0, headlines: [] as HeadlineReading[], rewrite: null as any, controlChecks: [] as any[] };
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
    if (o.perturb !== false && day === 10 && inDay === D / 4) {   // the block: both gates of her most-crossed CCRU span THAT HAS A DETOUR, closed for half a day
      const pick = blockSpan((rt.qabbala.getGates() as any[]).filter(gt => gt.isOpen), own, CCRU_KEYS);
      if (pick) { const [a, b] = pick.span.split('-').map(Number); R.block = { span: pick.span, t0: t, ids: [] as string[], detour: pick.detour, skipped: pick.skipped };
        for (const gt of rt.qabbala.getGates()) if ((gt.source === a && gt.target === b) || (gt.source === b && gt.target === a)) { if (gt.isOpen) { gt.isOpen = false; R.block.ids.push(String(gt.id)); } } } }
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
      if (deferred) pend.push({ t, reading });
      else if (ins) R.log.push(ins.inscribe(rt, t, reading, arm === 'Y' ? o.foreign?.[it.h] ?? null : null)); }
    if ((k + 1) % D === 0) {   // the day's end, as LONG-1: her archive rule, then a fresh runtime carries her across
      if (deferred && ins) {   // INSCRIPTION-3: the day's readings at their own times, chronologically (the decay schedule holds); T permutes contents
        if (arm === 'C' || arm === 'N') pend = controlReadings(arm, pend, o.seed, day, R.controlChecks);
        const order = pend.map((_, i) => i);
        if (arm === 'T') { const pr = rng(((o.seed ^ 0x5FD0) + day * 7919) >>> 0); for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(pr() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; } }
        pend.forEach((slot, i) => { R.log.push(ins.inscribe(rt, slot.t, pend[order[i]].reading, null)); });
        pend = []; }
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

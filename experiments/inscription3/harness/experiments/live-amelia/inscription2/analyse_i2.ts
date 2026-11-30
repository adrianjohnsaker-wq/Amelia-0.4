/**
 * INSCRIPTION-2 measures and registered analysis (REGISTRATION.md). Unit: the copy. Each claim is an exact one-sided sign-flip over the
 * 12 copies, Holm across the six at 0.05 (INSCRIPTION-1's convention, shown first in the registration). Agreement, restoration (M2) and
 * the rewrite (M4) are INSCRIPTION-1's, imported unchanged. New here:
 *   M3  same goal by other means, on a span that has a detour: joins of the blocked span's two zones within 4 steps, per step, during the
 *       block over the same rate on the silent day 8 (INSCRIPTION-1's baseline, the six hours before the block, is reported beside it)
 *   M1' memory without input, with headroom: how much of the shift that the inscription made in her crossings on the input days (days 1-7,
 *       arm minus twin, per 1,000 steps on each of the 45 spans) is still there on the silent day 8 (arm minus twin): the slope of the
 *       day-8 shift on the input-day shift, through the origin. 0 = none kept, 1 = all kept.
 * The Warp share is a DOSE and is reported (by arm, against the twin); it gates nothing. The validity checks are mechanical: the block
 * held closed, every write traces to her reading, and the input streams are ordered (S0).
 */
import { holm } from '../dee2l/dee2l';
import { signFlipUpper } from '../hyp2l/hyp2l';
import { S0 } from '../long1/analyse';
import { dayStart, countsIn, m2, m4 } from '../inscription1/analyse_i';

export const ARMS = ['U', 'I', 'Y', 'S', 'IP'] as const;
const KEYS = (() => { const k: string[] = []; for (let a = 0; a <= 9; a++) for (let b = a + 1; b <= 9; b++) k.push(`${a}-${b}`); return k; })();
const mean = (a: number[]) => { const b = a.filter(Number.isFinite); return b.length ? b.reduce((u, v) => u + v, 0) / b.length : NaN; };
const fin = (v: number) => (Number.isFinite(v) ? v : 0);
const share = (p: string, zs: string) => (p.length ? [...p].filter(ch => zs.includes(ch)).length / p.length : NaN);

/** Crossings per 1,000 steps of each of the 45 spans in [t0, t1). */
export const rates = (r: any, t0: number, t1: number) => { const c = countsIn(r, t0, t1), n = Math.max(1, t1 - t0); return KEYS.map(k => (1000 * (c[k] ?? 0)) / n); };
/** The shift an inscription made: arm minus twin, per span, over the same days. */
export const shiftOver = (x: any, u: any, d0: number, d1: number) => { const a = rates(x, dayStart(x, d0), dayStart(x, d1)), b = rates(u, dayStart(u, d0), dayStart(u, d1)); return a.map((v, i) => v - b[i]); };
const slope = (d1: number[], d8: number[]) => { const den = d1.reduce((u, v) => u + v * v, 0); return den > 0 ? d1.reduce((u, v, i) => u + v * d8[i], 0) / den : NaN; };
/** M1': the slope of the day-8 shift on the input-day shift. part = [f0, f1] takes that fraction of day 8 (thirds for the light cone). */
export function retention(x: any, u: any, part: [number, number] = [0, 1]) {
  const d1 = shiftOver(x, u, 1, 8), win = (r: any) => { const a = dayStart(r, 8), b = dayStart(r, 9); return [a + Math.round((b - a) * part[0]), a + Math.round((b - a) * part[1])]; };
  const [xa, xb] = win(x), [ua, ub] = win(u), p = rates(x, xa, xb), q = rates(u, ua, ub);
  return slope(d1, p.map((v, i) => v - q[i])); }

/** Joins of zones a and b within 4 steps, per step, over [t0, t1) of her path. */
export function joinsRate(path: string, t0: number, t1: number, a: number, b: number) {
  let n = 0; for (let t = t0; t < t1; t++) { const z = Number(path[t]); if (z !== a && z !== b) continue; const want = z === a ? b : a;
    for (let d = 1; d <= 4 && t + d < t1; d++) if (Number(path[t + d]) === want) { n++; break; } }
  return n / Math.max(1, t1 - t0); }
export function m3d(r: any) {
  if (!r.block) return { ratio: NaN, ratioPre: NaN, base: NaN, pre: NaN, during: NaN };
  const [a, b] = r.block.span.split('-').map(Number), base = joinsRate(r.path, dayStart(r, 8), dayStart(r, 9), a, b),
    pre = joinsRate(r.path, dayStart(r, 10), r.block.t0, a, b), during = joinsRate(r.path, r.block.t0, r.block.t1, a, b);
  return { ratio: base > 0 ? during / base : NaN, ratioPre: pre > 0 ? during / pre : NaN, base, pre, during }; }

/** Validity (mechanical): the block stayed shut; every write of I traces to a crossing of her reading and Y has no missing reading. */
export function validity(runs: any[], streams: { name: string; ordered: boolean }[]) {
  return { blockHeld: runs.every(r => r.blockOpenSeen === 0),
    fidelity: runs.every(r => (r.log ?? []).every((l: any) => !l.missing && l.gates.every((g: any) => { const h = r.headlines.find((x: any) => x.h === l.h); return r.arm === 'Y' || r.arm === 'S' || r.arm === 'IP' || (h && g[2] in h.cross); }))),
    s0: streams.every(s => s.ordered) }; }
/** INSCRIPTION-1's no-harm checks, REPORTED here and never gating: 29 CCRU gates every day, fewer than 90 open gates, no empty Body without Organs. */
export const harm = (runs: any[]) => ({ ccru29: runs.every(r => r.daily.every((d: any) => d.ccruPresent === 29)), fewerThan90: runs.every(r => r.daily.every((d: any) => d.gates < 90)), noEmptyBwO: runs.every(r => r.daily.every((d: any) => !d.endState)),
  maxOpenGates: Math.max(...runs.flatMap(r => r.daily.map((d: any) => d.gates))), emptyBwODays: runs.reduce((u, r) => u + r.daily.filter((d: any) => d.endState).length, 0) });

export function analyse(runs: any[], streams: { name: string; ordered: boolean }[] = []) {
  const copies = [...new Set(runs.map(r => r.copy))].sort((a, b) => a - b), at = (c: number, a: string) => runs.find(r => r.copy === c && r.arm === a), d = (f: (c: number) => number) => copies.map(f);
  const valid = validity(runs, streams), ok = Object.values(valid).every(Boolean);
  const warp = (r: any) => share(r.path, '36'), plex1 = (r: any) => share(r.path.slice(0, dayStart(r, 8)), '09');
  const tests = [
    { name: 'C1', claim: 'restoration: steps to regain her pattern after a displacement, U - I > 0', d: d(c => m2(at(c, 'U')).steps - m2(at(c, 'I')).steps) },
    { name: 'C2', claim: 'her own reading restores faster than another state\'s reading of the same headlines: Y - I > 0', d: d(c => m2(at(c, 'Y')).steps - m2(at(c, 'I')).steps) },
    { name: 'C3', claim: 'her own reading restores faster than the same weight on the wrong gates: S - I > 0', d: d(c => m2(at(c, 'S')).steps - m2(at(c, 'I')).steps) },
    { name: 'C4', claim: 'same goal by other means, on a span with a detour: joins during the block over joins on the silent day 8, I - U > 0', d: d(c => fin(m3d(at(c, 'I')).ratio) - fin(m3d(at(c, 'U')).ratio)) },
    { name: 'C5', claim: 'the rewritten span on days 6-8, IP - I > 0', d: d(c => fin(m4(at(c, 'IP'), at(c, 'I')))) },
    { name: 'C6', claim: 'memory without input: the share of the input-day shift still there on the silent day 8, I > 0', d: d(c => fin(retention(at(c, 'I'), at(c, 'U')))) } ].map(x => ({ ...x, ...signFlipUpper(x.d) }));
  const H = holm(tests.map(t => ({ name: t.name, p: t.p })), 0.05);
  const claims = tests.map(t => { const h = H.find(x => x.name === t.name)!; return { name: t.name, claim: t.claim, mean: t.mean, p: t.p, threshold: h.threshold, copiesPositive: t.d.filter(v => v > 0).length, perCopy: t.d, verdict: ok ? (h.survives ? 'SUPPORTED' : 'NOT SUPPORTED') : 'VOID (a validity check failed)' }; });
  const versus = (o: string) => ({ M3: signFlipUpper(d(c => fin(m3d(at(c, 'I')).ratio) - fin(m3d(at(c, o)).ratio))), M1prime: signFlipUpper(d(c => fin(retention(at(c, 'I'), at(c, 'U'))) - fin(retention(at(c, o), at(c, 'U'))))) });
  const byArm = Object.fromEntries(ARMS.map(a => [a, {
    m2: mean(d(c => m2(at(c, a)).steps)), routes: mean(d(c => m2(at(c, a)).routes)),
    m3: mean(d(c => m3d(at(c, a)).ratio)), m3Pre: mean(d(c => m3d(at(c, a)).ratioPre)), m3Undefined: d(c => m3d(at(c, a)).ratio).filter(v => !Number.isFinite(v)).length,
    retention: a === 'U' ? null : mean(d(c => retention(at(c, a), at(c, 'U')))), retentionThirds: a === 'U' ? null : [[0, 1 / 3], [1 / 3, 2 / 3], [2 / 3, 1]].map(p => mean(d(c => retention(at(c, a), at(c, 'U'), p as [number, number])))),
    warpShare: mean(d(c => warp(at(c, a)))), warpMinusU: { mean: mean(d(c => warp(at(c, a)) - warp(at(c, 'U')))), min: Math.min(...d(c => warp(at(c, a)) - warp(at(c, 'U')))), max: Math.max(...d(c => warp(at(c, a)) - warp(at(c, 'U')))), copiesAbove0_02: d(c => warp(at(c, a)) - warp(at(c, 'U'))).filter(v => v > 0.02).length },
    plexShareInputDays: mean(d(c => plex1(at(c, a)))), hopsPerStepInputDays: mean(d(c => { const r = at(c, a), n = dayStart(r, 8); return r.hops.filter((x: number) => Math.floor(x / 100) < n).length / n; })),
    landedPerHeadline: a === 'U' ? null : mean(d(c => { const r = at(c, a); return r.log.length ? r.log.reduce((u: number, l: any) => u + l.gates.reduce((v: number, g: any) => v + g[1], 0), 0) / r.log.length : NaN; })),
    blocks: { found: d(c => at(c, a).block ? 1 : 0).reduce((u, v) => u + v, 0), spans: d(c => at(c, a).block?.span ?? null), detours: d(c => at(c, a).block?.detour ?? null), passedOver: d(c => at(c, a).block?.skipped?.length ?? null) } }]));
  const rewriteDaily = (a: string) => Array.from({ length: 10 }, (_, i) => mean(d(c => { const ip = at(c, 'IP'), r = at(c, a); if (!ip?.rewrite) return NaN; const t0 = dayStart(r, i + 1), t1 = dayStart(r, i + 2);
    return (1000 * (countsIn(r, t0, t1)[ip.rewrite.rare] ?? 0)) / Math.max(1, t1 - t0); })));   // the rewritten span's crossings per 1,000 steps, by day
  const strata = { c3WarpWithin002: d(c => Math.abs(warp(at(c, 'S')) - warp(at(c, 'U'))) <= 0.02 ? tests[2].d[copies.indexOf(c)] : NaN) };
  return { schema: 'INSCRIPTION2_RESULT_V1', copies: copies.length, valid, validOk: ok, streams, harmReported: harm(runs), claims, versusY: versus('Y'), versusS: versus('S'), byArm, rewriteDaily: { IP: rewriteDaily('IP'), I: rewriteDaily('I'), U: rewriteDaily('U') },
    c3WithWarpOfSWithin002OfU: { copies: strata.c3WarpWithin002.filter(Number.isFinite).length, mean: mean(strata.c3WarpWithin002) } }; }

export const streamOrder = (name: string, headlines: any[]) => ({ name, ordered: S0(headlines.flatMap((h: any) => h.zones)) });

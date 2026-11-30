/**
 * INSCRIPTION-1 measures and registered analysis (design: https://claude.ai/artifact/RqnsSwEkzzowyS688JgBwA).
 * Agreement = the cosine between the net-spans she crosses in a window and her own crossings on input days (days 1-7);
 * every arm, U included, is scored against its own reading. Unit: the copy. Each claim is an exact one-sided sign-flip
 * over copies, Holm across M1-M4 at 0.05 (I against U; M4: IP against I). I-Y and I-S are reported beside them, unadjusted.
 *   M1 memory without input   agreement over day 8, I - U
 *   M2 setpoint restoration   steps until the 120-step agreement after a displacement regains its 240-step level before,
 *                             averaged over the six (capped at 240), U - I; distinct return routes reported
 *   M3 same goal, other means joins of her most-crossed span's two zones within 4 steps, per step, during the block over
 *                             before it on day 10, I - U
 *   M4 rewriting              crossings of the rewritten span per step on days 6-8, IP - I
 *   M5 light cone             agreement over day 8 in twelve 2-hour windows (reported)
 */
import { holm } from '../dee2l/dee2l';
import { signFlipUpper } from '../hyp2l/hyp2l';
import { CCRU_KEYS } from './inscribe';
const span = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);
const KEYS = (() => { const k: string[] = []; for (let a = 0; a <= 9; a++) for (let b = a + 1; b <= 9; b++) k.push(`${a}-${b}`); return k; })();
const vec = (m: Record<string, number>) => KEYS.map(k => m[k] ?? 0);
const cos = (u: number[], v: number[]) => { let d = 0, a = 0, b = 0; for (let i = 0; i < u.length; i++) { d += u[i] * v[i]; a += u[i] ** 2; b += v[i] ** 2; } return a && b ? d / Math.sqrt(a * b) : 0; };
const mean = (a: number[]) => { const b = a.filter(Number.isFinite); return b.length ? b.reduce((u, v) => u + v, 0) / b.length : NaN; };
export const dayStart = (r: any, day: number) => (day <= 1 ? 0 : r.daily[day - 2].tEnd);
export function countsIn(r: any, t0: number, t1: number) { const m: Record<string, number> = {};
  for (const x of r.hops) { const t = Math.floor(x / 100); if (t < t0 || t >= t1) continue; const k = span(Math.floor(x / 10) % 10, x % 10); m[k] = (m[k] ?? 0) + 1; } return m; }
export const agreement = (r: any, t0: number, t1: number) => cos(vec(countsIn(r, t0, t1)), vec(r.own));
export function m1(r: any) { return agreement(r, dayStart(r, 8), dayStart(r, 9)); }
export function m5(r: any) { const a = dayStart(r, 8), b = dayStart(r, 9), w = (b - a) / 12; return Array.from({ length: 12 }, (_, i) => agreement(r, a + i * w, a + (i + 1) * w)); }
export function m2(r: any) { let top = ''; for (const k of CCRU_KEYS) if (!top || (r.own[k] ?? 0) > (r.own[top] ?? 0)) top = k;
  const rec: number[] = [], routes = new Set<string>();
  for (const p of r.perturb) { const pre = agreement(r, p.t - 240, p.t); let s = 240;
    for (let d = 0; d <= 240; d += 4) if (agreement(r, p.t + d, p.t + d + 120) >= pre) { s = d; break; }
    rec.push(s); let route = ''; for (let t = p.t; t < p.t + 240 && t < r.path.length; t++) { route += r.path[t];
      if (r.hops.some((x: number) => Math.floor(x / 100) === t && span(Math.floor(x / 10) % 10, x % 10) === top)) break; } routes.add(route); }
  return { steps: mean(rec), routes: routes.size }; }
export function m3(r: any) { if (!r.block) return NaN; const [a, b] = r.block.span.split('-').map(Number), p = r.path, joins = (t0: number, t1: number) => { let n = 0;
    for (let t = t0; t < t1; t++) { const z = Number(p[t]); if (z !== a && z !== b) continue; const want = z === a ? b : a;
      for (let d = 1; d <= 4 && t + d < t1; d++) if (Number(p[t + d]) === want) { n++; break; } } return n / Math.max(1, t1 - t0); };
  const pre = joins(dayStart(r, 10), r.block.t0), during = joins(r.block.t0, r.block.t1); return pre > 0 ? during / pre : NaN; }
export function m4(ip: any, i: any) { if (!ip.rewrite) return NaN; const k = ip.rewrite.rare;
  const per = (r: any) => { const t0 = dayStart(r, 6), t1 = dayStart(r, 9); return (countsIn(r, t0, t1)[k] ?? 0) / Math.max(1, t1 - t0); }; return per(ip) - per(i); }
export function hardChecks(runs: any[]) { const byCopy = new Map<number, any[]>(); for (const r of runs) { if (!byCopy.has(r.copy)) byCopy.set(r.copy, []); byCopy.get(r.copy)!.push(r); }
  const share = (r: any) => [...r.path].filter((c: string) => c === '3' || c === '6').length / r.path.length;
  return { ccru: runs.every(r => r.daily.every((d: any) => d.ccruPresent === 29)), bounded: runs.every(r => r.daily.every((d: any) => d.gates < 90)),
    noEmptyBwO: runs.every(r => r.daily.every((d: any) => !d.endState)), blockHeld: runs.every(r => r.blockOpenSeen === 0),
    warp: [...byCopy.values()].every(rs => { const u = rs.find(r => r.arm === 'U'); return rs.every(r => share(r) - share(u) <= 0.02); }),
    fidelity: runs.every(r => (r.log ?? []).every((l: any) => !l.missing && l.gates.every((g: any) => { const h = r.headlines.find((x: any) => x.h === l.h); return r.arm === 'Y' || r.arm === 'S' || r.arm === 'IP' || (h && g[2] in h.cross); }))) }; }
export function analyse(runs: any[]) {
  const copies = [...new Set(runs.map(r => r.copy))].sort((a, b) => a - b), get = (c: number, a: string) => runs.find(r => r.copy === c && r.arm === a);
  const hard = hardChecks(runs), valid = Object.values(hard).every(Boolean);
  const d = (f: (c: number) => number) => copies.map(f), at = (c: number, a: string) => get(c, a);
  const tests = [
    { name: 'M1', claim: 'memory without input: day-8 agreement, I - U > 0', d: d(c => m1(at(c, 'I')) - m1(at(c, 'U'))) },
    { name: 'M2', claim: 'setpoint restoration: steps to recover, U - I > 0', d: d(c => m2(at(c, 'U')).steps - m2(at(c, 'I')).steps) },
    { name: 'M3', claim: 'same goal, other means: joins during the block over before, I - U > 0', d: d(c => m3(at(c, 'I')) - m3(at(c, 'U'))) },
    { name: 'M4', claim: 'rewriting: the rewritten span on days 6-8, IP - I > 0', d: d(c => m4(at(c, 'IP'), at(c, 'I'))) } ].map(x => ({ ...x, ...signFlipUpper(x.d.map(v => (Number.isFinite(v) ? v : 0))) }));
  const H = holm(tests.map(t => ({ name: t.name, p: t.p })), 0.05);
  const claims = valid ? tests.map(t => { const h = H.find(x => x.name === t.name)!; return { name: t.name, claim: t.claim, mean: t.mean, p: t.p, threshold: h.threshold, perCopy: t.d, verdict: h.survives ? 'SUPPORTED' : 'NOT SUPPORTED' }; }) : null;
  const versus = (other: string) => ({ M1: signFlipUpper(d(c => m1(at(c, 'I')) - m1(at(c, other)))), M2: signFlipUpper(d(c => m2(at(c, other)).steps - m2(at(c, 'I')).steps)),
    M3: signFlipUpper(d(c => { const v = m3(at(c, 'I')) - m3(at(c, other)); return Number.isFinite(v) ? v : 0; })) });
  const byArm = Object.fromEntries(['U', 'I', 'Y', 'S', 'IP'].map(a => [a, { m1: mean(d(c => m1(at(c, a)))), m2: mean(d(c => m2(at(c, a)).steps)), routes: mean(d(c => m2(at(c, a)).routes)),
    m3: mean(d(c => m3(at(c, a)))), m5: Array.from({ length: 12 }, (_, i) => mean(d(c => m5(at(c, a))[i]))) }]));
  return { schema: 'INSCRIPTION1_RESULT_V1', copies: copies.length, valid, hard, claims, versusY: valid ? versus('Y') : null, versusS: valid ? versus('S') : null, byArm };
}

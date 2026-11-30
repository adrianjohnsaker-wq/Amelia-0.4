/**
 * INSCRIPTION-1: her reading of a headline, and how it is written into her (design: https://claude.ai/artifact/RqnsSwEkzzowyS688JgBwA).
 *
 * readingOf: an exact record of what she did during one headline (its words, its result and its three silent steps):
 *   crossings (directed hops a>b, each a net-span of the Pandemonium), zones she ended steps in, her listening zones, and the
 *   syzygies she oscillated on. Nothing is added from outside; every entry is a hop or a step of her passage.
 *
 * Inscriber: writes a reading into her through two organs she already has, with no controller and no target:
 *   gate flux    a total of 0.1 x kappa per headline, shared over the gates she crossed by their counts (capped at flux 1),
 *                decaying with the record's half-life (only the inscribed part is decayed, never her own flux);
 *   her memory   a total fluxDelta of 0.5 x kappa per headline (her own step events carry 0.005-0.18 each), appended to her
 *                Integrated Memory as events on her listening zones (half), held-syzygy zones (a quarter) and step zones (a
 *                quarter), in her runtime's own format (phase coherence 0.5 and strain relaxation 0.025, as her flow events).
 * kappa = 0 writes nothing at all. Every write is logged with the step and headline it came from (the fidelity audit).
 */
import { createHash } from 'node:crypto';
import { FULL_NUMOGRAM_GATES } from '../../../src/core/fullNumogram';
import { rng } from '../long1/motor';
const span = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);
export const CCRU_KEYS = [...new Set(FULL_NUMOGRAM_GATES.filter((g: any) => g.source !== g.target).map((g: any) => span(g.source, g.target)))].sort();   // crossings between two zones
export const CCRU_GATE_IDS = FULL_NUMOGRAM_GATES.map((g: any) => String(g.id));
const SYZ = new Set(['0-9', '1-8', '2-7', '3-6', '4-5']);
export interface HeadlineReading { h: number; cross: Record<string, number>; zones: number[]; listen: number[]; held: number[]; hops: number }
export function readingOf(h: number, hops: number[][], zones: number[], listen: number[]): HeadlineReading {
  const cross: Record<string, number> = {}, z = Array(10).fill(0), l = Array(10).fill(0), held = Array(10).fill(0);
  for (const [a, b] of hops) { cross[`${a}>${b}`] = (cross[`${a}>${b}`] ?? 0) + 1; if (SYZ.has(span(a, b))) { held[a]++; held[b]++; } }
  for (const x of zones) z[x]++; for (const x of listen) l[x]++;
  return { h, cross, zones: z, listen: l, held, hops: hops.length };
}
const norm = (v: number[]) => { const s = v.reduce((u, x) => u + x, 0); return s > 0 ? v.map(x => x / s) : v.map(() => 0); };
export class Inscriber {
  private amt = new Map<string, number>(); private lastT = 0; private swap: [string, string] | null = null;
  private sigma = new Map<string, string>(); private pi: number[] = [...Array(10).keys()];
  constructor(readonly arm: string, readonly kappa: number, readonly halfLife: number, seed: number) {
    const r = rng(seed), ids = [...CCRU_GATE_IDS];
    for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
    CCRU_GATE_IDS.forEach((id, i) => this.sigma.set(id, ids[i]));
    for (let i = 9; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [this.pi[i], this.pi[j]] = [this.pi[j], this.pi[i]]; }
  }
  setSwap(top: string | null, rare: string | null) { this.swap = top && rare ? [top, rare] : null; }
  inscribe(rt: any, t: number, own: HeadlineReading, foreign: HeadlineReading | null) {
    const log: any = { t, h: own.h, src: this.arm === 'Y' ? 'foreign' : 'own', gates: [] as any[], mem: [] as any[], decayed: 0 };
    if (this.kappa <= 0) return log;
    const src = this.arm === 'Y' ? foreign : own; if (!src) { log.missing = true; return log; }
    const gates: any[] = rt.qabbala.getGates(), byId = new Map(gates.map(g => [String(g.id), g]));
    const k = 1 - Math.pow(2, -(t - this.lastT) / this.halfLife); this.lastT = t;   // the inscribed part decays
    for (const [id, a] of this.amt) { const g = byId.get(id), d = a * k; if (g) { g.flux = Math.max(0, Number(g.flux) - d); } this.amt.set(id, a - d); log.decayed += d; }
    const targets: [any, number, string][] = [];   // each crossing's gate in her graph (a crossing with no gate here is left out, and the total shared over the rest)
    for (const [key, c] of Object.entries(src.cross)) {
      const [a, b] = key.split('>').map(Number); let g = gates.find(x => x.isOpen && x.source === a && x.target === b) ?? gates.find(x => x.source === a && x.target === b);
      if (!g) { log.unmatched = (log.unmatched ?? 0) + c; continue; }
      if (this.arm === 'S' && this.sigma.has(String(g.id))) g = byId.get(this.sigma.get(String(g.id))!) ?? g;
      if (this.swap && span(a, b) === this.swap[0]) { const [p, q] = this.swap[1].split('-').map(Number); g = gates.find(x => x.source === p && x.target === q) ?? gates.find(x => x.source === q && x.target === p) ?? g; }
      targets.push([g, c, key]); }
    const total = targets.reduce((u, x) => u + x[1], 0);
    for (const [g, c, key] of targets) {
      const w = (0.1 * this.kappa * c) / total, before = Number(g.flux); g.flux = Math.min(1, before + w); const add = g.flux - before;
      this.amt.set(String(g.id), (this.amt.get(String(g.id)) ?? 0) + add); log.gates.push([String(g.id), Math.round(add * 1e6) / 1e6, key]); }
    let wz = norm(src.listen).map((x, i) => 0.5 * x + 0.25 * norm(src.held)[i] + 0.25 * norm(src.zones)[i]);
    if (this.arm === 'S') { const p = Array(10).fill(0); wz.forEach((x, i) => { p[this.pi[i]] += x; }); wz = p; }
    const mem = rt.getMemory(), step = Number((rt as any).stepCount ?? t);
    wz.forEach((x, z) => { if (x <= 0) return; const fluxDelta = 0.5 * this.kappa * x;
      mem.append({ blockIndex: step, depth: step, targetZone: z, fluxDelta, phaseCoherence: 0.5, strainRelaxation: 0.025, kind: 'OTHER',
        eventDigest: createHash('sha256').update(`inscription1|${t}|${own.h}|${z}|${fluxDelta}`).digest('hex'), timestamp: step });
      log.mem.push([z, Math.round(fluxDelta * 1e6) / 1e6]); });
    return log;
  }
}

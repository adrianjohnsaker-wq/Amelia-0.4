// MOTOR-1 mechanism claims (M1-M4b). Usage: node analyse_motor1_mech.mjs <results dir> <out.json>
// Files: <regime>_<seed>_<on|off>.json from motor1.mjs. Paired by seed: every regime runs the same seeds.
// M1  consolidation: home persistence late, MOTOR minus DTID (the refrain adds to the record's own pull).
// M2  coupling kept: coupling late, MOTOR minus 0.9 x DT.
// M3  carry kept: carry index (in silence, the Outside's direction), MOTOR minus 0.9 x DT.
// M4a the well freezes her (control): home persistence late, MOTORW minus MOTOR.
// M4b the well saturates (control): territories at the end, MOTORW minus MOTOR.
// 10,000-draw bootstrap over seeds, two-sided p, Holm across the five (family alpha 0.05).
// GATE (any failure makes every verdict VOID): (1) non-steering: MOTOR and MOTORW with the subject on have the same passage,
// step for step, as their twins with it off; (2) S0: every B run's Outside shows lag-1 order before the reversal.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { rng } from './fep.mjs';

const [dir, outFile] = process.argv.slice(2);
const runs = readdirSync(dir).filter(f => f.endsWith('.json')).map(f => JSON.parse(readFileSync(`${dir}/${f}`, 'utf8')));
const get = (r, s, on) => runs.find(x => x.measures.regime === r && x.measures.seed === s && x.subject === on);
const seeds = [...new Set(runs.map(x => x.measures.seed))].sort((a, b) => a - b);

const lagOrdered = z => { const mi = (x, y) => { const j = new Map(), a = new Map(), b = new Map();
    for (let i = 0; i < x.length; i++) { const k = x[i] * 10 + y[i]; j.set(k, (j.get(k) ?? 0) + 1); a.set(x[i], (a.get(x[i]) ?? 0) + 1); b.set(y[i], (b.get(y[i]) ?? 0) + 1); }
    let s = 0; for (const [k, c] of j) s += (c / x.length) * Math.log((c * x.length) / (a.get(Math.floor(k / 10)) * b.get(k % 10))); return s; };
  const obs = mi(z.slice(0, -1), z.slice(1)), r = rng(77); let mx = 0;
  for (let k = 0; k < 20; k++) { const s = [...z]; for (let i = s.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [s[i], s[j]] = [s[j], s[i]]; } mx = Math.max(mx, mi(s.slice(0, -1), s.slice(1))); }
  return obs > mx; };
const bSeeds = seeds.filter(s => get('B', s, true));
const S0 = { seeds: bSeeds.length, ordered: bSeeds.filter(s => lagOrdered(get('B', s, true).outside.slice(0, 3000))).length };
S0.pass = S0.seeds > 0 && S0.ordered === S0.seeds;
const twins = [];
for (const r of ['MOTOR', 'MOTORW']) for (const s of seeds) { const a = get(r, s, true), b = get(r, s, false); if (a && b) twins.push(a.path === b.path); }
const NONSTEER = { pairs: twins.length, identical: twins.filter(Boolean).length, pass: twins.length > 0 && twins.every(Boolean) };
const GATE = { nonSteering: NONSTEER, S0, pass: NONSTEER.pass && S0.pass };

const S = seeds.filter(s => ['DT', 'DTID', 'MOTOR', 'MOTORW'].every(r => get(r, s, true)));
const m = (r, s) => get(r, s, true).measures;
const persist = x => x.refrain.persistence, terr = x => x.refrain.territoriesEnd, coup = x => x.coupling.late;
const carry = x => ((x.silence.before.plus - x.silence.before.minus) + (x.silence.late.minus - x.silence.late.plus)) / 2;
const CL = [
  { id: 'M1', name: 'M1 consolidation: home persistence late, MOTOR minus DTID', d: S.map(s => persist(m('MOTOR', s)) - persist(m('DTID', s))) },
  { id: 'M2', name: 'M2 coupling kept: coupling late, MOTOR minus 0.9 x DT', d: S.map(s => coup(m('MOTOR', s)) - 0.9 * coup(m('DT', s))) },
  { id: 'M3', name: 'M3 carry kept: carry index, MOTOR minus 0.9 x DT', d: S.map(s => carry(m('MOTOR', s)) - 0.9 * carry(m('DT', s))) },
  { id: 'M4a', name: 'M4a the well freezes her (control): home persistence late, MOTORW minus MOTOR', d: S.map(s => persist(m('MOTORW', s)) - persist(m('MOTOR', s))) },
  { id: 'M4b', name: 'M4b the well saturates (control): territories at the end, MOTORW minus MOTOR', d: S.map(s => terr(m('MOTORW', s)) - terr(m('MOTOR', s))) },
];

const rnd = rng(601);
function boot(d) { const out = []; for (let k = 0; k < 10000; k++) { let t = 0; for (let i = 0; i < d.length; i++) t += d[Math.floor(rnd() * d.length)]; out.push(t / d.length); } return out.sort((a, b) => a - b); }
const rows = CL.map(c => { const mean = c.d.reduce((u, v) => u + v, 0) / c.d.length, b = boot(c.d);
  const p = Math.min(1, 2 * Math.min(b.filter(v => v <= 0).length / b.length, b.filter(v => v >= 0).length / b.length));
  return { ...c, mean, p, b }; }).sort((x, y) => x.p - y.p);
let stop = false; const k = rows.length;
const primary = rows.map((c, i) => { const alpha = 0.05 / (k - i);
  const lo = c.b[Math.floor((alpha / 2) * c.b.length)], hi = c.b[Math.ceil((1 - alpha / 2) * c.b.length) - 1];
  let v; if (stop) v = 'UNDECIDED (Holm stop)'; else if (c.p <= alpha) v = c.mean > 0 ? 'SUPPORTED' : 'CONTRADICTED'; else { v = 'UNDECIDED'; stop = true; }
  if (!GATE.pass) v = 'VOID';
  return { id: c.id, claim: c.name, pairedSeeds: c.d.length, estimate: c.mean, interval: [lo, hi], p: c.p, alpha, verdict: v }; })
  .sort((x, y) => x.id.localeCompare(y.id));
const out = { schema: 'MOTOR1_MECH_V1', seeds: S, gate: GATE, primary };
writeFileSync(outFile, JSON.stringify(out, null, 2) + '\n');
console.log('GATE', JSON.stringify(GATE));
for (const p of primary) console.log(p.claim.slice(0, 92).padEnd(94), p.estimate.toFixed(3), `[${p.interval.map(v => v.toFixed(3)).join(', ')}]`, p.verdict);

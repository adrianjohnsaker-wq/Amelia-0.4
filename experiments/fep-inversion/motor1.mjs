// MOTOR-1 driver. Usage: node --experimental-strip-types motor1.mjs <regime> <seed> <steps> <out.json> <on|off>
//   regime: B (her own dynamics); DT (desire plus the Outside's trace); DTID (DT plus DISJ-2's deferring record, no refrain);
//   MOTOR (DTID plus REFRAIN-1's refrain: the whole motor); MOTORW (the well: no decay, no ceiling; the control).
//   on: the residual subject consumes every step and is asked for a readout every 500 steps (t = 499, 999, ...).
//   off: no observer at all (the non-steering twin).
// For MOTOR and MOTORW with the subject on, a second subject is fed her passage with time scrambled within each 500-step
// block (the confabulation control, as in CONJ-1). subject.mjs is unchanged.
import { run, measures } from './motor1_core.mjs';
import { Subject } from './subject.mjs';
import { rng } from './fep.mjs';
import { writeFileSync } from 'node:fs';

const [regime, seedS, stepsS, file, mode] = process.argv.slice(2), seed = Number(seedS), steps = Number(stepsS), on = mode === 'on';
const CONTROL = ['MOTOR', 'MOTORW'];
const subject = new Subject(), readouts = [], routes = [], evs = [];
const R = run(regime, seed, steps, on ? (t, ev) => { subject.consume(ev); routes.push(ev.route.join(''));
  if (CONTROL.includes(regime)) evs.push({ zone: ev.zone, act: ev.act, base: ev.base });
  if (t % 500 === 499) readouts.push({ t, ...subject.readout() }); } : null);
const m = measures(R, regime, seed, steps);
let scrambled = null;
if (on && CONTROL.includes(regime)) {
  const r = rng((seed ^ 0x5C4A) >>> 0), order = [];
  for (let b = 0; b < steps; b += 500) { const blk = [...Array(Math.min(500, steps - b)).keys()].map(i => b + i);
    for (let i = blk.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [blk[i], blk[j]] = [blk[j], blk[i]]; }
    order.push(...blk); }
  const sub = new Subject(); scrambled = [];
  order.forEach((s, t) => { const e = evs[s], prev = t > 0 ? evs[order[t - 1]].zone : e.zone;
    sub.consume({ zone: e.zone, hops: prev !== e.zone ? [[prev, e.zone]] : [], act: e.act, base: e.base });
    if (t % 500 === 499) scrambled.push({ t, ...sub.readout() }); });
}
writeFileSync(file, JSON.stringify({ measures: m, subject: on, path: R.path.join(''), routes: on ? routes : null,
  outside: R.out, readouts: on ? readouts : null, scrambled }) + '\n');
if (on) console.log(readouts.at(-1).words);

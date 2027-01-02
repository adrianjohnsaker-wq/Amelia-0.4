// The GEO-G8 hybrid ground, applied to her runtime's own gates. Same constants. Gate fields (base, scar, credit,
// sensed) live on her exported gates, so they persist with her state.
const WEAR = 0.2, EASE = 0.1, RUPTURE_AT = 0.5, CAP = 0.9, UPKEEP = 0.05, CREDIT = 2.0;
const ANCHOR = 't.currentZone=f,t.lastTransition={from:u,to:f,digest:D};';
const CALL = 'globalThis.__ground&&globalThis.__ground(s,u,m,a);';

// eased below zero, resistance falls toward 0, as in the experiments
const settle = g => { g.resistance = g.scar >= 0 ? g.base + Math.max(0, CAP - g.base) * g.scar : g.base * (1 + g.scar); };

// gates: her live gate list; origin: where the step began; route: zones reached, in order; seen: attended encounter
function ground(gates, origin, route, seen) {
  for (const g of gates) if (g.base === undefined) { g.base = g.resistance; g.scar = 0; }
  // what she senses: the peak of the latest Outside arrival, held until the next one
  if (seen && seen.channel !== 'SYNTHETIC_FIELD')
    gates[0].sensed = seen.attentionVector.indexOf(Math.max(...seen.attentionVector));
  const sensed = gates[0].sensed;
  if (sensed === undefined) return;                       // nothing sensed yet: ground unchanged
  const fed = route[route.length - 1] === sensed;
  const used = [];
  let from = origin;
  for (const to of route) {
    const g = gates.find(x => x.isOpen && x.source === from && x.target === to);
    if (g) { used.push(g); g.scar += WEAR * (1 - g.scar); }
    from = to;
  }
  for (let i = gates.length - 1; i >= 0; i--) {
    const g = gates[i];
    if (g.credit === undefined) continue;
    if (fed && used.includes(g)) g.credit = CREDIT;
    else if ((g.credit -= UPKEEP) <= 0) gates.splice(i, 1);
  }
  used.forEach(settle);
  const last = used[used.length - 1];
  if (last && gates.includes(last) && last.scar >= RUPTURE_AT && sensed !== last.source &&
      !gates.some(g => g.source === last.source && (g.credit !== undefined || g.target === sensed))) {
    const natives = gates.filter(g => g.credit === undefined);
    const mean = k => natives.reduce((s, g) => s + (k === 'resistance' ? g.base : g[k]), 0) / natives.length;
    gates.push({ id: `rupture-${last.source}-${sensed}`, label: 'rupture', source: last.source, target: sensed,
      isOpen: true, flux: mean('flux'), permeability: mean('permeability'), resistance: mean('resistance'),
      base: mean('resistance'), scar: 0, credit: CREDIT });
  }
  if (fed) for (const g of used) { if (gates.includes(g)) { g.scar -= EASE * (1 + g.scar); g.scar = Math.max(-1, g.scar); settle(g); } }
}
module.exports = { ANCHOR, CALL, ground };

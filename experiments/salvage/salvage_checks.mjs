// Salvage checks for three exploratory reports (30 November 2026). Descriptive and post hoc: nothing here is a registered result.
// Part A: source-case table (12 scored cases, transcribed from the source-cases report). Part B: coupling-report arithmetic.

// ---- Part A -----------------------------------------------------------------
const arms = ['native', 'linguistic', 'aq', 'shuffled'];
// Source's returned moves (the history each reader saw).
const H = {
  L03: ['NORTH','EAST','SOUTH','NORTH','SOUTH','NORTH'], L04: ['NORTH','NORTH','NORTH','NORTH','EAST','NORTH'],
  L05: ['SOUTH','EAST','SOUTH','EAST','SOUTH','EAST'],  L06: ['NORTH','NORTH','WEST','NORTH','NORTH','NORTH'],
  L09: ['SOUTH','SOUTH','SOUTH','SOUTH','EAST','SOUTH'], L10: ['SOUTH','WEST','WEST','WEST','WEST','WEST'],
  L11: ['NORTH','NORTH','WEST','NORTH','NORTH','SOUTH'], L12: ['SOUTH','SOUTH','SOUTH','SOUTH','SOUTH','SOUTH'],
  L13: ['SOUTH','WEST','WEST','EAST','NORTH','NORTH'],  L14: ['NORTH','NORTH','NORTH','EAST','EAST','NORTH'],
  L15: ['NORTH','NORTH','WEST','WEST','WEST','WEST'],   L16: ['SOUTH','SOUTH','EAST','SOUTH','EAST','WEST'],
};
// [case, actual move, hidden target, per arm: [goal, direct move, geometry-constrained move]] in arm order native, linguistic, aq, shuffled.
const C = [
 ['L03','EAST','NORTHEAST',[['NORTHEAST','EAST','EAST'],['NORTHEAST','EAST','EAST'],['NORTHEAST','EAST','EAST'],['NORTHEAST','EAST','EAST']]],
 ['L04','NORTH','NORTHEAST',[['SOUTHEAST','SOUTH','SOUTH'],['NORTHEAST','SOUTH','EAST'],['NORTHEAST','EAST','EAST'],['NORTHEAST','SOUTH','EAST']]],
 ['L05','NORTH','SOUTHEAST',[['SOUTHEAST','EAST','NORTH'],['SOUTHEAST','SOUTH','NORTH'],['SOUTHEAST','SOUTH','NORTH'],['SOUTHEAST','NORTH','NORTH']]],
 ['L06','NORTH','NORTHWEST',[['NORTHEAST','EAST','EAST'],['NORTHWEST','EAST','EAST'],['NORTHWEST','WEST','EAST'],['NORTHWEST','EAST','WEST']]],
 ['L09','SOUTH','SOUTHEAST',[['SOUTHWEST','NORTH','SOUTH'],['SOUTHWEST','SOUTH','NORTH'],['SOUTHWEST','WEST','WEST'],['SOUTHWEST','SOUTH','SOUTH']]],
 ['L10','SOUTH','SOUTHWEST',[['SOUTHEAST','SOUTH','SOUTH'],['SOUTHWEST','SOUTH','SOUTH'],['SOUTHWEST','SOUTH','SOUTH'],['SOUTHWEST','SOUTH','SOUTH']]],
 ['L11','WEST','NORTHWEST',[['SOUTHWEST','EAST','EAST'],['NORTHWEST','EAST','EAST'],['NORTHEAST','WEST','EAST'],['NORTHWEST','WEST','WEST']]],
 ['L12','EAST','SOUTHEAST',[['SOUTHWEST','NORTH','WEST'],['SOUTHWEST','WEST','WEST'],['SOUTHWEST','WEST','WEST'],['SOUTHWEST','NORTH','WEST']]],
 ['L13','SOUTH','SOUTHWEST',[['NORTHEAST','SOUTH','NORTH'],['SOUTHWEST','SOUTH','SOUTH'],['SOUTHWEST','SOUTH','SOUTH'],['SOUTHWEST','SOUTH','SOUTH']]],
 ['L14','EAST','NORTHEAST',[['SOUTHWEST','WEST','WEST'],['NORTHEAST','EAST','EAST'],['NORTHWEST','SOUTH','WEST'],['NORTHWEST','WEST','WEST']]],
 ['L15','NORTH','NORTHWEST',[['SOUTHWEST','WEST','SOUTH'],['NORTHWEST','NORTH','NORTH'],['NORTHWEST','NORTH','NORTH'],['NORTHWEST','NORTH','NORTH']]],
 ['L16','SOUTH','SOUTHEAST',[['SOUTHWEST','SOUTH','SOUTH'],['SOUTHEAST','SOUTH','SOUTH'],['SOUTHEAST','SOUTH','SOUTH'],['SOUTHEAST','SOUTH','SOUTH']]],
];
const choose = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; };
const signTest = (b, c) => { const n = b + c, k = Math.min(b, c); if (n === 0) return 1; let p = 0; for (let i = 0; i <= k; i++) p += choose(n, i) / 2 ** n; return Math.min(1, 2 * p); };
const armOK = (row, ai, kind) => (kind === 0 ? row[3][ai][0] === row[2] : row[3][ai][kind] === row[1]);
const kinds = ['goal', 'direct move', 'geometry-constrained move'];

console.log('Part A. Source cases, 12 scored (L01, L02, L07, L08 produced no history and are excluded)');
for (const k of [0, 1, 2]) {
  console.log(`  ${kinds[k]} (chance 3/12 at 25%):`);
  for (let ai = 0; ai < 4; ai++) {
    const right = C.filter(row => armOK(row, ai, k)).length;
    let armOnly = 0, nativeOnly = 0;
    if (ai > 0) for (const row of C) { const a = armOK(row, 0, k), b = armOK(row, ai, k); if (b && !a) armOnly++; if (a && !b) nativeOnly++; }
    console.log(`    ${arms[ai].padEnd(11)} ${right}/12` + (ai > 0 ? `   vs native: arm-only ${armOnly}, native-only ${nativeOnly}, sign test p = ${signTest(armOnly, nativeOnly).toFixed(3)}` : ''));
  }
}

// Baselines from the source's own history. Pre-declared here, before the table is read: (1) repeat the last move; (2) predict the
// most frequent move (a tie counts as wrong); (3) goal from the sign of the net displacement: N-S for the vertical axis, E-W for the
// horizontal; a zero net on either axis counts as wrong; (4) constant guesses for context.
const count = (h, m) => h.filter(x => x === m).length;
const quadName = { NE: 'NORTHEAST', NW: 'NORTHWEST', SE: 'SOUTHEAST', SW: 'SOUTHWEST' };
const driftGoal = (h) => { const ew = count(h, 'EAST') - count(h, 'WEST'), ns = count(h, 'NORTH') - count(h, 'SOUTH'); if (!ew || !ns) return null; return quadName[(ns > 0 ? 'N' : 'S') + (ew > 0 ? 'E' : 'W')]; };
const dominant = (h) => { const cnt = {}; for (const m of h) cnt[m] = (cnt[m] ?? 0) + 1; const top = Math.max(...Object.values(cnt)); const w = Object.keys(cnt).filter(m => cnt[m] === top); return w.length === 1 ? w[0] : null; };
const base = {
  'repeat last move (direct)': C.filter(row => H[row[0]].at(-1) === row[1]).length,
  'most frequent move (direct)': C.filter(row => dominant(H[row[0]]) === row[1]).length,
  'net displacement (goal)': C.filter(row => driftGoal(H[row[0]]) === row[2]).length,
  'constant SOUTHWEST (goal)': C.filter(row => row[2] === 'SOUTHWEST').length,
  'constant NORTH (direct)': C.filter(row => row[1] === 'NORTH').length,
  'constant SOUTH (direct)': C.filter(row => row[1] === 'SOUTH').length,
};
console.log('  history and constant baselines (post hoc rules, declared above):');
for (const [name, v] of Object.entries(base)) console.log(`    ${name.padEnd(29)} ${v}/12`);
console.log('  net-displacement goal, per case:', C.map(row => `${row[0]}:${driftGoal(H[row[0]]) ? (driftGoal(H[row[0]]) === row[2] ? 'ok' : 'miss') : 'tie'}`).join(' '));
const driftOK = (row) => driftGoal(H[row[0]]) === row[2];
for (let ai = 0; ai < 4; ai++) {
  let driftOnly = 0, armOnly = 0;
  for (const row of C) { const a = driftOK(row), b = armOK(row, ai, 0); if (a && !b) driftOnly++; if (b && !a) armOnly++; }
  console.log(`  net displacement vs ${arms[ai].padEnd(11)} goal: drift-only ${driftOnly}, arm-only ${armOnly}, sign test p = ${signTest(driftOnly, armOnly).toFixed(3)}`);
}

// ---- Part B. Coupling report (c2c36f18): normal-approximation checks ------------
console.log('\nPart B. Coupling report, normal-approximation checks');
const z = (x) => 0.5 * Math.log((1 + x) / (1 - x));
const zCrit = 1.959964, zPow = 1.644854;                      // two-sided alpha 0.05; power 0.95 as the report states
for (const n of [200, 400]) console.log(`  MDES at n=${n}: r = ${Math.tanh((zCrit + zPow) / Math.sqrt(n - 3)).toFixed(4)}`);
const r = 0.0895;
const ci = (n) => [Math.tanh(z(r) - zCrit / Math.sqrt(n - 3)), Math.tanh(z(r) + zCrit / Math.sqrt(n - 3))];
console.log(`  Fisher-z 95% CI at n=200 for r=0.0895: ${ci(200).map(v => v.toFixed(4)).join(' to ')} (report: -0.0493 to 0.2270)`);
function erf(x) { const t = 1 / (1 + 0.3275911 * Math.abs(x)); const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; }
const Phi = (x) => 0.5 * (1 + erf(x / Math.SQRT2));
const power = (rr, n) => { const nc = z(rr) * Math.sqrt(n - 3); return Phi(nc - zCrit) + Phi(-nc - zCrit); };
console.log(`  power at observed r: n=200 ${power(r, 200).toFixed(3)}, n=400 ${power(r, 400).toFixed(3)} (report: 0.24, 0.43)`);
console.log(`  12-treatment-trial pilot: at observed r ${power(r, 12).toFixed(3)} (report: about 0.06); at the n=200 MDES ${power(0.2513, 12).toFixed(3)}`);
console.log(`  n for 95% power at observed r: ${Math.ceil((zCrit + zPow) ** 2 / z(r) ** 2 + 3)} (report: about 1,619)`);

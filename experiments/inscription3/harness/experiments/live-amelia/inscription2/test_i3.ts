/**
 * Checks of the INSCRIPTION-3 statistics before the seal (REGISTRATION.md, Amendment 7). Not a result.
 *   1. The exact sign-flip (stats3.ts) agrees with INSCRIPTION-2's sign-flip (hyp2l) on random vectors.
 *   2. INSCRIPTION-2 at the state level (copies 1-12 as six states, Amendment 4, item 5): C2 p = 0.125, C3 p = 0.016.
 *   3. Holm applies the step-down rule at alpha 0.05 across three tests.
 */
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { signFlipUpper } from '../hyp2l/hyp2l';
import { holm } from '../dee2l/dee2l';
import { signFlipExact } from './stats3';

const HERE = dirname(fileURLToPath(import.meta.url));
let seed = 7;
const rnd = () => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return seed / 4294967296; };
let worst = 0;
for (let n = 4; n <= 12; n++) for (let rep = 0; rep < 20; rep++) {
  const x = Array.from({ length: n }, () => (rnd() - 0.35) * 40);
  worst = Math.max(worst, Math.abs(signFlipExact(x).p - signFlipUpper(x).p));
}
console.log(`1. exact sign-flip vs INSCRIPTION-2's test, random vectors n = 4..12: largest difference in p = ${worst}`);

const R2 = JSON.parse(readFileSync(join(HERE, '../../../../source/inscription2-RESULT.json'), 'utf8'));
const states = (d: number[]) => Array.from({ length: 6 }, (_, k) => (d[2 * k] + d[2 * k + 1]) / 2);
for (const idx of [1, 2]) {
  const claim = R2.claims[idx];
  const t = signFlipExact(states(claim.perCopy));
  console.log(`2. ${claim.name} at the state level: p = ${t.p} (copy-level p = ${claim.p}; mean of the six state contrasts ${t.mean.toFixed(2)} steps)`);
}

const rows = holm([{ name: 'a', p: 0.001 }, { name: 'b', p: 0.02 }, { name: 'c', p: 0.5 }], 0.05);
console.log(`3. Holm: ${rows.map(r => `${r.name} p ${r.p} threshold ${r.threshold.toFixed(4)} survives ${r.survives}`).join('; ')}`);

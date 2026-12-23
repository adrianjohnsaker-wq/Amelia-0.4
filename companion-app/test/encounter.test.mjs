import assert from 'node:assert';
import { reduce } from '../supabase/functions/amelia-remember/encounter.js';
assert.strictEqual(reduce('123 !!'), null);
const r = reduce('Amelia'); // 1+13+5+12+9+1 = 41 -> zone 5
assert.strictEqual(r.zone, 5);
assert.strictEqual(r.vector[5], 1);
const s = reduce('a b');
assert.strictEqual(s.zone, 3);
assert.deepStrictEqual(s.vector, [0, 0.25, 0.25, 0.5, 0, 0, 0, 0, 0, 0]);
console.log('encounter checks passed');

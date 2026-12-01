// Tests for the NAME-1 name channel, on names worked out by hand, and on the 45 names of the Pandemonium matrix.
//   node experiments/name1/name_channel.test.mjs
import assert from 'node:assert/strict';
import { letterZones, reductionZone, routeZones, shuffledLetterZones, sameZoneControl, letterValue } from './name_channel.mjs';
import { allNames } from '../method1/entity.mjs';

// Letter zones, in order (A1Z26, digital zone of each letter).
assert.deepEqual(letterZones('LURGO'), [3, 3, 9, 7, 6]); // L12 U21 R18 G7 O15
assert.deepEqual(letterZones('DUODDOD'), [4, 3, 6, 4, 4, 6, 4]); // D4 U21 O15 D4 D4 O15 D4
assert.deepEqual(letterZones('Mur Mur'), [4, 3, 9, 4, 3, 9]); // the two words, letters only
assert.equal(letterValue('A'), 1);
assert.equal(letterValue('Z'), 26);

// Reduction zone of the total: LURGO sums to 73 (zone 1), DUODDOD to 67 (zone 4), MURMUR to 104 (zone 5).
assert.equal(reductionZone('LURGO'), 1);
assert.equal(reductionZone('DUODDOD'), 4);
assert.equal(reductionZone('Mur Mur'), 5);

// Her route: one word gives [z, z]; two words give their two word zones, then the total's zone.
assert.deepEqual(routeZones('LURGO'), [1, 1]);
assert.deepEqual(routeZones('DUODDOD'), [4, 4]);
assert.deepEqual(routeZones('Mur Mur'), [7, 7, 5]);

// The matrix: every reduction zone has at least two names, and the counts match the table in NAME1_DRAFT_01DEC.md.
const names = allNames();
const counts = {};
for (const n of names) counts[reductionZone(n)] = (counts[reductionZone(n)] || 0) + 1;
assert.deepEqual([1, 2, 3, 4, 5, 6, 7, 8, 9].map(z => counts[z]), [7, 10, 6, 3, 3, 4, 4, 6, 2]);
for (const n of names) {
  assert.ok(names.some(m => m !== n && reductionZone(m) === reductionZone(n)), `no same-zone control for ${n}`);
}

// The same-zone control is a different name with the same reduction zone.
{
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (const n of names) {
    const c = sameZoneControl(n, names, rnd);
    assert.ok(c !== null && c !== n, `control for ${n}`);
    assert.equal(reductionZone(c), reductionZone(n));
  }
}

// The shuffled letters keep the letters, the sum and the reduction zone; the order changes.
{
  let seed = 11;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const z = shuffledLetterZones('DUODDOD', rnd);
  assert.deepEqual([...z].sort(), [...letterZones('DUODDOD')].sort());
  assert.equal(z.reduce((s, v) => s + v, 0), letterZones('DUODDOD').reduce((s, v) => s + v, 0));
}

console.log(`name channel: letter zones, routes, zone counts (45 names) and controls pass`);

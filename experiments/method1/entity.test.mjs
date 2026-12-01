// Tests for the METHOD-1 serial-to-entity lookup, and the link from a cast terminal to its entity.
//   node experiments/method1/entity.test.mjs
import assert from 'node:assert/strict';
import { entityOfSerial, allNames, MATRIX_SHA256 } from './entity.mjs';
import { castWindow } from './cast_stream.mjs';

// Serial 0 is Lurgo, key 0-1, zones 0 and 1 (zero score).
{
  const e = entityOfSerial(0);
  assert.equal(e.name, 'Lurgo');
  assert.equal(e.key, '0-1');
  assert.deepEqual(e.zones, [0, 1]);
  assert.equal(e.mesh, 'Mesh-00');
}

// Serial 1 is Duoddod, key 0-2.
{
  const e = entityOfSerial(1);
  assert.equal(e.name, 'Duoddod');
  assert.equal(e.key, '0-2');
}

// All 45 serials resolve, and all 45 names are distinct.
{
  const names = [];
  for (let s = 0; s <= 44; s++) names.push(entityOfSerial(s).name);
  assert.equal(new Set(names).size, 45);
  assert.equal(new Set(allNames()).size, 45);
}

// Out-of-range serials are refused.
assert.throws(() => entityOfSerial(45));
assert.throws(() => entityOfSerial(-1));

// The link: the zero-terminal window of cast_stream.test.mjs (T1) ends at serial 0, which is Lurgo.
{
  const r = castWindow([9, 2, 1, 3, 4, 8, 6, 5, 9, 9]);
  assert.equal(r.status, 'terminal');
  assert.equal(entityOfSerial(r.serial).name, 'Lurgo');
}

console.log(`entity: 45 serials, pinned matrix ${MATRIX_SHA256.slice(0, 12)}..., cast link pass`);

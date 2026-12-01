// Exact-match tests for the METHOD-1 stream deal, on windows whose results are worked out by hand.
//   node experiments/method1/cast_stream.test.mjs
import assert from 'node:assert/strict';
import { castWindow } from './cast_stream.mjs';

// T1, zero terminal (Lurgo). Cross 9,2,1,3,4; hand 8,6,5,9,9.
//   8 pairs with the 1 (7); 6 pairs with the 3 (3); 5 pairs with the 4 (1); the 9s find no 0.
//   Pairs 11. Unpaired cross: 9 and 2, cost 11. Score 0, so the game ends at serial 0.
{
  const r = castWindow([9, 2, 1, 3, 4, 8, 6, 5, 9, 9]);
  assert.equal(r.status, 'terminal');
  assert.equal(r.cumulative, 0);
  assert.equal(r.serial, 0);
  assert.equal(r.aeons.length, 1);
  assert.equal(r.aeons[0].pairTotal, 11);
  assert.equal(r.aeons[0].unpaired, 11);
}

// T2, the window runs out with a positive total. Cross 1,2,3,4,5; hand 8,7,6,5,4.
//   Pairs 7 + 5 + 3 + 1 + 1 = 17, nothing unpaired. Score 17 is positive and the window has no more values.
{
  const r = castWindow([1, 2, 3, 4, 5, 8, 7, 6, 5, 4]);
  assert.equal(r.status, 'exhausted_positive');
  assert.equal(r.cumulative, 17);
  assert.equal(r.serial, null);
}

// T3, out of range. Cross 9,9,9,9,9; hand 1,2,3,4,5. No hand value finds its partner, so the unpaired cross costs 45.
//   Score -45, which is beyond the Mesh range 0 to 44: the cast writes nothing.
{
  const r = castWindow([9, 9, 9, 9, 9, 1, 2, 3, 4, 5]);
  assert.equal(r.status, 'out_of_range');
  assert.equal(r.cumulative, -45);
  assert.equal(r.serial, null);
}

// T4, the largest serial in range. Cross 9,9,9,9,8; hand 9,9,9,9,9. Unpaired cross costs 44. Score -44: serial 44.
{
  const r = castWindow([9, 9, 9, 9, 8, 9, 9, 9, 9, 9]);
  assert.equal(r.status, 'terminal');
  assert.equal(r.cumulative, -44);
  assert.equal(r.serial, 44);
}

// T5, two aeons, accumulated to zero. Aeon 1 scores 17 (as T2), so the game continues. Aeon 2: cross 4,4,3,3,3 and
//   hand 9,9,9,9,9 find no partners (a nine needs a zero, and there are none), so the unpaired cross costs 17. Score -17.
//   The cumulative total is 0: the game ends at serial 0.
{
  const r = castWindow([1, 2, 3, 4, 5, 8, 7, 6, 5, 4, 4, 4, 3, 3, 3, 9, 9, 9, 9, 9]);
  assert.equal(r.status, 'terminal');
  assert.equal(r.aeons.length, 2);
  assert.equal(r.aeons[0].score, 17);
  assert.equal(r.aeons[1].score, -17);
  assert.equal(r.cumulative, 0);
  assert.equal(r.serial, 0);
}

// T6, too short for an aeon.
{
  const r = castWindow([1, 2, 3]);
  assert.equal(r.status, 'too_short');
  assert.equal(r.aeons.length, 0);
}

// T7, a full 45-value window: four aeons of the T2 pattern (17 each, cumulative 17, 34, 51, 68), then five values
//   that are too few for another aeon. The window runs out with a positive total.
{
  const block = [1, 2, 3, 4, 5, 8, 7, 6, 5, 4];
  const r = castWindow([...block, ...block, ...block, ...block, 1, 1, 1, 1, 1]);
  assert.equal(r.aeons.length, 4);
  assert.deepEqual(r.aeons.map(a => a.cumulative), [17, 34, 51, 68]);
  assert.equal(r.status, 'exhausted_positive');
  assert.equal(r.cumulative, 68);
}

// Input is checked: zeros are not in the stream's alphabet.
assert.throws(() => castWindow([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]));

console.log('cast_stream: 7 hand-computed windows and the input check pass');

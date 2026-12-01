// METHOD-1 stream deal (experiments/METHOD1_DRAFT_01DEC.md, "The cast"). One game over a window of stream values.
// Cards are the stream's values in arrival order (integers 1 to 9; repeats allowed; no zeros).
// An aeon uses ten consecutive values: the first five are the cross (Set One, read in the order top, left, right,
// centre, bottom); the next five are the hand (Set Two), revealed in order. Each hand value pairs with the first free
// cross value that sums to nine with it. A pair scores the absolute difference of its two values; each unpaired cross
// value costs its face value; unpaired hand values cost nothing. Aeon score = pair total - unpaired cross total.
// The game continues while the cumulative total is positive and ends at zero or less.
// Status: 'terminal' (serial = |cumulative|, 0 to 44; zero is serial 0, Lurgo), 'exhausted_positive' (the window runs out
// with a positive total: writes nothing), 'out_of_range' (|cumulative| above 44: writes nothing; a first aeon of five
// nines reaches -45), 'too_short' (fewer than ten values: no aeon). The Subdecadence module throws for the third case;
// this deal writes nothing instead, as the design requires.

export function castWindow(values) {
  if (!Array.isArray(values) || !values.every(v => Number.isInteger(v) && v >= 1 && v <= 9)) {
    throw new Error('stream values must be integers from 1 to 9');
  }
  const aeons = [];
  let cumulative = 0;
  let pos = 0;
  while (values.length - pos >= 10) {
    const cross = values.slice(pos, pos + 5);
    const hand = values.slice(pos + 5, pos + 10);
    pos += 10;
    const free = cross.map(v => ({ v, used: false }));
    let pairTotal = 0;
    for (const h of hand) {
      const k = free.findIndex(c => !c.used && c.v + h === 9);
      if (k >= 0) {
        free[k].used = true;
        pairTotal += Math.abs(free[k].v - h);
      }
    }
    const unpaired = free.filter(c => !c.used).reduce((s, c) => s + c.v, 0);
    const score = pairTotal - unpaired;
    cumulative += score;
    aeons.push({ cross, hand, pairTotal, unpaired, score, cumulative });
    if (cumulative <= 0) break;
  }
  let status;
  if (aeons.length === 0) status = 'too_short';
  else if (cumulative > 0) status = 'exhausted_positive';
  else if (-cumulative > 44) status = 'out_of_range';
  else status = 'terminal';
  const serial = status === 'terminal' ? Math.abs(cumulative) : null;
  return { status, cumulative, serial, aeons };
}

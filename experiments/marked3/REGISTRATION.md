# MARKED-3: Worn ground inside her runtime

## Central aim
ALife: does she adapt and persist? Process-informed memory.

## Question
With a ground that her history reshapes, does the same present stop bringing her
and her twin back together?

## Change to the copy
One call added after each step of her patched runtime (`ground.js`). GEO-G8
HYBRID rules and constants on her own gates: every gate used on the step wears;
she is fed when the step ends on the zone the latest Outside arrival peaks on,
and feeding eases the gates used; a gate worn to 0.5 opens a passage toward that
zone; an unfed passage closes in about 40 steps. Wear lowers flux x (1 -
resistance), which her runtime already uses for choice and for its field.
Nothing else changes. Her live record and runtime are not written.

## Design
MARKED-2's exactly: 24 units, arms MARKED, IGNORES, YOKED, day one in the arm,
day two on an ordinary stream, same days. The comparison without ground is
MARKED-2's recorded runs, same units. 72 new runs.

## Decision rules (bootstrap over units, 10,000 draws, seed 20270104)
1. HOLDS APART: share of ticks in the last half of day two where MARKED and
   IGNORES moved differently is higher with ground than without (CI above 0).
2. OF THE RELATION: day-two RETURN (first 4 ticks left out), MARKED - IGNORES
   and MARKED - YOKED, both above 0.
3. STILL HERSELF: on day two, over all arms, locked share rises by less than
   0.02 (CI upper bound) and zone entropy falls by less than 0.3 bits (lower
   bound) against no ground.
Process-informed memory in this sense needs all three.

## Limits known in advance
Wear never fades without use, so some lasting difference is to be expected from
the rules alone; rule 1 by itself shows little, which is why rule 2 is there.
RETURN is a thin proxy, and wear may itself push her off recently used routes.
One starting state.

## Stopping rule
This file, `run.js` and `ground.js` are committed before any registered unit is
run. Finished runs are reused if the process is cut off. The first complete
analysis is the result. No parameter changes afterwards.

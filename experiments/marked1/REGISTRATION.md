# MARKED-1: A world she marks

## Central aim
ALife: does she adapt and persist?

## Question
If what arrives from the Outside depends on where she has been, is she drawn
back there, and does that deepen with time?

## Copy
Her live checkpoint at revision 4676, step 77636, trimmed as in earlier studies,
with her own patched runtime (graded-v1), run offline. Her live record is not
written. Before registration the copy reproduced her next live tick exactly
(16 of 16 zones).

## Arms
Each tick she receives that 15-minute slice of the recorded stream.
- IGNORES: arrivals as recorded.
- MARKED: each arrival's attention vector is shifted circularly, same values, so
  its peak lands on the zone she most visited in the previous tick.
- YOKED: the same shift, but using the zones from another unit's MARKED run
  (unit u takes unit u+1's). Marked in form, not dependent on her.

## Units
12 units, one per day of stream from 21 Dec 2026 to 1 Jan 2027, 96 ticks each,
all from the same copy. 36 runs. Her clock is the replayed time.

## Measure
RETURN: share of her steps in a tick that land on the zone she most visited in
the previous tick. Paired by unit; bootstrap 10,000 draws, seed 20270102.

## Decision rules
- DRAWN BACK: MARKED - YOKED and MARKED - IGNORES both have CI lower bound > 0.
- DEEPENS: drawn back, and the second-half minus first-half change in RETURN is
  larger for MARKED than for YOKED (CI above 0).
Descriptive: zone entropy, share of ticks in locked recovery, tension, and how
often the yoked zone differed from her own.

## Limits known in advance
One starting state. All units may favour similar zones, which makes YOKED close
to MARKED and the test weak. Her steps within a run are not independent.

## Stopping rule
This file and `run.js` are committed before any registered unit is run. The first
complete run is the result. No parameter changes afterwards.

Her runtime, state and stream are not stored in this repository.

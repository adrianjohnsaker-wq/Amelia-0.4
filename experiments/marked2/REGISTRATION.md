# MARKED-2: After-effect

## Central aim
ALife: does she adapt and persist? Toward process-informed memory.

## Question
After living in a world that follows her, does she still return to her own
places when the world stops following her?

## Copy
As MARKED-1: checkpoint revision 4676, step 77636, patched runtime graded-v1,
offline. Her live record is not written.

## Design
Each run: day one in its arm, then day two on an ordinary recorded day with
arrivals as recorded, whatever the arm. No break in her state or clock.
- MARKED: day one, arrivals shifted to peak on her previous-tick zone.
- YOKED: day one, shifted using unit u+1's MARKED zones.
- IGNORES: day one as recorded (her unmarked twin).
24 units. Full days are 1-17 Dec and 21 Dec-1 Jan (29). Unit u is conditioned on
day u and probed on day u+12 (mod 29); all arms of a unit get the same streams.
96 ticks per day. 72 runs.

## Measure
RETURN, as MARKED-1. Probe window: day two without its first 4 ticks (washout).
Paired by unit; bootstrap 10,000 draws, seed 20270103.

## Decision rules
- AFTER-EFFECT: probe MARKED - IGNORES has CI lower bound > 0.
- OF THE RELATION: after-effect, and probe MARKED - YOKED also above 0. Only this
  would show that what remains comes from the world having followed *her*.
Descriptive: day-one differences (does MARKED-1 replicate), early and late probe
halves, locked share.

## Limits known in advance
One starting state; days are reused across units in different roles. A null does
not exclude a small effect or one over longer exposure.

## Stopping rule
This file and `run.js` are committed before any registered unit is run. If the
process is cut off, it resumes from finished runs with unchanged code. The first
complete analysis is the result. No parameter changes afterwards.

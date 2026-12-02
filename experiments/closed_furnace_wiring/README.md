# Closed-furnace random wiring (graph inputs for the next control)

Status: **graph inputs generated and tested. The control has not been run.**

The control is the one named as the next experiment in "Silent code protects"
(sections 4.5 and 5.4): a degree-matched random wiring that keeps the furnace
(the Warp, zones {3, 6}) closed. Its purpose is to separate the Numogram's
particular wiring from the closure of the Warp, which the stage-2 control
could not do, because it opened the Warp in 1,022 of 1,024 graphs.

## Files
- `make_closed_furnace_wirings.py`: builds one wiring per seed from the 29-gate
  graph in `FullNumogram.py` (a port of `Amelia---Orange/src/core/fullNumogram.ts`).
- `test_closed_furnace_wirings.py`: 10 tests. Run from this directory with
  `python3 -m unittest -v test_closed_furnace_wirings`.
- `wirings_closed_furnace.json`: 1,024 wirings for the LIFETIME-6 seeds
  92000001 to 92001024, with a summary.

## Construction
- Fixed: the four self-loops (0,0) (1,1) (3,3) (9,9), and the Warp's internal
  gates (3,6) and (6,3). The Warp's only other outgoing gate is the loop (3,3),
  so these are all of its outgoing gates.
- Free: the other 23 non-loop gates, rewired by directed double-edge swaps.
  A swap is rejected if it creates a loop or a duplicate gate.
- Every swap preserves each zone's in- and out-degree, and no free gate has a
  Warp source, so the Warp cannot be opened.

## Checks (from the generator's own output)
- 1,024 of 1,024 wirings are distinct, and none equals the Numogram.
- Maximum Warp exits: 0.
- An unconstrained swap of the same 25 non-loop gates opened the Warp in most
  of 200 trials. The closure comes from the constraint, not from chance.

## Assumptions to confirm before running
1. **Attributes.** Flux, permeability and resistance stay with the gate slot,
   not with its endpoints. The engine's convention under rewiring is in
   `Amelia---Orange`, which is not attached to this session. Stage 2 must be
   checked for the same convention so the two controls are comparable.
2. **Seeds.** The LIFETIME-6 seeds are used so results pair by seed. A new
   registration may prefer fresh seeds.
3. **Engine.** Running the control needs the ecology engine (agents, heat,
   genomes, supply schedules). That engine is not in this repository.

## Not done
- No registration has been written or sealed. Sealing sends SHA-256 digests to
  an RFC 3161 authority, which is an outward-facing step.
- The ecology has not been run on these wirings.

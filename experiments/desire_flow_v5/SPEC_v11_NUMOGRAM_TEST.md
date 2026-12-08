# SPEC v11: testing the Numogram's own contribution to novel viable flow

Status: written before any registered run. Sealed with `REGISTER_31_32_NUMOGRAM.md`.

## 0. Purpose

Registers 27–30 showed what the jump extension does. They did not test the Numogram. This spec holds the jump extension
fixed (rate 0.1, scope Warp, greedy choice) and varies the Numogram's structure. The question: does the Numogram's own
structure produce the novel viable flow, or does any gate graph do so? Two structural variables are tested, one per
register. Every arm runs the jump extension, so any difference is a difference in the Numogram's structure.

## 1. The Numogram variables

- **Topology (Register 31).** The canonical 29 directed gates (`FullNumogram.FULL_NUMOGRAM_GATES`) against a
  degree-preserving rewiring of the same 29 gates (`rewire.py`). The rewiring keeps every zone's out-degree and
  in-degree, keeps the four self-loops, keeps each gate's flux, permeability and resistance with its gate slot, and
  changes only the endpoints. The rewiring is seed-specific (`rewire_gates(seed)`). Measured: whether the Warp closed
  class {3, 6} survives in the rewired graph.
- **Gate transform (Register 32).** The canonical gates with the runtime's gate transform on (CANON) against the same
  gates with the transform off (NOTRANSFER): gate permeability does not move and no activation moves along a gate.
  Zones still evolve, and the memory and governor still run. Selection is unchanged.

Both registers use the jump extension exactly as in SPEC v10 section 1: rate 0.1, scope `warp`, from {3, 6} to a uniform
zone outside {3, 6}. The scope is defined by the zone labels {3, 6}, not by the graph, so under REWIRE the jump still
starts from zones 3 and 6 even where the rewired graph has no closed class there. This is disclosed as a limit.

## 2. Registrations

Common: τ = 0 (greedy), w = 1, leak = 0; seed as the unit, paired by seed; percentile bootstrap over seeds, B = 10 000,
`random.Random(12345)`; two-sided 97.5% per primary.

- **Register 31 (topology).** Seeds 18 410–18 709 (n = 300). Arms CANON and REWIRE.
  - P1. Novel viable outputs per event, CANON − REWIRE.
  - P2. Viable outputs per event, CANON − REWIRE.
- **Register 32 (gate transform).** Seeds 18 710–19 009 (n = 300). Arms CANON and NOTRANSFER.
  - P1. Novel viable outputs per event, CANON − NOTRANSFER.
  - P2. Viable outputs per event, CANON − NOTRANSFER.

Reading, per primary: DIFFERS positive means the first arm is higher; DIFFERS negative, lower; NOT DISTINGUISHED, the
interval contains 0.

## 3. Where the novel viable flow lives (descriptive, the Numogram-level insight)

For every run, the runner records, for each event whose output is novel and viable (a novel viable event):

- **Zones.** Share of its steps in each region: Plex {0, 9}, Warp {3, 6}, Time-Circuit {1, 2, 4, 5, 7, 8}
  (`FullNumogram.region_of`).
- **Gates.** Share of its cross-zone steps that traverse a syzygy gate (pairs {0,9}, {1,8}, {2,7}, {3,6}, {4,5}), and
  the share that traverse a non-syzygy gate.
- **Pandemonium.** Share of its steps by demon class (chronodemon, amphidemon, xenodemon), plus dwell and jump.
- **Step kinds.** Share of its steps that are cross, dwell or jump.

The same measures are recorded over all events, so novel viable events can be compared with the run as a whole.
For REWIRE, the runner also records whether the rewired graph has a closed class containing {3, 6}, and the number
of minimal closed sets. These are descriptive. They do not enter a primary.

## 4. Limits

- One substrate, one jump rate, one scope, greedy choice. The results are conditional on these.
- The rewiring is one construction (degree-preserving, double-edge swaps). Other nulls are not tested.
- Viable output is rare. Primary intervals may be wide relative to their means. A near-zero interval is a result.
- Describing where novel viable flow lives is not the same as showing it causes creativity. The primaries test the
  structure; the descriptive measures say where the flow goes.
- The Pandemonium classes are a reading layer. They are reported here, but no class enters the dynamics.

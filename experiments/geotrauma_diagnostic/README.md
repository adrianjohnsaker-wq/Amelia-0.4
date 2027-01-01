# Geotraumatic diagnostic: audit of the protocol

Run `python3 experiments/geotrauma_diagnostic/run.py` (output in `output.txt`).
Demon facts in `matrix.json` were extracted on 2027-01-01 from the CCRU page
<http://ccru.net/digithype/pandemonium.htm>.

**Scope.** "Validated" here means consistent with the arithmetic and with that
source. It says nothing about the protocol diagnosing a body or a building.

## Holds
- 45 demons; 15 Chrono / 24 Amphi / 6 Xeno; mesh = hi(hi-1)/2 + lo.
- Null pitch falls exactly on the five nine-sum syzygies.
- All 280 steps in the CCRU's written rites (Rt-1..3) are a syzygy twin, a
  current or a gate. So those three are the legal moves.

## Fails
- **Gate 5 -> 6 enters the Warp, and the Warp has no exit.** No CCRU move leads
  from 3 or 6 to 7, 8 or 9, so the trace cannot go on to Cthelll.
- **Gt-28 sends zone 7 to zone 1**, not to zone 8.
- **Gates belong to zones, not demons.** The supplied table gives each demon the
  gate of its higher zone. The source does not name Gt-15 for Katak (it names
  Gt-45), and names no gate for Oddubb or Murrumur.
- **Spinal regression is Murrumur's** attribute in the source, not Oddubb's.
  Oddubb is swamp-labyrinths, blind doubles and time loops.
- **"Phase" is the higher digit of the net-span.** The zone pair is the net-span.

## Corrected trace (zone 4: tower grid, lumbar pain)
Mesh-06 Krako (4::0), rite [41890], "Subsidence, heaviness of fatality":

    4 --Gt-10--> 1 --twin--> 8 --Gt-36--> 9 --twin--> 0
    grid         ego         abyss        Cthelll     void

Gates alone never get there: 4 -> 1 -> 1 -> 1. The way out of the loop is the
8::1 syzygy, which is Murrumur.

## What the protocol cannot do
The destination is fixed by the entry zone, and the interpreter picks the entry
zone. Under gates alone the ten zones fall into four basins: {0}, {1,4,7},
{2,3,5,6}, {8,9}. To test whether it discriminates between symptoms, have several
readers assign zones to the same cases without seeing each other's answers, and
compare their agreement with chance.

## In Amelia 0.4
- `FullNumogram.py`: the only closed set is {3,6}, as WARP-T1 already records.
  Its extra base gates (4->7, 7->8, among others) permit 4 -> 7 -> 8 -> 9.
- `numogram_engine_compact_core.py` pairs 1-6, 2-8 and 3-7, which are not the
  nine-sum syzygies. `module_affinity_orchestrator.py` and
  `response_orchestrator.py` import it. Not changed here.

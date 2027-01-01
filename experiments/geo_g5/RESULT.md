# GEO-G5 result: FAIL

Registered at commit 2de84cb, run once. Numbers in `results/summary.json`.

| agent | steps lived of 256 | survived all |
|---|---:|---:|
| canonical | 61 | 0.1% |
| outcome-blind | 86 | 2% |
| blank | 99 | 11% |
| own wound, shuffled | 109 | 12% |
| another lineage's wound | 146 | 25% |
| random-rupture wound | 147 | 25% |
| own wound | 149 | 26% |

- OWN - BLANK = +50 (46 to 54): passes.
- OWN - SHUFFLED = +40 (37 to 44): passes.
- OWN - OTHER = +3.4 (-0.8 to 7.6): **fails**.
- OWN - RANDOM_RUPTURE = +2.5 (-1.0 to 6.1): **fails**.
- OWN - OUTCOME_BLIND = +63 (59 to 68). Blind agents also hold 6.9 passages
  against 1.3 and pay their upkeep, so this mixes the two changes.

## Flaw in the design, found afterwards (not registered)
The niches barely differ. The commonest food zone holds 15% of steps (uniform is
10%), and two niches differ by a total variation of 0.16 in where food is. There
may be too little lineage-specific structure for OWN to beat OTHER, in G4 and in
G5. The registered conclusion, that adaptation does not come through this wiring,
is therefore not established.

## What a next design needs
A positive control showing that the world can separate a well-adapted agent from
one adapted elsewhere, run before any wiring is tested.

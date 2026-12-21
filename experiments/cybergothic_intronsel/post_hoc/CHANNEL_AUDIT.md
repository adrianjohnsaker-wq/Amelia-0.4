# Post-hoc audit: where does the population advantage sit? (exploratory)

Written 21 December 2026, after INTRON-SEL-1 and SEL-2 were sealed and run. Not registered; no sealed file was changed. Scripts `channel_audit.py` and `channel_audit2.py`; outputs `channel_audit_output.txt`, `channel_audit2_output.txt`, summaries `channel_audit_summary.json`, `channel_audit2_summary.json`.

The first 200 seeds of the sealed cohort (203000001 to 203000200) were re-run in the silent and active arms with the sealed harness (imported unchanged); a hook on the log's append reads the live agents at each event. All 400 re-run event-log hashes equal the stored ones. An agent is class **C** if its genome holds a tail-like segment (60, three to six digits, then the arm's stop: 09 silent, 00 active), **I** if it holds some other closed intron but no tail-like segment, **P** (plain) if neither. The loose test is used because a body digit changed by shrapnel leaves a closed intron closed; the exact 7-digit segment is held by 3.2 living agents per population at 240 units in both arms.

## Where the gap is (200 populations, mean living at 240 units)

| | silent | active | difference |
|---|---|---|---|
| all | 91.5 | 65.9 | +25.6 |
| C (tail-like) | 20.8 | 28.1 | −7.3 |
| I (other closed intron) | 30.1 | 12.6 | +17.5 |
| P (plain) | 40.6 | 25.2 | +15.4 |

The silent arm has *fewer* agents that carry the tail and more of everything else: the whole advantage sits in agents that do not hold the founders' tail.

## Death and birth rates per 1,000 own actions

| class | deaths silent | deaths active | births silent | births active |
|---|---|---|---|---|
| C | 9.15 | 13.34 | 15.8 | 14.9 |
| I | 8.24 | 11.01 | 6.6 | 6.0 |
| P | 15.42 | 15.77 | 27.0 | 25.2 |
| all | 11.42 | 14.00 | 17.9 | 18.0 |

* The hazard is lower where an intron is held (C −31%, I −25%) and **unchanged in plain agents (−2%)**. A plain agent is no safer for having silent neighbours: no environmental spillover onto the hazard is visible.
* The per-action birth rate is the same in both arms (17.9 against 18.0). Births per population are higher in the silent arm (+17.8) and deaths lower (−7.7), because the silent arm has more agents acting (+13.6% actions): lower hazard, then more actors, then more births.
* Causes (per 1,000 actions, all classes): failed forecasts 2.39 against 3.41 (−30%), meltdowns 6.56 against 7.64 (−14%), starvation and senescence slightly lower.
* Decomposing the −2.57 gap in deaths per 1,000 actions (silent minus active): class mix −0.30 (12%), density mix −0.42 (16%), within-cell rate −1.86 (72%), and the within-cell part is carried by C and I, not P.

## Candidate channels

| channel | what the audit shows | status |
|---|---|---|
| Environmental spillover (neighbours' silence lowers a plain agent's hazard) | not visible: P hazard 15.4 against 15.8 per 1,000 actions | no traction on hazard |
| Spread of silence (tail-derived or chance introns reaching non-carriers) | I-class agents 30.1 against 12.6; infections from carriers into non-carriers are equally frequent (21,532 against 20,957) so the difference is in what the receiving genome does with them (insertions land silent more often, previous audit) | traction, untested |
| Positive feedback through demography | equal per-action birth rate, lower per-action hazard, more actors and more births; the plain class is 61% larger | traction, follows from the host-level hazard |
| Density | deaths per 1,000 actions fall steeply with zone occupancy in both arms (P: 20.9 to 8.9 silent, 21.4 to 8.4 active across occupancy ≤5 to >20); the silent arm spends 25.1% of its actions in zones above 20 against 19.1%; density mix explains 16% of the death-rate gap | traction: a density-dependent hazard that a larger population then enjoys; direction (cause or survivorship) not settled |
| Heat | heat is per agent: mean heat per action 0.47 (C) and 0.58 (non-C) silent, 0.57 and 0.65 active; a lower mean follows composition and density; no shared heat pool exists | no independent channel |

## Limits

200 populations; no intervals or tests; one engine; classes are assigned by genome at each event; the exposure and density tables use each agent's last observed action and are confounded (an agent alone in a zone has no neighbours at all). The per-action hazards are per action and not per unit time: a crowded zone slows its clock, so a per-time hazard is a different quantity. Nothing here is a causal separation: the density-dependent hazard and the lineage's own protection are both read from the same logs.

# CyberGothic solar-influx pilot (disclosed, unsealed)

**Status: pilot. Nothing here is registered or sealed.** Its seeds are disclosed and will be excluded from any later confirmatory cohort.
Pilot written 16 December 2026.

## Question

Does the paper's digit-string ecology have a sharp critical band in two controlled knobs, solar influx **S** and feedback gain **g**,
and is novelty highest in that band, or does it rise monotonically with influx? The paper's own graphs are the arms: the
canonical Numogram (Warp closed), a degree-matched random graph with the Warp kept closed, and that graph with exactly one Warp exit
(`graph_control.py`, the closed-furnace follow-up's generator, unchanged).

## The engine and the two knobs

The engine is the archived `legacy_engine.py` (canonical topology), unchanged. Its SHA-256 values are

```
2472c39ff63fa3ae6e07d1410642d9493b742ac14e129c986f378eaf45ffb0de  engine/legacy_engine.py
979a844ee79d0a82e02ec1b5acb7c4c358751aeb62584a98fc76480e64cae514  engine/topology.py
```

`solar_world.py` subclasses the archived `World` and changes only the following.

* **S, solar influx.** It multiplies the per-action intake cap (native 0.34) and the per-action renewal cap (native 0.30) of the zone
  pools. S = 1 is the native engine. Below about 0.7 a single action cannot cover the native metabolic cost of 0.24, so S = 1 is already a poor world
  (native seeds often go extinct).
* **g, feedback gain.** It is the heat-to-clock coupling in `rate`, `base * (1 + g * heat) / congestion`. Native g = 0.15. Overclock and
  shrapnel add heat, heat speeds the agent's clock, and a faster clock means more actions, more intake, more fission and more mutation per unit time.
  This is the engine's own positive feedback. The engine has no rule by which surplus energy raises the mutation rate directly. Adding one would be a new rule, not a knob.
* **Regression.** With S = 1 and g = 0.15 the harness reproduces the archived engine (event counts, action count, model time, living agents, genomes,
  energies and opcode matrix) on seeds 1, 2 and 3 (`regress.py`). Event logging is replaced by lean counters, and no emit call draws a random number.
* Runs are time-bounded (`advance`, t = 300) instead of the engine's action-bounded `run`. The population cap is 180 (engine default) or 1,500 where stated.

## What was run (all seeds are pilot seeds, to be excluded later)

| Script | Seeds | Content |
|---|---|---|
| `scan.py` | 1000 to 1007 | coarse scan, canonical graph, 8 S values x 5 g values, cap 180 |
| `pilot2.py` | 5000 to 5011 | three graph arms x 10 S values x 5 g values, 12 seeds, cap 180 (1,800 runs) |
| `pilot3.py` | 7000 to 7007; 8000 to 8011 | cap 1,500: 3 arms x 6 S x 2 g x 8 seeds; twin divergence: 3 arms x 7 S x 12 seeds |

Random graphs use the graph seed equal to the world seed. Results are in `pilot_results/`, and `summarise_pilot.py` regenerates the tables below from them.

## Results

## Table P1. Survival to t=300 by solar influx S (pooled over g in {0,.15,.5,1.5,4}; cap 180; 12 seeds x 5 g = 60 runs per cell)

| S | canonical | closed random | open random (1 Warp exit) |
|---|---|---|---|
| 1.0 | 0.22 | 0.22 | 0.93 |
| 1.1 | 0.38 | 0.30 | 0.98 |
| 1.2 | 0.55 | 0.50 | 1.00 |
| 1.3 | 0.68 | 0.57 | 0.98 |
| 1.4 | 0.90 | 0.58 | 1.00 |
| 1.5 | 0.78 | 0.63 | 1.00 |
| 1.6 | 0.92 | 0.80 | 1.00 |
| 1.8 | 1.00 | 0.83 | 1.00 |
| 2.0 | 0.98 | 0.90 | 1.00 |
| 2.5 | 1.00 | 0.98 | 1.00 |

## Table P2. Population cap 1,500 (8 seeds per cell): mean living agents at t=300, persisting new genomes (first seen at t>=100 and alive at 300), per living agent, and share of deaths that were meltdowns

| arm | S | g | survived | living | persisting | per living | meltdown share |
|---|---|---|---|---|---|---|---|
| canonical | 1.0 | 0.15 | 2/8 | 6 | 6 | 0.60 | 0.15 |
| canonical | 1.0 | 1.5 | 1/8 | 4 | 24 | 0.83 | 0.28 |
| canonical | 1.3 | 0.15 | 8/8 | 105 | 53 | 0.50 | 0.32 |
| canonical | 1.3 | 1.5 | 5/8 | 80 | 60 | 0.36 | 0.42 |
| canonical | 1.6 | 0.15 | 7/8 | 278 | 142 | 0.38 | 0.53 |
| canonical | 1.6 | 1.5 | 7/8 | 339 | 177 | 0.48 | 0.66 |
| canonical | 2.0 | 0.15 | 8/8 | 693 | 292 | 0.41 | 0.37 |
| canonical | 2.0 | 1.5 | 7/8 | 660 | 332 | 0.43 | 0.77 |
| canonical | 3.0 | 0.15 | 8/8 | 1184 | 520 | 0.44 | 0.68 |
| canonical | 3.0 | 1.5 | 8/8 | 1422 | 642 | 0.45 | 0.84 |
| canonical | 5.0 | 0.15 | 8/8 | 1500 | 619 | 0.41 | 0.39 |
| canonical | 5.0 | 1.5 | 8/8 | 1500 | 602 | 0.40 | 0.90 |
| closed | 1.0 | 0.15 | 3/8 | 16 | 17 | 0.35 | 0.06 |
| closed | 1.0 | 1.5 | 2/8 | 1 | 2 | 0.30 | 0.34 |
| closed | 1.3 | 0.15 | 5/8 | 71 | 45 | 0.44 | 0.15 |
| closed | 1.3 | 1.5 | 5/8 | 75 | 65 | 0.51 | 0.41 |
| closed | 1.6 | 0.15 | 7/8 | 311 | 153 | 0.46 | 0.39 |
| closed | 1.6 | 1.5 | 7/8 | 280 | 118 | 0.35 | 0.65 |
| closed | 2.0 | 0.15 | 8/8 | 617 | 272 | 0.45 | 0.50 |
| closed | 2.0 | 1.5 | 8/8 | 770 | 365 | 0.48 | 0.68 |
| closed | 3.0 | 0.15 | 8/8 | 1121 | 509 | 0.46 | 0.63 |
| closed | 3.0 | 1.5 | 8/8 | 1459 | 715 | 0.49 | 0.81 |
| closed | 5.0 | 0.15 | 8/8 | 1500 | 557 | 0.37 | 0.50 |
| closed | 5.0 | 1.5 | 8/8 | 1500 | 631 | 0.42 | 0.81 |
| open | 1.0 | 0.15 | 8/8 | 66 | 22 | 0.30 | 0.12 |
| open | 1.0 | 1.5 | 7/8 | 61 | 25 | 0.43 | 0.09 |
| open | 1.3 | 0.15 | 8/8 | 371 | 142 | 0.39 | 0.23 |
| open | 1.3 | 1.5 | 8/8 | 510 | 182 | 0.36 | 0.37 |
| open | 1.6 | 0.15 | 8/8 | 603 | 214 | 0.36 | 0.19 |
| open | 1.6 | 1.5 | 8/8 | 926 | 405 | 0.43 | 0.42 |
| open | 2.0 | 0.15 | 8/8 | 873 | 342 | 0.39 | 0.27 |
| open | 2.0 | 1.5 | 8/8 | 1243 | 533 | 0.43 | 0.60 |
| open | 3.0 | 0.15 | 8/8 | 1283 | 514 | 0.40 | 0.31 |
| open | 3.0 | 1.5 | 8/8 | 1498 | 602 | 0.40 | 0.56 |
| open | 5.0 | 0.15 | 8/8 | 1500 | 598 | 0.40 | 0.26 |
| open | 5.0 | 1.5 | 8/8 | 1500 | 520 | 0.35 | 0.60 |

## Table P3. Fluctuation near the transition (cap 1,500, g=0.15): coefficient of variation of living agents at t=300 across 8 seeds, and mean largest peak-to-trough fall of the population

| arm | S | CV(living) | mean max fall |
|---|---|---|---|
| canonical | 1.0 | 2.58 | 0.92 |
| canonical | 1.3 | 0.71 | 0.64 |
| canonical | 1.6 | 0.72 | 0.37 |
| canonical | 2.0 | 0.22 | 0.00 |
| canonical | 3.0 | 0.19 | 0.02 |
| closed | 1.0 | 1.66 | 0.85 |
| closed | 1.3 | 1.09 | 0.62 |
| closed | 1.6 | 0.54 | 0.26 |
| closed | 2.0 | 0.23 | 0.10 |
| closed | 3.0 | 0.09 | 0.02 |
| open | 1.0 | 0.56 | 0.39 |
| open | 1.3 | 0.15 | 0.02 |
| open | 1.6 | 0.19 | 0.00 |
| open | 2.0 | 0.14 | 0.00 |
| open | 3.0 | 0.09 | 0.00 |

## Table P4. Twin divergence (one genome digit changed at t=100; g=0.15; 12 seeds): runs whose genome sets differ by Jaccard distance > 0.5 within 60 time units

| arm | S | diverged | median time to > 0.5 |
|---|---|---|---|
| canonical | 1.0 | 7/12 | 15 |
| canonical | 1.2 | 10/10 | 12.5 |
| canonical | 1.4 | 9/12 | 15 |
| canonical | 1.6 | 10/12 | 20.0 |
| canonical | 1.8 | 11/12 | 20 |
| canonical | 2.2 | 9/12 | 20 |
| canonical | 3.0 | 8/12 | 15.0 |
| closed | 1.0 | 7/11 | 10 |
| closed | 1.2 | 10/11 | 10.0 |
| closed | 1.4 | 7/12 | 20 |
| closed | 1.6 | 9/12 | 15 |
| closed | 1.8 | 10/12 | 35.0 |
| closed | 2.2 | 9/12 | 20 |
| closed | 3.0 | 8/12 | 22.5 |
| open | 1.0 | 10/12 | 20.0 |
| open | 1.2 | 9/12 | 10 |
| open | 1.4 | 9/12 | 15 |
| open | 1.6 | 11/12 | 25 |
| open | 1.8 | 10/12 | 10.0 |
| open | 2.2 | 9/12 | 20 |
| open | 3.0 | 8/12 | 25.0 |


## What the pilot shows

1. **A sharp transition in S exists, and the furnace's wiring moves it.** With the cap at 180 and g pooled, survival to t = 300 goes
   from 0.22 at S = 1.0 to about 0.9 near S = 1.6 to 2.0 on the closed graphs (Table P1). With one Warp exit the transition sits below the
   lowest S tried (0.93 survive at S = 1.0). Closing the furnace raises the influx a population needs to persist, in a new observable that the paper did not measure.
   The seed-to-seed spread in living population size is also largest at the low end (CV about 2.6 at S = 1.0 down to 0.2 at S = 2.0, canonical, Table P3).
2. **Boom and collapse appear near the transition and vanish above it.** Peak-to-trough falls of 0.6 to 0.9 near S = 1.0 to 1.3 on the closed graphs
   and 0.10 or less at S >= 2 (0.00 on the open graph), so collapse is a near-threshold phenomenon here (Table P3). Meltdown goes from a minority to most deaths as S and g rise (Table P2): the deaths are heat deaths, not starvation.
3. **g is a weak, non-monotone lever on survival** but it raises heat deaths and the volume of mutation. At S = 1.1 on the closed graph the
   survival at g = 0.5 and 1.5 was 0.08 where g = 0 gave 0.58 (cap 180), so large g can cost survival at some S. Above the transition g mostly increases births and raw novelty counts.
4. **Count-based novelty rises with S and flattens only when the cap binds. Per living agent it is about flat.** Persisting new genomes
   (first seen at t >= 100 and alive at t = 300) rise from 6 to about 600 across S = 1 to 5 on the canonical graph (cap 1,500), while per living agent they stay near 0.4 to 0.5 (Table P2).
   On this evidence novelty tracks population size and mutation volume. It does **not** show a peak in a critical band, and it does not rule one out, because the measure cannot yet separate novelty from sheer numbers.

## What failed or is not usable, and what it implies

* **Lempel-Ziv on the opcode stream is not a usable novelty measure.** It saturates at about 1.0 and mainly reflects which graph the stream came from.
  (It was computed in `pilot2.json` as `lz_windows` and `lz_late`; the open arm sits at about 1.08 at every S.) It will not be a primary outcome.
* **The twin-divergence test saturates.** Changing one genome digit at t = 100 makes the genome sets differ in nearly every run within 10 to 35 time units, at every S (Table P4).
  A Lyapunov-style claim needs a slower, bounded divergence measure on macrostate (for example the distance between zone-by-opcode populations). This pilot gives no evidence for a critical band by that route.
* **The population cap truncates the explosion.** At cap 180 the open graph pins at 180 from S = 1.2, and at cap 1,500 S = 5 pins at 1,500. Any registration must use a cap that does not bind
  in the band under study. Lineage-level novelty is also unavailable: the base engine adds no new lineage after founding (lineage ids are founder ids), so "new persisting lineages" would need genotype tracking over time.
* **Persistence here means "alive at the end".** A stricter rule (present across several samples spanning at least 50 time units) is needed.
* **The pilot is not blind to its own results**: the grids were extended after the coarse scan showed where the transition was.

## Proposed confirmatory design (draft for discussion; not sealed)

* Arms: canonical, random closed and random open, with new seeds disjoint from every seed above and from the paper's (for instance 186000001 and up), with the same graph generator.
* Grid: S from 0.8 to 3.0 (0.1 steps through 1.0 to 2.0), g in {0, 0.15 native, 1.5}, cap 1,500, horizon 300, 48 to 64 seeds per cell.
* Q1 (band): per arm and g, the transition as the S at which survival crosses 0.5 with a seed-cluster bootstrap interval, its width (S from 0.1 to 0.9 survival),
  and whether opening the Warp shifts it. The registered claim is a shift of the crossing, in the direction the pilot shows.
* Q2 (novelty): the primary measure is persisting new genotypes per living agent and per birth, with the stricter persistence rule, computed in three zones of S relative to the arm's own transition
  (below, band, above). "Band-peaked" requires the band value to exceed both neighbours with an interval excluding zero. Anything else is reported as monotone or flat. The count and its size confound are reported alongside.
* Q3 (fluctuation): the seed-to-seed spread in living size and the boom-bust fall as the susceptibility curve, not twin divergence.
* Exploratory only: heat-death share, opcode-matrix drift, a macrostate divergence measure.

## Decisions needed before registration

1. Whether S (the intake and renewal caps) and g (the heat-to-clock coupling) are the right operationalisations of solar influx and feedback gain, or whether the
   registration should add a new rule by which surplus energy raises mutation or opcode rewriting (a model change, with its own regression story).
2. Whether the cap should be 1,500, which costs about three times more compute, or whether the paper's cap of 180 is kept for comparability.
3. Whether the primary novelty measure should be per living agent, per birth or both.

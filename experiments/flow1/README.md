# FLOW-1, stage 0 (5 December 2026): DEVELOPMENT ONLY

Nothing in this folder is registered, sealed or evidence for a claim. No existing file in the repository was changed (git shows only
this new folder), and nothing was committed or pushed. Seeds 700001–700999 are development seeds; a registered run must use others
(`flow1_probe.py` refuses any seed outside that range).

This is stage 0 of the design note "Virulence as released flow: design note for an experimental model" (a Claude Doc): a standalone
model with neutral vocabulary, the gate tests for G0–G4, the measures, and a development probe. The vocabulary is form, release,
flow, loop, link, assemblage, site and heat.

## Run it

```
python3 -m pytest -q -p no:cacheprovider test_flow1.py test_flow1_measures.py      # 82 tests, about 6 s
python3 mutation_check.py                                                          # 25 planted bugs against the suite, about 35 s
python3 flow1_probe.py sweep E --seeds 32 --T 6000 --window 1000 --out dev/confirm_E.json
python3 flow1_probe.py show dev/sweep_A.json                                       # alive counts, loops, uptake per setting and arm
python3 flow1_probe.py report dev/confirm_E.json --cg A                            # class counts under proposed thresholds
python3 flow1_probe.py size dev/confirm_E.json                                     # reachable states against population size
python3 flow1_probe.py contrasts dev/sweep_*.json dev/confirm_E.json              # R-minus-S contrasts, lifetimes
python3 flow1_probe.py survival "E4 n_in=3 amb=24" --seeds 16 --T 24000            # does survival plateau?
python3 flow1_probe.py g5 "E4 n_in=3 amb=24" --seeds 32 --T 6000 --window 1000 --difference     # measure controls
```

Environment of the development runs: Python 3.13.18, numpy 2.5.3. Bit-for-bit repeats are claimed only for a fixed numpy version.
Most figures below are printed by one of the commands above from the files in `dev/` (`show dev/sweep_A.json` for finding 1, and the
stored `dev/survival_E1.json` to `survival_E4.json` for finding 4). The measure controls (finding 6) are recomputed by the `g5`
command, and the synthetic dependence rates come from `test_flow1_measures._flag_counts`.

| File | What it is |
|---|---|
| `flow1_model.py` | The model. Integer energy quanta, so the accounts balance exactly. The tick order is in its docstring. |
| `flow1_measures.py` | Macro-states, reachable states, capture index, classes, new couplings, dependence (lagged information against 20 circular shifts), rank correlation. Proposes thresholds; sets none. |
| `test_flow1.py` | G0–G4 and one hand-checked test per mechanism (71 tests). |
| `test_flow1_measures.py` | The measures on cases with known answers (11 tests). |
| `mutation_check.py` | Plants 25 deliberate bugs one at a time in a scratch copy of the model and runs `test_flow1.py` on each. |
| `flow1_probe.py` | The development probe: sweeps, class report, survival curves, measure controls, and the summaries cited below. |
| `dev/*.json` | The development outputs cited below. |

## The model in brief

A torus of L×L cells. Each cell holds a form level and so a bound energy. A constant influx raises form at random cells; a cell that
is full sends the surplus to heat. Each tick a cell may lose a level, with a probability that rises with its level, and the freed
energy is split: `rel_q` of every `e` quanta go to the flow at a site, the rest to heat. Which site is the arm. R: the cell that
broke down. N: no site (all to heat). S: the site of another breakdown event of the same run (the sites are permuted over the whole
run, so every site gets over the run exactly the energy it gets in R, at the same times, and no event is released at its own site).
Loops sit on cells, capture flow from their cell and its four neighbours, pay upkeep, may link to a neighbour at a cost (linked loops
form an assemblage and share stores), and die when they cannot pay. The substrate (influx, breakdown, ambient flow, start) is generated
once per seed and is read-only to the arms, so every arm loses the same form at the same times by construction.

## Gate status

| Gate | Status |
|---|---|
| G0 bookkeeping | Tested: one update per tick; influx, ambient and release counts match the design every tick. |
| G1 repeat | Tested in process and in fresh processes with different hash seeds; the substrate is read-only to the arms. |
| G2 conservation | Tested exactly (integers, tolerance zero) every tick, for nine parameter variants and all three arms; heat never decreases. |
| G3 mortality | Tested: with capture off every loop dies within a bound, with and without links and births; the dead stay dead; a dead loop's body goes to heat, or to the flow at its cell in the return-circuit variant, and the books balance. |
| G4 equal energy | Tested: R and S release the same series; N releases none; S keeps every site's total and moves every event off its own site; each arm's deposits land on the sites it should. |
| G5 measure controls | Calibrated on model series (finding 6). Values proposed, not set. |
| G6 retention | Not applicable until a run has seeds that can fail; every dev seed completed all three arms. |

Test strength. `mutation_check.py` plants 25 bugs one at a time (unbooked heat of every kind, a release counted twice, the heat arm
releasing, the shuffled arm using the event sites, a wrong receptive field in two ways, a capture rule that ignores the number of
claimants, uptake counted twice, a dropped remainder, loops that never die or die early, unbooked bodies, recycling left on, links
surviving their loops, wrong link rules, births onto occupied cells, an unpaid child body, a ledger that forgets the ambient flow, a
writable substrate, a shuffle that starts from the identity). 24 are caught. The one survivor, the shuffle that starts from the
identity, is an equivalent change for every property the suite states: the repair step then makes n random swaps, which mix nearly
as well as a fresh permutation, and the mixing test cannot tell them apart. The first run of the script found a real gap, no test of capture with several claimants when
κ is below 1; a test was added and that bug is now caught. A hand-made battery run earlier in the day had missed two other bugs (S
using R's sites, an extra diagonal in the receptive field); both are covered here as well.

## Section 7 decisions (taken 5 December on the operator's delegation; each reversible until registration)

| Decision | Taken | Basis |
|---|---|---|
| Substrate | Standalone (this folder). | The engine's return circuits and refilled pools cannot be switched off cleanly. |
| Influx with a ceiling | Accepted, with the ceiling set cell by cell. A baseline flow that every arm receives is added (finding 1). | Without it the heat arm starves by construction. |
| Coarse-graining | Register A (loops alive × largest assemblage × mean store). Report B and C. | A is the only one that sees assemblage structure. All three are built. |
| Return-circuit variant | Secondary variant in stage 1. Built (`body_q`, `recycle`) and passing G3; not yet looked at in the probe. | |
| τ and δ | From the surviving null-arm runs, pooled over seeds, frozen before the run. Only proposals exist so far (τ = 6.47 and δ = 0.57 from the 20 surviving N runs of sweep E). | Needs a null that has survivors at the horizon (finding 4). |
| Pair count and horizon | 32 pairs. Horizon 24,000 ticks, final window 2,000. | Survival at fragile settings is still falling at 6,000 ticks (finding 4). One seed with three arms costs about 13 s at 24,000 ticks, so 32 seeds take about 2 minutes on four cores. |
| Registration route | Unchanged. The repository's sealing procedure, when the operator decides. Not started. | |
| Seeds | Development 700001–700999. A registered run uses other seeds. | |

## Deviations from the note's candidate model

- **Baseline flow (`ambient`).** Quanta placed straight into the flow at random cells, the same in every arm, counted in the constant
  influx. `ambient = 0` is the note's pure model.
- **Births (`birth`, revision R1).** A loop with a large store may place a child on an empty neighbouring cell at a cost. Off is the
  note as written.
- **The note's K** (top form level) is `max_level` here, because the note also uses K for the retention count in G6.
- **Store ceiling and upkeep.** A loop's store above `s_max` is lost to heat. A loop that cannot pay its upkeep in full pays what it has
  and dies. Free flow decays to heat at a fixed rate per quantum.
- **Not built:** the removal test (see finding 8), self-prediction, and an afterglow window for the earlier "haunt" reading.

## Development findings (descriptive; the parameters were chosen by looking at these seeds)

1. **The heat arm starves by construction in the pure model.** In sweep A (no births, 25 settings, 6 seeds each, 3,000 ticks) the heat
   arm N has no survivor at any influx while the baseline flow is 12 or less, and survivors (5 or 6 of 6) only at 16. At baseline 0,
   the note's pure model, R survives in 1 of 6 runs at influx 3 and in all 6 at influx 4 and 6, and in none at 1 or 2. P1 as written
   then asks only whether energy sustains loops.
2. **R and S differ little when breakdown is linear in form level, and can differ in either direction when it is not.** In the idealised
   version (Poisson influx, continuous time, no ceiling) each cell is an infinite-server queue whose departure process is Poisson, so
   moving a release to another site cannot change what the loops see. The model departs from that (ticks, a ceiling, a fixed influx
   per tick, and the rule that S never releases at its own event's site), so equality is approximate, and R and S can differ only
   through clustering that the permutation destroys: events that repeat at one site (a steep law) or spread to neighbours (a cascade).
   S keeps every site's total and every time, so P2 as specified tests the pairing of a release with its breakdown, not the place.
   `contrasts` over the six sweeps: 123 usable R-minus-S contrasts (mean loops and uptake per setting), 13 beyond two standard errors
   where the t distribution gives about 10.8. Mean |z| is close to or below chance in the linear-law sweeps (A 0.86 against 0.95 expected,
   E 0.87 against 0.82, B 0.97 against 0.95, D 0.68 against 0.90) and above it in the two sweeps that vary the law (C 1.19 against
   0.86, F 1.11 against 0.82), which is the direction the argument predicts. The contrasts beyond two have both signs. Sweep F (32
   seeds): steep law, no cascade, R ahead (21 against 15 alive at the end; mean loops +2.5, z +2.2); steep law with cascade, S ahead
   (uptake −10,068, z −2.3). Sweep C: the steepest law with the strongest cascade, S ahead (loops z −2.6, uptake z −2.3). Mean
   lifetime of R lies above that of S in 13 settings and below it in 20 (39 equal; sign test two-sided p about 0.3). The sweeps share seeds
   and the settings were chosen after looking at the earlier sweeps, so these are leads for a fixed-setting test on new seeds.
3. **Without births, viable runs are static.** In sweep A, 260 of 450 runs survive; reachable states (coarse-graining A) has median 1.00
   and maximum 2.79 among them, 143 still hold their full starting population, and none reaches the proposed τ. With births all four
   classes occur (sweep E, A, τ = 6.47, δ = 0.57): at n_in 1, ambient 20, R has 6 positive, 2 capture, 5 marginal and 19 extinct of 32;
   at n_in 3, ambient 24, R has 0, 24, 8 and 0, and N has 1, 10, 8 and 13.
4. **"Viable but fragile" at the settings tried is a slow decline, not a plateau.** Survival curves to 24,000 ticks (16 seeds; alive
   at 1.5k, 3k, 6k, 9k, 12k, 18k, 24k):

   | Setting | R | N | S |
   |---|---|---|---|
   | E1 n_in=1 ambient 20 | 16 12 9 4 1 1 0 | 12 2 1 0 0 0 0 | 15 14 8 1 0 0 0 |
   | E3 n_in=2 ambient 16 | 16 12 11 7 3 2 2 | 1 0 0 0 0 0 0 | 16 13 8 5 3 3 1 |
   | E2 n_in=2 ambient 20 | 16 16 16 15 15 15 15 | 15 9 0 0 0 0 0 | 16 16 13 12 12 11 11 |
   | E4 n_in=3 ambient 24 | 16 16 16 16 16 16 16 | 15 14 11 10 7 2 1 | 16 16 16 16 16 16 16 |

   Alive at the horizon is therefore a function of the horizon at E1 and E3. A persistent regime exists at higher supply (E2, E4), and
   there the release arm persists while the heat arm decays. Over the 72 settings of the six sweeps R's mean lifetime (censored at
   the horizon) is above N's in 67, equal in 5 and below in none.
5. **Reachable states is confounded with population size.** Across the 205 surviving runs of sweep E its rank correlation with the
   mean number of loops is −0.59 (coarse-graining A), −0.42 (B) and −0.52 (C). Within A, runs averaging 3 to 6 loops have 5.2 reachable
   states (29 runs), 6 to 12 have 4.5 (52), 12 to 25 have 3.4 (58) and 25 or more have 2.1 (65). The same sign holds in sweeps B
   (−0.62), D (−0.64) and F (−0.23) and in sweep A without births (−0.64). A "positive" class defined by high reachable states picks
   out small, noisy populations, which is close to the opposite of an enlarged state space. The abundant, persistent runs are classed
   as capture.
6. **Dependence needs first differences.** Measure controls on the population's total-store series (four quantile bins, window
   1,000, lag 3; the noise control is another run's series; only 13 of 32 runs at E1 and 14 of 32 at E3 are usable, because the others
   go extinct inside the window):

   | Setting (usable of 32) | noise, levels | noise, differences | planted 0.2, levels | planted 0.2, differences |
   |---|---|---|---|---|
   | E1 (13) | 1/13 | 2/13 | 1/13 | 13/13 |
   | E2 (32) | 3/32 | 2/32 | 9/32 | 32/32 |
   | E3 (14) | 2/14 | 1/14 | 5/14 | 14/14 |
   | E4 (32) | 7/32 | 3/32 | 17/32 | 32/32 |

   On levels the noise control is flagged in 13 of 91 runs (14%; the null rate is 1 in 21, 4.8%) because common slow trends are not
   matched by circular shifts, and a planted coupling of 0.2 is missed in most runs. On first differences it is flagged in 8 of 91
   (8.8%) and the planted coupling is found in all 91. On synthetic three-state series of length 1,000 the null is flagged in 23 of 600
   (3.8%) and planted couplings of 0.1, 0.2 and 0.4 in 74, 100 and 100 of 100. Proposed for G5: at least 28 of 32 planted series
   (coupling 0.2 at lag 3) flagged, at most 4 of 32 noise series flagged (a correct measure exceeds 4 in 1.7% of valid runs; a limit
   of 3 would be exceeded by a correct measure in 6.4%).
7. **Cost.** About 1.2 core-seconds per arm-run at 6,000 ticks (384 runs in 113 s on four workers); about 13 s for a whole seed (three
   arms, about 37 loops, births) at 24,000.
8. **The removal test is trivially passed by construction here.** Capture is passive, so cutting it must lower persistence and cutting
   an unrelated channel cannot. The test becomes informative only when loops have something to choose, which is the second-loop stage.

## What the operator needs to decide before a registration is drafted

These change the registered primaries or gates, so they are proposals, not decisions taken here.

1. P1 on survival or lifetime (paired survival at the horizon, or restricted mean lifetime), with the class mix among survivors as a
   secondary, because N is extinct or decaying at every setting tried and the positive class tracks population size.
2. P2 two-sided, and a decision on what it is for. As specified (S keeps site totals and times) it tests whether a release has to be
   paired with its own breakdown, which needs clustering in the breakdown process to matter. A test of place would need a substrate
   with spatial structure (for example an uneven influx) and a displacement that ignores site totals.
3. Dependence computed on first differences (finding 6).
4. A size-matched variety measure, or a measure of structure at fixed population size, in place of raw occupancy entropy (finding 5).
5. Whether P2 is run at a breakdown law where R and S can differ (steeper law or cascade) and, if so, which one, chosen on development seeds and then frozen.

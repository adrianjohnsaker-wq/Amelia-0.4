# FLOW-1, stage 0, third version (5 to 7 December 2026): DEVELOPMENT ONLY

Nothing in this folder is registered, sealed or evidence for a claim. The first version (arms R, N and a permutation arm that was then
called S) is committed and pushed as `c3c33f3`, and the second (the operator's five decisions of 5 December: lifetime as the outcome,
a place test, first differences for G5, the viability index, a cascade) as `c55ffa8`. This third version builds the operator's three
further decisions on top of them: **R minus P as a third primary contrast**, with the correction taken over three; **a second setting
for P1**, chosen on the heat arm alone by a rule declared first (SR-2), where τ_v and the class mix are read; and **viability strengths
calibrated to the dose at which half the replicates fail**, by a rule declared first (SR-3). It is tested and probed on development
seeds. The amendments of 7 December 2026 (the operator's: base materialism as entropy, virulence as the transmission of dissolution,
collapse, recurrence; see "The amendments of 7 December 2026" below) add the entropy account, a retest and a probe, and put two
mechanisms to the operator without building them. The third version and the amendments are later commits on the same branch (`git log`).
No existing file outside this folder was changed. Seeds 700001–701999 are development seeds (700001–700999 until the next stage of 7
December 2026, below, which extended the range to 701000–701999 for its own tests); a registered
run must use others (`flow1_probe.py` refuses any seed outside that range). **The line was closed on 8 December 2026:** the operator's
verdicts, a summary of what it found and a prior-art pass are in the last section, "Closure of the line and the prior-art pass".

**Naming.** The first version's third arm, which permutes the run's breakdown sites, is now called **P** and kept as a diagnostic: it
tests whether a release has to be paired with its own breakdown. **S** is now the arm that releases at uniform random sites: it tests
place. Probe files written before the change are relabelled on reading, and findings 1–8 below (first version) say P where they used to
say S.

This is stage 0 of the design note "Virulence as released flow: design note for an experimental model" (a Claude Doc): a standalone
model with neutral vocabulary, the gate tests for G0–G4, the measures, and a development probe. The vocabulary is form, release, flow,
loop, link, assemblage, site and heat.

## Run it

```
python3 -m pytest -q -p no:cacheprovider test_flow1.py test_flow1_measures.py test_flow1_probe.py    # 345 tests, about 75 s
python3 mutation_check.py                                                  # 391 planted bugs against the suite (52 minutes on four cores shared with another run for most of it; 337 took 27 minutes alone; an argument selects a group, for instance "trait: " or "move: ")
# the second version
python3 flow1_probe.py select --out dev/frozen_params.json                 # the pre-declared rule SR-1 on the selection seeds (4 minutes)
python3 flow1_probe.py primary --out dev/primary.json                      # the frozen setting on 200 check seeds, four arms, the fixed battery (about 8 minutes)
python3 flow1_probe.py primary-report dev/primary.json                     # P1, P2, R - P, viability index, class mix, G5 gate
python3 flow1_probe.py g5gate dev/primary.json
# the third version
python3 flow1_probe.py select-p1 --out dev/frozen_p1.json                  # SR-2: the setting for P1, on the heat arm alone (8 minutes)
python3 flow1_probe.py calibrate dev/frozen_params.json --out dev/calibration_p2_setting.json   # SR-3 (amended A1) at the SR-1 setting (24 minutes)
python3 flow1_probe.py calibrate dev/frozen_p1.json --out dev/calibration_p1_setting.json       # SR-3 at the SR-2 setting (17 minutes)
python3 flow1_probe.py calibrate dev/frozen_params.json --out dev/calibration_p2_setting.json --from dev/calibration_p2_setting_stopped.json   # how the file in dev/ was made: the rule applied to the stopped run's evidence (no runs)
python3 flow1_probe.py calibration-report dev/calibration_p2_setting.json  # dose-response curves and the doses chosen (and the same for the other file)
python3 flow1_probe.py primary --frozen dev/frozen_params.json --calibration dev/calibration_p2_setting.json --out dev/primary_p2_setting.json   # 13 minutes
python3 flow1_probe.py primary --frozen dev/frozen_p1.json --calibration dev/calibration_p1_setting.json --out dev/primary_p1_setting.json   # 12 minutes
python3 flow1_probe.py primary-report dev/primary_p2_setting.json          # P2, R - P and the viability profile at the SR-1 setting
python3 flow1_probe.py primary-report dev/primary_p1_setting.json          # P1, tau_v and the class mix at the SR-2 setting
python3 flow1_probe.py family dev/primary_p1_setting.json dev/primary_p2_setting.json    # the three primaries, Holm-adjusted
python3 dev/extras/size_match_vi.py dev/primary_p2_setting.json            # R minus S on the viability index with the size at the fork tick taken into account (extra)
# the amendments of 7 December 2026 (the operator's: base materialism as entropy, virulence as the transmission of dissolution, collapse, recurrence)
python3 dev/extras/entropy_retest.py                                       # the retest: 5 settings x 100 seeds x 3 arms, the entropy account of every run (about 7 minutes)
python3 dev/extras/collapse_opportunities.py                               # probe C1: links and births per loop-tick after a collapse, arms R and S (about 4 minutes)
python3 dev/extras/entropy_retest.py --report-only                         # the same reports from the stored files in dev/ (the other script takes the same flag)
# the approved proposals of 7 December 2026 (loop-mediated dissolution, recurrence with difference, the entropy account in the primary report, the word)
python3 dev/extras/feedback_test.py                                        # test F1: lam in {0, 0.05, 0.10, 0.20}, arms R, S and N, 100 seeds (12 minutes)
python3 flow1_probe.py primary --frozen dev/frozen_params.json --calibration dev/calibration_p2_setting.json --out dev/primary_p2_setting_v4.json   # the primary run again, with the entropy account in each row (format 4; 17 minutes)
python3 flow1_probe.py primary --frozen dev/frozen_p1.json --calibration dev/calibration_p1_setting.json --out dev/primary_p1_setting_v4.json       # the same at the SR-2 setting (31 minutes)
python3 dev/extras/trait_balance.py                                        # exploration of the two traits, part A: 14 configurations x 40 seeds (13 minutes)
python3 dev/extras/trait_difference.py                                     # exploration, part B: the kinds of birth with the difference made large, three starts (12 minutes)
python3 dev/extras/recurrence_test.py                                      # test H1: copy, one parent and several, 200 seeds, three batteries of shocks (65 minutes; --report-only prints the report from dev/recurrence_test.json)
python3 dev/extras/recurrence_posthoc.py                                   # post hoc, after H1 was read: does the index go with the mean traits or the loop count within a kind (seconds)
# the next stage of 7 December 2026 (a trade-off trait, starts from the middle, the line of flight; revision R5 adds mobility)
python3 dev/extras/mobility_trade_off.py                                   # exploration part C: is mobility a trade-off? up to 4 configurations x 80 seeds x 6 starting values, stopping at the first that meets the declared precondition (--report-only prints the rule's verdict from the files in dev/)
python3 dev/extras/recurrence_test.py --variant=h2a                        # test H2a: test H1 from the middle (first loops at 0.5), seeds 701001-701200 (--report-only reads dev/recurrence_test_h2a.json)
python3 dev/extras/recurrence_test.py --variant=h2b                        # test H2b: mobility as a third trait, seeds 701201-701400 (run only if part C meets its precondition; the script refuses to run until the configuration part C froze is written into it)
python3 dev/extras/flight_test.py                                          # test F2, the line of flight: lam in {0, 0.10, 0.20}, loops fixed or free, 100 seeds 701401-701500
# the first version's sweeps (the files in dev/ were written by these; S in them is the permutation arm, shown as P)
python3 flow1_probe.py sweep E --seeds 32 --T 6000 --window 1000 --out dev/confirm_E.json
python3 flow1_probe.py show dev/sweep_A.json                               # alive counts, loops, uptake per setting and arm
python3 flow1_probe.py report dev/confirm_E.json --cg A                    # class counts under proposed thresholds (diagnostic now)
python3 flow1_probe.py size dev/confirm_E.json                             # reachable states against population size
python3 flow1_probe.py contrasts dev/sweep_*.json dev/confirm_E.json       # R-minus-P contrasts, lifetimes
python3 flow1_probe.py survival "E4 n_in=3 amb=24" --seeds 16 --T 24000    # does survival plateau?
python3 flow1_probe.py g5 "E4 n_in=3 amb=24" --seeds 32 --T 6000 --window 1000 --difference     # measure controls (first version)
```

Environment of the development runs: Python 3.13.18, numpy 2.5.3. Bit-for-bit repeats are claimed only for a fixed numpy version.
The figures of the first version below are printed by the sweep commands from the files in `dev/` (`show dev/sweep_A.json` for finding
1, the stored `dev/survival_E1.json` to `survival_E4.json` for finding 4, the `g5` command for finding 6; the synthetic dependence
rates come from `test_flow1_measures._flag_counts`). The figures of the second version come from `dev/frozen_params.json` (selection)
and `dev/primary.json` (primary development run).

| File | What it is |
|---|---|
| `flow1_model.py` | The model. Integer energy quanta, so the accounts balance exactly. The tick order is in its docstring. Geography, cascade, the four arms, and forks (`World.fork`, `run_forks`) for the viability index. From the approved proposals of 7 December: `lam`, a loop raising the breakdown probability of the cell it stands on (a world that recomputes its form levels and breakdowns from the random numbers its substrate stored), and heritable traits (`traits`, `birth_kind`: exact copy, variation from one parent, variation from several). Both are off by default and then the model is the earlier one bit for bit. |
| `flow1_measures.py` | Lifetime, the paired sign-flip test, the viability index and its classes, substrate descriptors for the selection rule, first differences and the G5 gate, dependence (lagged information against 20 circular shifts), and, from the amendments, the entropy account: the circulation of the substrate (`circulation`) and the account of a run (`entropy_account`, `run_account`: dissipation per tick, the stock not yet dissipated, the speed of circulation, the time a quantum stays, the throughput of loops, their share of the dissipation, and the capture of what is supplied), and `loop_dissolution` (breakdown of the cells under loops against the others, for a world whose loops feed back). The first version's macro-states, reachable states, capture index and classes are kept as diagnostics. Proposes thresholds; sets none. |
| `test_flow1.py` | G0–G4, one hand-checked test per mechanism, bit-for-bit reproduction of the first version at `geo = 0`, geography, S at uniform sites, the forks and perturbations, and the doses of the third version; from the approved proposals of 7 December, the recomputing world and the feedback of loops (`lam`: 13 functions, 34 cases) and the heritable traits (25 functions, 48 cases: the neutral start, the three kinds of birth worked by hand, the founders, the trait log, forks, the accounts at every tick, the digest and the refusals) and, from revision R5 (below), mobility (`mobile` and the trait `moving`: 16 functions, 51 cases: a tick worked by hand, who may move and the edges of the rule, the chance of a move, the four directions equally often, one hole shared by four loops, stores and traits kept and no two loops on a cell, the links left behind and the move before the links, the digest, a mobile world whose loops all have `moving` 0 equal to the immobile one series for series, the accounts at every tick in worlds and forks, the move stream and the stream of a fork or a replicate, handing the trait on, and the refusals) (270 tests). |
| `test_flow1_measures.py` | The measures on cases with known answers, including viability controls, the G5 gate, Holm's correction and the entropy account of the amendments (circulation of the substrate; the account of a run) and the breakdown under loops (37 tests). |
| `test_flow1_probe.py` | The probe's decisions: the three SR-1 steps including the tie-break, the frozen-setting and seed refusals, relabelling of old files, the G5 series rule, and the primary run end to end on a tiny case; the third version's SR-2 and SR-3 (the nearest dose, its flag and the stop, `calibrate --from`), the family report, the refusals to overwrite evidence, and the report's note on loop counts; from the approved proposals of 7 December, the entropy account in each row of a format-4 primary file, in the report and in the file that has none (38 tests). |
| `mutation_check.py` | Plants 391 deliberate bugs one at a time in a scratch copy of the model, the measures or the probe, and runs the tests on each. |
| `flow1_probe.py` | The development probe: the first version's sweeps and summaries, the second version's `select`, `primary`, `primary-report` and `g5gate`, and the third version's `select-p1`, `calibrate`, `calibration-report`, `family` and `primary --calibration`. |
| `dev/*.json` | The development outputs cited below. `frozen_params.json` is the frozen setting with its evidence; `primary.json` is the primary development run; `geo_control.json`, `cascade_control.json` and `n_supply.json` are the data of the controls below. The third version adds `frozen_p1.json` (SR-2 and its evidence), `calibration_p2_setting_stopped.json` (the run that stopped under SR-3 as first declared, kept as evidence), `calibration_p2_setting.json` and `calibration_p1_setting.json` (the doses, with the runs they rest on), and `primary_p2_setting.json` and `primary_p1_setting.json` (the primary runs at the two settings). `primary.json` is unchanged. The amendments of 7 December add `entropy_retest.json` and `collapse_opportunities.json`, and the approved proposals add `primary_p2_setting_v4.json` and `primary_p1_setting_v4.json` (the same two primary runs, on their own seeds, with the entropy account in each row: every field of the earlier files is identical), `feedback_test.json` (test F1), `trait_balance.json` (the exploration of the traits) and `recurrence_test.json` (test H1). The next stage of 7 December adds `mobility_trade_off_c0.json` to `mobility_trade_off_c3.json` (exploration part C: one file for each configuration it tried, in the order of its rule), `flight_test.json` (test F2) and `recurrence_test_h2a.json` (test H2a). |
| `dev/extras/` | Small scripts run after the primary runs, each with its printed output beside it (`*_output.txt`): `geo_control.py`, `cascade_control.py` and `n_supply.py` state their question and, where there is one, their prediction in the docstring before they were run; `where_loops_sit.py` is a plain description; `verify_against_second_version.py` is a check (the third version's run at the SR-1 setting against `dev/primary.json`); `size_match_vi.py` (third version) asks whether R's higher viability index than S's is a matter of the number of loops at the fork tick, and says in its docstring that no prediction preceded it. The first six are outside the pre-declared analysis and are not covered by the tests. The amendments of 7 December add `entropy_retest.py` and `collapse_opportunities.py` (the retest and probe C1, below) and, from the approved proposals, `feedback_test.py` (test F1), `trait_balance.py` and `trait_difference.py` (the exploration of the two traits, parts A and B), `recurrence_test.py` (test H1; its variants h2a and h2b are the next stage's tests from the middle and with mobility as a third trait, and H1's output is byte for byte what it was) and `recurrence_posthoc.py` (a regression run after the result of H1 was read, which says so in its docstring). The next stage of 7 December adds `mobility_trade_off.py` (exploration part C, with its rule) and `flight_test.py` (test F2). Each of these states its question in its docstring, and the predictions were written into the design note before the run they govern, except in `recurrence_posthoc.py`, which had none. The reports of the two format-4 re-runs sit here too (`primary_p2_setting_v4_report.txt`, `primary_p1_setting_v4_report.txt`). The models and measures these scripts use are covered by the tests; the scripts are not. |

## The model in brief

A torus of L×L cells (8×8). Each cell holds a form level and so a bound energy. A constant influx raises form at random cells, with a
weight 1 + `geo`·cos(2π·row/L): the rows near row 0 receive more and the rows near row L/2 less (the geography; `geo = 0` is the first
version, bit for bit). A cell that is full sends the surplus to heat. Each tick a cell may lose a level, with probability
`b`·(k/K)^`gamma` plus `cascade` for each neighbouring cell that lost a level on the previous tick (the cascade), and the freed energy
is split: `rel_q` of every `e` quanta go to the flow at a site, the rest to heat. Which site is the arm.

| Arm | Where the released energy goes | What it tests |
|---|---|---|
| R | The cell that broke down. | The full theory. |
| N | Nowhere: all to heat. | Loss of form without virulence. |
| S | A cell drawn uniformly over the lattice, independently for each event. Same energy at the same times as R; the per-site totals are not kept. | Place. |
| P (diagnostic) | The site of another event of the same run (permuted over the whole run): every site gets over the run what it gets in R, at the same times, and no event is released at its own site. | Pairing of a release with its own breakdown. |

Loops sit on cells, capture flow from their cell and its four neighbours, pay upkeep, may link to a neighbour at a cost (linked loops
form an assemblage and share stores), place a child on an empty neighbouring cell when rich (births), and die when they cannot pay.
The substrate (influx, breakdown, ambient flow, start) is generated once per seed and is read-only to the arms, so every arm loses the
same form at the same times by construction.

**Forks.** `World.fork(kind, replicate, dose)` copies the whole state at the current tick, gives the copy its own random stream, and
perturbs it at a strength `dose` in (0, 1]. `cull`: every loop is lost with probability `dose`. `starve`: every store is cut by
`dose`, in whole percents and in integers, rounding the kept stores down (a dose of ½ halves them, rounded down). `thin`: from then on
each quantum of release and of ambient flow is kept with probability 1 − `dose`. `shift`: from then on every release site moves
round(`dose` · L/2) rows along the lattice (a dose of 1 is half the lattice, the largest displacement there is). Without a dose the
strengths are those of the second version (½, ½, ½ and 1). `none` is an exact continuation (the same stream), so a fork without a
replicate number reproduces the run it was taken from. A fork's stream does not depend on its dose, so the replicates share their random
numbers across doses and a larger cull contains a smaller one. Every perturbation books what it removes to heat, so the accounts stay
exact.

## Outcome and measures of the second version

**Lifetime (P1, P2).** The first tick with no loop alive, or the horizon T if one is alive at the end. It is censored at T, so its mean
over seeds is the restricted mean lifetime and depends on T. Nothing is born from an empty lattice, so the first empty tick is the last.
All three primaries are paired by seed and tested by a sign-flip randomisation test on the per-seed difference: exact when at most 16
differences are non-zero, otherwise 200,000 random sign patterns with the +1 correction; zero differences carry no sign and are left
out of the flipping. P1 is R against N, one-sided (R longer). P2 is R against S, two-sided. **P3 is R against P, two-sided** (the third
version: it was a diagnostic), because R − S mixes the flow's origin with where it arrives and R − P holds the place and drops the
pairing. The three are one family, corrected by **Holm's step-down at α = 0.05**, which is the note's own correction (Holm across the two
primaries, as in step B) taken over three instead (`holm_adjust`: the i-th smallest p is multiplied by 3 − i + 1, capped at 1 and made
non-decreasing; it holds the family-wise error rate whatever the dependence between the tests). P1 is read at the SR-2 setting and P2
and P3 at the SR-1 setting, so the family spans two settings and `family` reads two files.

**Viability index (the capture-versus-creative claim).** At a fork tick t0 = T − h (h = 1,000) each run is copied under each of the
four perturbations, four replicates each, and under `none`, at the strengths of the setting (the second version's fixed battery, or the
third version's calibrated doses: SR-3 below). Persistence is a loop alive at T. The index (VI) is the mean over the four
perturbations of the share of replicates that persist; `base` is the share under `none`; `breadth` is the number of perturbations
survived in at least half the replicates; the profile is the share per perturbation. Among runs with a loop alive at T a run is
*creative* when VI is at or above τ_v and *captured* when it is below it, and *extinct* when no loop is alive. τ_v is proposed (not set)
at the 90th percentile of the VI of the surviving N runs, and only when at least 20 such runs exist. This is a viability margin in the
sense of Aubin's viability theory, read in four fixed directions at one fixed distance each; "capture basin" in that literature is not
Deleuze and Guattari's capture.

Known-answer controls (`test_viability_controls_with_a_known_answer`): a population that cannot capture anything has VI 0 and breadth 0;
one on a flow far above its need has VI 1 and breadth 4; a population living on a flow at one place has `shift` 0 and `thin` 1 in R and
`shift` 1 and `thin` 0 in S, with the same VI of 0.725, so the profile and not the scalar shows which disturbance is fatal.

Limits that the operator should know.
1. **VI conflates robustness with abundance.** More loops make a cull survivable. The size check printed by `primary-report` (rank
   correlation of VI with the number of loops at the fork tick) is the evidence for how much this matters at the chosen setting, and
   `dev/extras/size_match_vi.py` repeats the R-minus-S contrasts at matched size (third version, below).
2. **The scalar hides which disturbance is fatal.** The profile is the substantive object; VI is its mean.
3. **R against N on VI is confounded with supply**: R has more flow than N by construction. R against S has equal supply, but not an
   equal population: R has more loops at the fork tick (a median of 18 against 12 at the SR-1 setting), and at the third version's
   calibrated strengths the R-minus-S contrasts on VI, cull, starve and the undisturbed future are carried by that count (see the primary
   run at the SR-1 setting, below). The second version's reading of this limit, that equal energy made the contrast free of abundance,
   was wrong. `shift` is a no-op in expectation for N (nothing to move) and for S (uniform sites), so a lower `shift` entry in R than in
   S means R's population became dependent on the place of its release, which is capture by place, not general fragility; and it is the
   component that does not go with the count.
4. **Conditioning on a loop alive at t0 is a selection effect**, and it is applied separately in each arm.
5. The disturbances, h and the number of replicates are researcher choices. They are mine, made to satisfy "viability based", and
   need the operator's confirmation before a registration is drafted. The strengths were my choice in the second version (one half
   each, and half the lattice for `shift`) and were not calibrated; in the third they are the doses at which half the replicates fail,
   by SR-3, whose grid, target, range and reference arms are mine in turn. `shift` is not calibrated: it stays at the largest
   displacement, which the heat arm cannot feel at all.

**Dependence and G5.** Dependence is computed on first differences of the population's total store over the last 1,000 ticks, in four
quantile bins, flagged when the lagged information (lags 1–8) exceeds that of all 20 circular shifts. G5 plants a coupling of strength
0.2 at lag 3 in 32 usable R series, using another run's series as the unrelated filler and as the noise control, and passes when at
least 28 of 32 planted and at most 4 of 32 noise series are flagged. A usable series is one with a loop alive throughout the window and
differences that vary. With fewer than 32 usable series the gate is not evaluated (`passed` is `None`), which is a finding about the
design and not a pass.

## Gate status

| Gate | Status |
|---|---|
| G0 bookkeeping | Tested: one update per tick; influx, ambient and release counts match the design every tick. |
| G1 repeat | Tested in process and in fresh processes with different hash seeds; the substrate is read-only to the arms; a fork never touches the world it was copied from, and an exact continuation reproduces it. |
| G2 conservation | Tested exactly (integers, tolerance zero) every tick, for the parameter variants and all arms, and after every perturbation; heat never decreases. |
| G3 mortality | Tested: with capture off every loop dies within a bound, with and without links and births; the dead stay dead; a dead loop's body goes to heat, or to the flow at its cell in the return-circuit variant, and the books balance. |
| G4 equal energy | Tested: R, S and P release the same total at the same times; N releases none; S ignores the site totals and R, P and S deposit at the sites they should. |
| G5 measure controls | A function (`g5_gate`) with the operator's numbers (28 of 32 planted, at most 4 of 32 noise). Result on the primary development run: 32 of 32 planted and 2 of 32 noise series flagged, pass (the same at the third version's run at the SR-1 setting, which has the same series; 32 of 32 and 0 of 32 at the SR-2 setting). |
| G6 retention | Not applicable until a run has seeds that can fail; every development seed completed all arms. |

Test strength. `mutation_check.py` plants 391 bugs one at a time: 222 in the model, 62 in the measures and 107 in the probe. The first 211
(72, 52 and 87) were there before the approved proposals of 7 December, and the 93 of the
second version are all still there (one of them, "starve rounds up", restated as "starve rounds the kept stores up" now that starve takes a dose): 57 in the model (unbooked heat of every kind, a release counted twice, the heat arm releasing, S
or P releasing at the wrong sites, geography ignored or rotated, uniform sites drawn over too few cells, the five perturbations each
done wrongly, forks that share state with the world they came from, or that share a stream, or that are made a tick late, a wrong
receptive field in two ways, a capture rule that ignores the number of claimants, loops that never die or die early, links surviving
their loops, births onto occupied cells, an unpaid child body, a ledger that forgets the ambient flow, a writable substrate and
others), 18 in the measures (lifetime off by one or not censored, sign-flip tails, flipped zeros, a Monte Carlo p-value without the
+1, the viability index including its baseline, the class threshold, the follow statistic, hot and cold rows swapped, the G5 gate
passing on either condition, evaluated on too few series or planting nothing, differences taken on levels) and 18 in the probe (the
three selection steps including both tie-breaks and the rounding of distances, the refusal of a frozen setting that disagrees with
its evidence, of overlapping or out-of-range seeds, relabelling of old files, forking the diagnostic arm, and the G5 series rule). The
third version added 91. In the model: the dose of each perturbation (cull sparing everyone or ignoring its dose, a dose above one or
of zero accepted, starve's percentage truncated or rounded up, thin keeping the dose instead of its complement, shift moving one row,
rounding down or running along the columns) and the route of the doses through `run_forks`, `run_arm` and the dose-response runs. In
the measures: Holm's step-down (no running maximum, no cap at one, Bonferroni, multiplying by the rank, stepping from the largest p,
accepting a p above one). In the probe: SR-2 (the tie-break, the rounding of distances, the range and its ends, a value from outside
the grid, reading arm R, the check of a second setting against its evidence), SR-3 (the pooling, the dose and the nearest dose with
their ties, rounding, range, ends and off-target flag, the stop when nothing was pooled, the check of a calibration against its own
evidence), `calibrate --from` and its refusals, the primary run's use of a calibration, the family report's arms, tests and
settings, the refusal to overwrite evidence, and the report's note on loop counts. The amendments of 7 December added 27, all in the
measures: for the circulation of the substrate, the stock read from the first tick, the burn-in counted as freed energy, a forgotten
e, the speed taken as the time a quantum stays, that time for a substrate where nothing breaks down, the speed of an empty stock, the
overflow share over one tick of influx and a burn-in at the horizon; for the account of a run, the same burn-in at the horizon, the
stock read at the end of a tick or without the ambient flow, the heat itself taken for the production, the first tick dropped, the
uptake or the change of holdings left out of `through`, holdings that start at zero, a window that starts a tick late, a supply
without the ambient flow or with the burn-in's, the stock and the loop share averaged over every tick, the speed and the time
swapped, the speed of an empty stock, the loop share of nothing and the capture of no supply taken as zero, a run with recycling
accepted, and a run's account that forgets the bodies in the starting holdings. The approved proposals of 7 December added 126. The
coupling of loops to dissolution has 39: 29 in the model (`lam` ignored, added to every cell or to the neighbouring cells, scaled by the
form level or doubled, above one accepted; a recomputed cell without form breaking down; the ceiling loss, the cascade, the bound
energy, the mean level and the event pointer of a recomputing world; the ledger reading the shared substrate's bound energy; arm S not
advancing through its pool or starting it again every tick; arm R releasing at the pool's cells; arm P accepted by a recomputing
world; draws not needed, kept only when asked for, or not the ones used; every world recomputing, or one with `lam` above zero reading
the shared substrate; a run that reports the shared substrate; forks that share the form levels, the event list or the substrate
record; a breakdown probability not capped at one) and 10 in the measures (the dissolution under loops: the rate taken per cell of the
lattice, events elsewhere counting those under loops, cells elsewhere forgetting those that have loops, the ratio inverted or given when
nothing breaks elsewhere, the share taken of the loops, the burn-in counted, the occupied share over every tick, a burn-in at the
horizon, and no record of the loops needed). The traits have 67, all in the model: the effect of `early` and of `linking` (ignored,
reading the other trait, rounding, a switch, one end of the pair counted twice, the ends added or multiplied, the other axis,
`link_span` ignored), the three kinds of birth (every trait from one parent or from the first loop around, the parents of the parent,
a child of this tick as a parent, the parent left out, the count of possible parents one out or not kept, a child's traits not set or
put on the parent's cell, a mutation that always goes up or has a fixed size, a trait passing one or falling below zero, kind copy
varying, no kind varying, a chance of change the wrong way round, every trait changing whatever `mu` says), the inheritance stream
(depending on the kind, shared with the loops' stream, ignoring the seed, and in a fork ignoring the replicate, the kind or the tick),
the founders (neutral ones not zero, random ones all neutral, on the wrong cells, given ones unchecked for shape or range,
`reset_loops` keeping the old traits or swapping the two), the trait log (the standard deviation or the sample variance, every cell
instead of the loops alive, an empty world), forks that share the trait arrays, a digest that leaves out the log or the counts of
possible parents, a run that reports the traits of every cell, and the refusals (a kind of birth or founders outside those allowed,
`mu` outside [0, 1], a step of zero, a negative span, a span of zero refused, a span that leaves a division unable to pay, a link
probability of one refused or above one accepted, `link_span` unchecked without traits). The entropy account in the primary report has
20, all in the probe: the account read from the first tick, a burn-in not shortened for a short run or a third or half of the usual
one, the circulation read from the first tick or made without loops, an account asked of a run with recycling, the block contrasting
every seed, reversed, one-sided, against N too, or leaving out arm P or the capture, a single seed tested, the means over the runs
with a loop alive at T only, an arm listed with part of its account, a file without an account returning a table, the ceiling loss
not in per cent, a window one tick long, and the primary file format not raised. Revision R5's mobility has 54, all in the model: who is
hungry and who can pay (the threshold one short or one over, a loop that cannot pay still moving, one that needs more than the cost), the
chance of a move (the trait or `move_p` ignored, the wrong trait read, the wrong way round), the cost (free, taken but not booked, neither,
twice), what a mover takes with it (the store left behind, the traits left behind, only the first trait), the cells (the cell left not
emptied, the cell reached not taken, a landing on a taken cell, a loop with no empty neighbour moved onto itself), the links (not
dissolved, or dissolved after the last move), the order and the draws (the order of the cells, the first empty neighbour, any draw from
the loops' stream, numbers drawn only when a loop is alive, a loop that is not alive moving), the count (twice, not recorded), the place
of the step in the tick (before the upkeep, after the links), the move stream and its forks (shared with the loops' stream, with a fork's
world or with the inheritance stream, ignoring the replicate, the kind or the tick), the digest and the report, and the refusals and
founders (a mobile world without traits, `move_p` outside [0, 1], a negative cost or threshold, a cost of zero refused, middle founders
that are not the middle or are neutral, the third trait missing from the list of traits). Fifty-two of the 54 were caught at once; the
two that survived (the order of several movers drawn from the loops' stream, which a test with one mover cannot see; a fork's move
stream that ignores the tick it was made at) are caught since two tests were strengthened.

The last full run, on the suite as it stands (345 tests), on 7 December 2026: 389 caught, 2 survived, 0 crashed, in 52 minutes on four
cores shared with another run for most of it (the run of the suite before the mobility, 294 tests: 335 caught, 2 survived, in 27 minutes
alone). Both survivors are marked equivalent, the same two as then. One is the selection seeds of SR-2 and SR-3 left out of the check
that check seeds do not overlap them, which changes nothing today because every one of them lies inside SR-1's substrate seeds (700001 to 700100); the union is
there for a rule that uses others. The other is a breakdown probability that is not capped at one, which gives the same events because
a uniform draw is below one. A third marked equivalent, the shuffle that starts from the identity, is caught, but only by the
bit-for-bit regression against the first version. A much earlier run (203 tests; 209 caught, 2 survived, in about 14 minutes) had
left a real gap, "account speed of an empty stock is zero": no test gave the account an empty world, where the speed is undefined and
not 0. A test was added (the 204th) and the runs since catch that mutant.

Two things the checks found along the way. In the first version the first run of the script found a real gap, no test of capture with
several claimants when κ is below 1. In this version the first full run of the new checks left 5 survivors: kinds of fork sharing a
stream, forks made a tick late, a sign-flip that flips zeros, a Monte Carlo p-value without the +1, and a follow statistic that counts
the cell itself. A test was added for each and each is caught. One planted bug is marked equivalent in law, a shuffle that starts from
the identity (the repair step then makes n random swaps, which mix nearly as well as a fresh permutation); it is caught, but only by
the bit-for-bit regression against the first version, so it says nothing about the tests of the new decisions. In the third version
the script itself needed repair: four mutants whose target text had come to occur more than once, or no longer occurred, after the
SR-2 and SR-3 code was added would have stopped the run, and each now names a text that occurs exactly once (the script refuses to
run a mutant whose text does not). A fault of a different kind was found by reading the numbers, not by a check: the second version's
report said that equal supply made the R-minus-S viability contrast free of abundance (see the primary run at the SR-1 setting), and
no test would have caught a claim that was only printed; the report now prints the loop counts and a test pins that.

## The operator's decisions of 5 December, and what was built

| # | Decision (the operator's words, shortened) | Built | Open, for the operator |
|---|---|---|---|
| 1 | P1 on lifetime; the class mix among survivors a secondary. | `lifetime`; sign-flip test, one-sided for P1; class mix by the viability index as a secondary. | The horizon (T = 6,000 in development): the restricted mean lifetime depends on it. |
| 2 | P2 two-sided and a test of **place**: the substrate needs spatial structure and S must ignore site totals. | `geo` (influx weight along the rows); S at uniform sites, per-site totals not kept; P kept as a diagnostic of pairing; sign-flip test, two-sided. | The form of the geography (one cosine along the rows) and its strength are mine. |
| 3 | Dependence on first differences, G5 at 28 of 32 planted and at most 4 of 32 noise. | `first_difference_series`, `g5_gate`; the gate is computed on the R series of the primary run. | None; the gate is not evaluated if there are fewer than 32 usable series. |
| 4 | A viability-based variety measure in place of raw occupancy entropy. "The capture-versus-creative claim rests on this." | Forks, `viability_index`, `classify_v`, `suggest_tau_v`. | **The operationalisation is mine** (the four perturbations, h, the replicates, persistence at T, τ_v at the 90th percentile of the surviving N runs). Its limits are above. |
| 5 | A cascading breakdown law for P2, chosen on development seeds and then frozen. | `cascade` (added probability per neighbour that lost a level on the previous tick); chosen with geography and supply by the rule SR-1, declared before any arm ran on a substrate with geography or cascade, then frozen in `dev/frozen_params.json`. | The form of the cascade and SR-1's grids and thresholds are mine. |
| – | Not built: the afterglow window (N starves by construction, so a contrast against the heat arm cannot be read until the outcome measure is settled); the removal test (passed by construction while capture is passive); self-prediction. | – | Self-prediction comes at the second-loop stage and will predict survival, starvation or mutation. This model has no heritable variation (every loop has the same parameters and a child starts with a fixed store), so predicting mutation needs a mechanism that does not exist yet: a per-loop trait copied with change at birth. |

## The selection rule SR-1 and what it chose

The rule was written into `flow1_probe.py` before any arm was run on a substrate with geography or a cascade, so that the setting
cannot be tuned to the contrasts. Fixed: L = 8, e = 10, K = 5, b = 0.25, γ = 1, rel_q = 6, flow decay 0.2, 8 loops of store 20, store
ceiling 40, κ = 0.5, upkeep 1, links on, births on (q_birth 0.02), T = 6,000. Steps 1 and 2 read the substrate alone (no loop, no arm), at
the reference supply n_in = 3, ambient = 8. Step 3 runs arm R alone, so no R–S or R–N contrast enters the choice: neither N nor S is
run in the selection.

1. **geo**: the smallest of (0.4, 0.6, 0.8) at which the median, over 100 substrate seeds (700001–700100), of the event density in the
   hot rows over that in the cold rows is at least 2.5.
2. **cascade**: at that geo, the smallest of (0.05, 0.10, 0.15, 0.20, 0.25) at which the median share of events following a breakdown
   at a neighbouring cell on the previous tick exceeds the time-shuffled share by at least 0.15, with 4·cascade at most 0.8 (so 0.25
   is never eligible). The statistic is the follow excess because the Fano factor of events per tick hardly moves with the cascade (the
   number of events is fixed by the influx, so the cascade changes where and when they fall, not how many).
3. **supply**: among n_in ∈ {2, 3, 4} × ambient ∈ {4, 8, 12, 16}, with R alone run for 6,000 ticks on 60 selection seeds
   (700001–700060), the setting whose share of runs with a loop alive at T is closest to 0.65 within [0.50, 0.85]; ties go to the
   lower ambient, then the lower n_in.

Check seeds are 700501–700700, disjoint from the selection seeds (`primary` refuses an overlap). If a step finds no setting the
selection stops and says so; the grid is not widened by the script.

| Step | Evidence | Result |
|---|---|---|
| 1 geo, median hot:cold | 0.4: 1.93; 0.6: 2.82; 0.8: 4.50 | geo = 0.6 |
| 2 cascade, median follow excess | 0.05: 0.093; 0.10: 0.171; 0.15: 0.237; 0.20: 0.292 | cascade = 0.10 |
| 3 supply, share of R runs alive at T | see below | n_in = 3, ambient = 12 |

Share of R runs with a loop alive at T (60 selection seeds, geo 0.6, cascade 0.10):

| n_in \ ambient | 4 | 8 | 12 | 16 |
|---|---|---|---|---|
| 2 | 0.00 | 0.00 | 0.02 | 0.70 |
| 3 | 0.00 | 0.17 | 0.60 | 0.97 |
| 4 | 0.42 | 0.82 | 0.95 | 0.98 |

**A correction, made before any check seed was run at the frozen setting.** The first run of the selection chose n_in = 2, ambient = 16.
Two settings (2, 16 at 0.70 and 3, 12 at 0.60) are both exactly 0.05 from the target 0.65, and rounding error in the subtraction (0.7 −
0.65 is a hair smaller than 0.65 − 0.6), not the rule, decided between them. The rule's own tie-break gives n_in = 3, ambient = 12. The
comparison was corrected (distances rounded to 9 places), `test_flow1_probe.py` pins the case with the stored shares, and the choice
was recomputed from the evidence stored in `dev/frozen_params.json`, which records the correction. `primary` now also refuses a frozen
file whose choice disagrees with the rule applied to its own stored evidence. Nothing about the check seeds entered the correction. An
earlier smoke test of the pipeline had run 8 of the check seeds (700501–700508) at a different setting and a shorter horizon; it was a
test of the plumbing, nothing was chosen from it, and it is not part of `dev/primary.json`.

## The primary development run

200 check seeds (700501–700700, disjoint from the selection seeds), the frozen setting (geo 0.6, cascade 0.10, n_in 3, ambient 12,
T = 6,000), four arms, forks at tick 5,000 (h = 1,000, four replicates of each of five kinds). 491 s on four workers. The figures are
from `python3 flow1_probe.py primary-report dev/primary.json` unless marked as extra. Everything here is descriptive: these are
development seeds, the sign-flip p-values are not registered tests, and the supply was chosen to make R fragile, so the arms are
compared where R is near its limit.

**Lifetime and survival.**

| Arm | Mean lifetime (ticks, censored at 6,000) | Loop alive at T | Extinct before T |
|---|---|---|---|
| R | 5,283.7 | 144 of 200 | 56 |
| N | 114.6 | 0 of 200 | 200 (median 109 ticks, longest 291) |
| S | 4,894.5 | 111 of 200 | 89 |
| P | 5,281.3 | 147 of 200 | 53 |

| Contrast | Mean difference (SE), ticks | Longer / shorter / tied | Sign-flip p |
|---|---|---|---|
| P1: R − N, one-sided | +5,169.0 (98.0) | 200 / 0 / 0 | 5×10⁻⁶, the floor of 200,000 random patterns |
| P2: R − S, two-sided | +389.2 (144.6) | 74 / 45 / 81 | 0.0075 |
| R − P (diagnostic) | +2.4 (143.7) | 45 / 50 / 105 | 0.99 |

The 81 ties in R − S are the seeds in which both arms are alive at T; in the 119 seeds where either arm went extinct the mean difference
is +654 ticks.

1. **P1 is passed by construction.** N is extinct in every run (the longest lasts 291 ticks), so the heat arm has no population to
   compare with. This is finding 1 of the first version again, at the setting SR-1 chose: the supply at which R is viable but fragile lies
   below the supply at which N can live, so R − N asks only whether energy sustains loops. SR-1's supply step looked at R alone, and the
   price is a dead heat arm. N is extinct at every supply of the grid, not only at the one chosen (see the heat arm across the grid,
   below).
2. **P2 is passed with R longer than S.** Where the energy is released matters, in R's favour: 144 against 111 runs alive at T.
3. **The diagnostic R − P is null** (+2.4 ticks, p = 0.99). P has the same spatial profile of release as R over the run, but each release
   is at another breakdown's site. What helps R against S is therefore the spatial profile of the flow (where in the lattice it arrives),
   not the pairing of each release with its own breakdown. R − P is the contrast that bears on the note's claim that the flow's
   origin in the breakdown matters, and at this setting it does not support the claim.

**Where the loops sit** (extra, outside the pre-declared analysis; 40 check seeds, the loops alive at T, a final snapshot;
`dev/extras/where_loops_sit.py`, output beside it). The share of loops in the three hot rows is 0.585 in R (median 0.67; 25 runs alive), 0.636 in P (31 runs) and 0.49 in S
(19 runs), against 0.375 if loops were spread evenly; mean loops among survivors are 15.8, 16.8 and 9.6. Loops live where the flow
arrives. A reading consistent with this, not tested here: flow that arrives near loops is captured before it decays, and flow spread
over the lattice mostly falls where no loop reaches.

**Controls on geography and cascade** (extras, outside the pre-declared analysis; 100 fresh development seeds, 700701–700800; no
forks; `dev/extras/geo_control.py` and `cascade_control.py`, with their printed output beside them). The prediction, written before the
first of them was run: R − S is near zero at geo = 0 and positive and growing with geo.

| geo | cascade | R alive at T | S alive | P alive | R − S, ticks (SE) | p | R − P, ticks (SE) | p |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.10 | 52 | 61 | 65 | −393 (229) | 0.090 | −486 (221) | 0.030 |
| 0.3 | 0.10 | 57 | 58 | 54 | −106 (224) | 0.64 | +54 (219) | 0.81 |
| 0.6 | 0.10 | 75 | 57 | 70 | +398 (227) | 0.082 | −6 (189) | 0.98 |
| 0.8 | 0.10 | 73 | 55 | 85 | +352 (237) | 0.14 | −296 (197) | 0.14 |
| 0.0 | 0 | 56 | 63 | not run | −100 (205) | 0.63 | not run | |
| 0.6 | 0 | 78 | 64 | not run | +121 (206) | 0.56 | not run | |

1. **R − S rises with geography, as predicted in direction, and no single estimate is firm.** It runs from negative at geo 0 to
   positive at 0.6 and 0.8, and the +398 at geo 0.6 repeats the primary run's +389 on fresh seeds. Each estimate has an SE of 200 to 240
   ticks and a p between 0.08 and 0.64, uncorrected.
2. **The prediction of about zero at geo 0 was not met while the cascade is on** (−393, p = 0.09). The premise was wrong: the cascade
   makes R's release sites cluster in space and time, S's are uniform and independent, so R and S differ in law even without geography.
   With the cascade off, R − S at geo 0 is −100 (SE 205), within one SE of zero, which is the cleaner null.
3. **R − P is nowhere clearly positive**: +54 at geo 0.3, −6 at 0.6, and negative at 0 and 0.8 (−486 at geo 0 is p = 0.03, one of ten
   comparisons here). A flow with the same spatial profile but not paired with the breakdown does as well as R at every strength of
   geography tried.
4. **The cascade's share in P2 is not established.** At geo 0.6, R − S is +121 (SE 206) without the cascade and +398 (SE 227) with it;
   the difference is within one SE. The cascade was asked for to give P2 more room, and these seeds cannot say whether it does.

**The heat arm across the supply grid** (extra; arm N alone, 30 development seeds 700801–700830, T = 6,000, the 12 supplies of the SR-1
grid; `dev/extras/n_supply.py`). N has a loop alive at T in 0 of 30 runs at every supply. Its mean lifetime depends on the ambient flow
alone (31–32 ticks at ambient 4, 51 at 8, 111–135 at 12, 771–928 at 16) and not on n_in, because the ambient flow is the only energy N
receives that its loops can use. In the first version's sweeps (geo 0, no cascade) N lived at n_in 3, ambient 24 (19 of 32 alive at
6,000), a supply beyond this grid. So the extinct heat arm is not a quirk of the supply SR-1 chose: P1 cannot be read anywhere in the
grid, and a setting for it lies at a richer supply, where R is far from its limit.

**Viability index** (runs with a loop alive at the fork tick: R 154, S 125, N none; 97 seeds with both R and S).

| | R | S |
|---|---|---|
| VI (mean over the four disturbances) | 0.652 | 0.661 |
| none (the undisturbed future) | 0.935 | 0.878 |
| cull | 0.963 | 0.912 |
| starve | 0.933 | 0.858 |
| thin | 0.036 | 0.002 |
| shift | 0.675 | 0.872 |
| breadth (mean, 0 to 4) | 2.82 | 2.90 |

1. **The scalar index does not separate R from S, but the profile does.** R − S on VI is −0.006 (SE 0.013, p = 0.69). Moving R's
   release sites half the lattice costs R 26 points of survival (none minus shift = 0.260, SE 0.027, p = 5×10⁻⁶), and costs S nothing
   (0.006, SE 0.022), as it must, since S's sites are uniform. R's persistence is bound to the place where breakdown puts its flow. The
   R − S contrast on shift (−0.175, SE 0.036) is partly built in for the same reason; the within-R drop is the number that carries the
   reading. The other uncorrected R − S profile contrasts are cull +0.054 (p = 0.009), starve +0.067 (p = 0.022) and thin +0.031
   (p = 0.003).
2. **At the strengths chosen in advance the battery discriminates by one component.** Cull and starve are survived by nearly every
   population (88% and 79% of R runs at 1.0), thin is fatal to nearly every one (87% of R runs and 99% of S runs at 0.0), and shift is
   the only entry in mid-range (0.675; 31% of R runs at 1.0 and 5% at 0). The strengths were set without calibration. The next step for
   the measure is to calibrate each disturbance on the selection seeds, by a rule declared first, or to replace the fixed strengths by
   the dose at which half the replicates fail.
3. **The undisturbed fork predicts the run it came from.** Among runs alive at the fork tick, 0.935 of R's and 0.888 of S's are alive
   at T, against a mean base share of 0.935 and 0.878.
4. **VI is not a proxy for population size here.** Its rank correlation with the number of loops at the fork tick is 0.19 over 279 runs
   (for reachable states, under the first version's coarse-graining A, it was −0.59 against the mean number of loops). R has more loops at the fork tick than S (median 18 against 12).
5. **No class mix.** τ_v cannot be proposed because no N run survives to the fork tick (0 of the 20 needed). The creative and
   captured classes, and with them the capture-versus-creative claim in the form decided, cannot be stated at this setting. The VI
   quartiles among survivors are [0.625, 0.688, 0.75] in both R (144 runs) and S (111 runs).

**G5.** 32 of 32 planted series flagged and 2 of 32 noise series: pass.

**What this shows, and what it does not.** In this model the place of the release matters, and the loops follow it: release at the
breakdown sites outlives the same energy spread uniformly (P2), the advantage is carried by the spatial profile of the flow and not by
the pairing of a release with its own breakdown (R − P), and the population that lives on the flow is bound to its place (the within-R
shift drop). It does not show that energy born of breakdown does something that energy arriving in the same places would not (R − P),
it does not show that virulence does anything against the heat arm (P1 is trivial), and it cannot yet classify runs as creative or
captured. The R − S advantage came back at the same size on 100 fresh seeds (+398, p = 0.08) and was small without the cascade (+121,
p = 0.56), so how much of it the cascade carries is open. All of it is development-seed description.

## The third version

The operator's three decisions of 5 December (after the second version): R minus P as a third primary contrast, a second setting for P1,
and viability strengths at the dose at which half the replicates fail. Everything below is development-seed description, run with the
code as it stands and nothing registered. The second version's findings above stand unchanged: `dev/primary.json` is not touched, and
the third version's primary run at the SR-1 setting is checked against it (see below).

### The selection rule SR-2 and what it chose

SR-2 is in `flow1_probe.py` and was written before any arm ran at the setting it chooses. It gives the second setting, at which P1, τ_v
and the class mix are read, **from the heat arm alone**: everything SR-1 froze (the fixed parameters, geo 0.6, cascade 0.10, n_in 3)
except the ambient flow, which is taken from 16, 18, …, 40 as the one at which arm N has a loop alive at T in the share of the 60
selection seeds (700001–700060, the seeds of SR-1's supply step) closest to 0.50, provided that share lies in [0.30, 0.70]. Ties go to
the lower ambient (distances rounded to 9 places, as in SR-1). If no ambient qualifies the selection stops and says so, and the grid is
not widened by the script. Neither R nor S is run in this step, so no contrast enters the choice. `primary` refuses a frozen file whose
choice disagrees with the rule applied to its own stored evidence, as for SR-1.

| ambient | 16 | 18 | 20 | 22 | **24** | 26 | 28 to 40 |
|---|---|---|---|---|---|---|---|
| share of N runs with a loop alive at T | 0.00 | 0.02 | 0.03 | 0.23 | **0.50** | 0.88 | 1.00 |

SR-2 chose **ambient 24** (490 s on four workers; `dev/frozen_p1.json`, which carries the evidence). The share is exactly the target, so
no tie arose, and 24 is the only value of the grid inside the range: the curve is steep (two units of ambient flow take N from 0.23 to
0.50 to 0.88), so a finer grid would have been needed had the target fallen between two of its points. In the first version's sweeps
(geo 0, no cascade) N at n_in 3 and ambient 24 had 19 of 32 runs alive at 6,000, which is the same neighbourhood. The ambient flow is
twice the SR-1 setting's (12). The operator's expectation is that R is far from its limit here, which is why P2, R − P and the
viability profile are read at the SR-1 setting instead; the primary run at this setting (below) shows how far.

### The calibration rule SR-3, where it stopped, and amendment A1

SR-3 is in `flow1_probe.py` and was written before any run of it. It replaces the second version's fixed strengths (a half for cull,
starve and thin, half the lattice for shift) by **the dose at which half of the replicates fail**. For each of cull, starve and thin and
at each setting, on selection seeds: the reference runs are taken to the fork tick (5,000); every reference run with a loop alive then is
forked, four replicates at each dose of 0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 0.98
and 0.99; the share of replicates with a loop alive at T is pooled over the reference runs; and the dose chosen is the one whose pooled
share is closest to one half, provided it lies in [0.25, 0.75] (ties to the lower dose; distances rounded to 9 places). The reference
runs are the arms and seeds the setting itself uses: **R and S pooled on seeds 700001–700060 at the SR-1 setting** (where the viability
profile is read) and **arm N on seeds 700001–700100 at the SR-2 setting** (where τ_v is read, from the heat arm's own survivors). Shift
is not calibrated: half the lattice is the largest displacement there is (a shift by the whole lattice moves nothing), and the heat arm
cannot feel it. The doses are then used in the forks of the primary run on the check seeds.

Pooled share of replicates with a loop alive at T, by dose (the first line of each block is the undisturbed share). SR-1 setting, R and S
pooled (79 of 120 reference runs had a loop alive at the fork tick: R 38, S 41; 1,457 s):

```
undisturbed 0.918
cull    0.02:0.92  0.1:0.93  0.2:0.94  0.3:0.93  0.5:0.93  0.7:0.92  0.8:0.87  0.85:0.83  0.9:0.71  0.95:0.46  0.98:0.21  0.99:0.09
starve  0.02:0.90  0.1:0.94  0.2:0.91  0.3:0.90  0.5:0.86  0.7:0.89  0.8:0.86  0.85:0.88  0.9:0.80  0.95:0.83  0.98:0.78  0.99:0.78
thin    0.02:0.86  0.1:0.72  0.15:0.62 0.2:0.53  0.25:0.40 0.3:0.29  0.4:0.10  0.5:0.02   0.6 and above: 0.00
```

SR-2 setting, arm N alone (66 of 100 reference runs had a loop alive at the fork tick; 996 s):

```
undisturbed 0.822
cull    0.02:0.81  0.1:0.83  0.3:0.88  0.5:0.84  0.6:0.75  0.7:0.67  0.8:0.58  0.85:0.50  0.9:0.38  0.95:0.20  0.98:0.09  0.99:0.06
starve  0.02:0.88  0.1:0.86  0.3:0.86  0.5:0.80  0.7:0.79  0.8:0.78  0.85:0.78  0.9:0.76  0.95:0.72  0.98:0.73  0.99:0.73
thin    0.02:0.75  0.05:0.66  0.1:0.53  0.15:0.32  0.2:0.25  0.25:0.11  0.3:0.02  0.4 and above: 0.00
```

**SR-3 as first declared stopped at the SR-1 setting.** For **starve** no dose of the grid has a pooled share in the range: the curve is
flat, and the lowest share it reaches is 0.785, at 0.98 and 0.99 (the stores are at most 40 quanta, so from a dose of 0.98 they are
emptied, and a dose of 0.99 does nothing more). Emptying every store leaves 78 replicates in 100 alive (R 0.88, S 0.70, against 0.97 and
0.87 undisturbed). The same flat curve is there at the SR-2 setting, where its lowest share (0.72) happens to fall just inside the range.
In this model the stores are no buffer: a population that loses all of them is refilled from the flow in four replicates out of five. So
"the dose at which half the replicates fail" **does not exist for starve**, at either setting, and the rule as declared could not give a
strength for it. The calibration wrote its evidence and stopped; the grid was not widened (a wider grid could not help: a dose of 1 is
the same as 0.98 on stores of at most 40 quanta). Cull and thin each had a dose in the range.

**Amendment A1, made after seeing the stop, before any check seed was run at that setting.** A kind with no dose in the range no longer
stops the calibration: it takes the dose whose share is closest to the target (here the strongest starve in effect) and is **flagged
off target** in the file, in the reports and in the primary run's file. Where a dose is in the range nothing changes (the range is
symmetric about the target, so the nearest dose is then the rule's dose; this is tested). The stop file is kept as evidence
(`dev/calibration_p2_setting_stopped.json`); `dev/calibration_p2_setting.json` was made from its per-run evidence by `calibrate --from`,
which does not run anything again (the runs are deterministic, so a fresh run would have the same runs and the same doses; the command
checks that the evidence is the reference runs the rule declares). The SR-2 setting's file was written by the rule as first declared and
passes the amended check unchanged.

| Setting | cull | starve | thin | shift | pooled share at the doses (cull, starve, thin) |
|---|---|---|---|---|---|
| SR-1 (R and S pooled) | 0.95 | **0.98, off target** | 0.20 | 1 (not calibrated) | 0.462, **0.785**, 0.535 |
| SR-2 (N) | 0.85 | 0.95 | 0.10 | 1 (not calibrated) | 0.496, 0.723, 0.530 |

At the SR-1 setting the doses are those of R and S pooled, and they do not bite the two arms alike: at those doses R alone has 0.50, 0.88
and 0.72 alive for cull, starve and thin, and S alone has 0.43, 0.70 and 0.36. A dose at which half of the pooled replicates fail is not a
dose at which half of each arm's do, and the difference is the thing the viability profile is for.

### The primary run at the SR-2 setting (P1, τ_v and the class mix)

200 check seeds (700501–700700, disjoint from every selection and calibration seed), geo 0.6, cascade 0.10, n_in 3, **ambient 24**,
T = 6,000, arms R, N and S (no P), forks at tick 5,000 at the SR-2 doses (cull 0.85, starve 0.95, thin 0.10, shift 1). 706 s on four
workers. The figures are from `python3 flow1_probe.py primary-report dev/primary_p1_setting.json`, or marked as extra. Descriptive:
development seeds, nothing registered.

| Arm | Mean lifetime (ticks, censored at 6,000) | Loop alive at T | Loops at the fork tick (median) |
|---|---|---|---|
| R | 6,000.0 | 200 of 200 | 38 |
| N | 5,090.4 | 123 of 200 | 5 |
| S | 6,000.0 | 200 of 200 | 38 |

1. **P1 is informative here.** R − N = +909.6 ticks (SE 99.3); R longer in 77 seeds, shorter in none, tied in 123 (both alive at T);
   sign-flip p = 5×10⁻⁶, the floor of 200,000 random patterns (all 77 non-zero differences are positive, so the exact one-sided p is
   2⁻⁷⁷). The 77 are the seeds in which N went extinct (median extinction at tick 3,668, quartiles 2,715–4,619, the first at 901); in
   them R outlives N by 2,363 ticks on average (median 2,332, the smallest +22). N has a loop alive at T in 61.5% of the check seeds
   (123 of 200) against 50% in the selection seeds (60). Where the heat arm can live, release at the breakdown site outlives it; at the
   SR-1 setting this contrast was trivial because N was extinct in every run.
2. **R − S is a tie, as it must be where both are at the ceiling.** Both are alive at T in all 200 seeds (no non-zero difference,
   p = 1). P2 is read at the SR-1 setting only.
3. **At N's own strengths R and S are at the ceiling of the viability index** (extra detail: R has VI below 1 in 3 of 200 runs, S in 1,
   the lowest 0.938):

   | Runs with a loop alive at the fork tick | R (200) | N (137) | S (200) |
   |---|---|---|---|
   | VI (mean over the four disturbances) | 0.999 | 0.672 | 1.000 |
   | none (undisturbed) | 1.000 | 0.867 | 1.000 |
   | cull 0.85 | 1.00 | 0.51 | 1.00 |
   | starve 0.95 | 1.00 | 0.76 | 1.00 |
   | thin 0.10 | 1.00 | 0.53 | 1.00 |
   | shift (half the lattice) | 1.00 | 0.89 | 1.00 |
   | breadth (mean, 0 to 4) | 4.00 | 3.26 | 4.00 |

   N's shift entry equals its undisturbed share within noise (0.89 against 0.87), because N releases nothing to move. R minus S on VI
   is −0.001 (SE 0.001, p = 0.63).
4. **τ_v can now be proposed, and the class mix cannot be read as a claim.** τ_v is 0.875, the 90th percentile of the VI of the 123
   surviving N runs. Among the runs with a loop alive at T, R has 200 creative and 0 captured, S has 200 and 0, and N has 18 creative and
   105 captured. R and S have a median of 38 loops at the fork tick to N's 5, so this contrast is the one the second version's limit 3
   warned of: R against N on VI is confounded with supply, and the one comparison that is not, R against S, is a tie at the ceiling. The
   rank correlation of VI with the number of loops at the fork tick is 0.76 over 537 runs, against 0.19 at the SR-1 setting in the
   second version, which is limit 1 at work: here the whole difference between the arms is abundance. The capture-versus-creative claim
   in the form decided (a class mix against a heat-arm threshold) needs a regime in which N is alive and R and S are not at the
   ceiling. The two settings looked at are at the two ends: at ambient 12 (SR-1) R and S are fragile and N is dead, at ambient 24
   (SR-2) N is half alive and R and S are saturated. Whether an intermediate supply serves both (N alive in enough runs for a τ_v, R
   and S short of the ceiling) was not looked at; the SR-2 evidence has N alive in 0.23 of the selection seeds at ambient 22.
5. **G5:** 32 of 32 planted series flagged and 0 of 32 noise series, pass.

### The primary run at the SR-1 setting (P2, R minus P and the viability profile at calibrated strengths)

The same 200 check seeds (700501–700700), geo 0.6, cascade 0.10, n_in 3, **ambient 12**, T = 6,000, arms R, N, S and P, forks at tick
5,000 at the SR-3 doses of this setting (cull 0.95, **starve 0.98 (off target)**, thin 0.20, shift 1). 772 s on four workers. The
figures are from `python3 flow1_probe.py primary-report dev/primary_p2_setting.json`, or marked as extra. Descriptive: development
seeds, nothing registered.

**This run is the second version's run with other forks.** The forks of a run have streams of their own, so a change of dose changes
the viability fields and nothing else. `dev/extras/verify_against_second_version.py` compares the 800 rows (4 arms × 200 seeds) with
`dev/primary.json`: no field differs outside `vi`, `vi_profile` and `vi_breadth` (the undisturbed share `vi_base` included), and 680 of
the 2,400 viability fields differ, as they must. So the lifetimes, P2 (+389.2, p = 0.0075) and R − P (+2.4, p = 0.99) are the second
version's numbers bit for bit, and the second version's account of them (above) stands; what is new is the viability profile.

| Arm | Mean lifetime | Alive at T | Contrast | Mean difference (SE), ticks | Longer / shorter | Sign-flip p |
|---|---|---|---|---|---|---|
| R | 5,283.7 | 144 of 200 | P1: R − N, one-sided | +5,169.0 (98.0) | 200 / 0 | 5×10⁻⁶ (the floor) |
| N | 114.6 | 0 of 200 | P2: R − S, two-sided | +389.2 (144.6) | 74 / 45 | 0.0075 |
| S | 4,894.5 | 111 of 200 | P3: R − P, two-sided | +2.4 (143.7) | 45 / 50 | 0.99 |
| P | 5,281.3 | 147 of 200 | | | | |

P1 at this setting is trivial (N is extinct in every run); it is read at the SR-2 setting. P2 and P3 are read here.

**Viability profile at the calibrated strengths** (runs with a loop alive at the fork tick: R 154, S 125, N none; 97 seeds with both
R and S):

| | R | S | R − S (SE), 97 paired seeds | p |
|---|---|---|---|---|
| VI (mean over the four disturbances) | 0.666 | 0.597 | +0.090 (0.019) | 1×10⁻⁵ |
| none (undisturbed) | 0.94 | 0.88 | +0.077 (0.023) | 0.0018 |
| cull 0.95 | 0.49 | 0.40 | +0.134 (0.032) | 6×10⁻⁵ |
| starve 0.98 (off target) | 0.88 | 0.72 | +0.162 (0.037) | 4.5×10⁻⁵ |
| thin 0.20 | 0.62 | 0.40 | +0.240 (0.039) | 5×10⁻⁶ |
| shift (half the lattice) | 0.68 | 0.87 | −0.175 (0.036) | 1.5×10⁻⁵ |
| breadth (mean, 0 to 4) | 3.23 | 2.83 | | |

(The "none" contrast is extra; the rest are the report's. All uncorrected, and the 5×10⁻⁶ entries are at the floor of 200,000
patterns.)

1. **The calibration did what it was for, on its face.** At the second version's fixed strengths VI was R 0.652 and S 0.661 (R − S
   −0.006, p = 0.69) because cull and starve sat near the ceiling and thin at the floor (cull 0.96 and 0.91, starve 0.93 and 0.86, thin 0.036 and 0.002 in R and S). At the calibrated doses
   every component but shift is in mid-range, VI is R 0.666 and S 0.597, and each of the four components separates the arms. Shift is
   unchanged (R 0.68, S 0.87 against 0.675 and 0.872) because it was not calibrated: same dose, same streams.
2. **Most of that separation is the number of loops.** R has more loops at the fork tick than S: a median of 18 against 12 over the
   97 seeds (means 16.8 and 11.6), and the rank correlation of VI with that number is 0.53 over 279 runs (0.19 at the fixed
   strengths). The extra `dev/extras/size_match_vi.py` repeats the contrasts at matched size. No prediction was written before it was
   run: the question came from the first look at these numbers. R minus S, in VI units:

   | | VI | none | cull | starve | thin | shift |
   |---|---|---|---|---|---|---|
   | all 97 paired seeds | +0.090 | +0.077 | +0.134 | +0.162 | +0.240 | −0.175 |
   | paired, loop counts within 5 (39 seeds) | +0.021 (0.031) | +0.071 (0.032) | +0.115 (0.052) | +0.077 (0.057) | +0.103 (0.067) | **−0.212 (0.045)** |
   | paired, loop counts within 3 (25 seeds) | −0.003 (0.038) | +0.070 (0.031) | +0.080 (0.067) | −0.010 (0.062) | +0.100 (0.076) | **−0.180 (0.055)** |
   | unpaired, stratified by loop count (R 154, S 125 runs) | −0.007 | +0.002 | +0.002 | +0.067 | **+0.125** | **−0.221** |
   | stratified, permutation p (20,000, within strata) | 0.72 | 1.0 | 1.0 | 0.084 | 0.002 | 5×10⁻⁵ |

   The strata are the pooled quartiles of the loop count (≤ 11, 12–15, 16–18, ≥ 19); R has 22, 21, 53 and 58 runs in them and S has
   54, 48, 15 and 8, and within every stratum the difference in VI is between −0.028 and +0.029. At equal size the scalar index, cull
   and the undisturbed future do not separate R from S; what is left is **place** (shift: R loses 0.22 more than S, p 5×10⁻⁵, and it
   holds in every one of the four ways of looking) and, in the stratified comparison, **quantity** (thin: R +0.125, p 0.002, but
   +0.100 and +0.103 and not clear in the paired ones). The reading: R's advantage on the scalar index is that its flow builds larger
   populations, which are harder to cull and to thin; what R is not is more robust than S at a given size, except against a loss of
   quantity, and what it is, at any size, is bound to the place its flow comes to. Caveats, which are large: the count at the fork
   tick is itself a consequence of the arm, so matching on it asks whether a population of a given size is more viable under R, not
   whether R causes viability; the paired comparisons rest on 25 and 39 seeds; the strata are coarse and unbalanced; none of this was
   corrected for multiple comparisons or declared first.
3. **The report said the opposite until this was found.** The second version's printed note that R and S having equal supply made their
   viability contrast "not an abundance effect" was wrong, because equal supply is not an equal population. The report now prints the
   two medians and says the contrasts are not size-matched, and limit 3 above is corrected.
4. **Starve is off target and tests little.** No dose of the grid brings the pooled share of replicates below 0.78: emptying every
   store (0.98 and 0.99) leaves 78 replicates in 100 alive, 88% in R and 72% in S. The stores are no buffer here, so starve is a
   disturbance the model barely feels (see the calibration section).
5. **R − P is null again** (the same runs): the spatial profile of the flow, not the pairing of a release with its own breakdown, is
   what R has over S. P is not forked, so there is no viability contrast with P.
6. **No class mix at this setting**: τ_v cannot be proposed because no N run survives to the fork tick. R's survivors have VI
   quartiles 0.56, 0.69, 0.75 (144 runs) and S's 0.50, 0.63, 0.75 (111 runs).
7. **G5:** 32 of 32 planted series flagged and 2 of 32 noise series, pass (the same series as the second version).

### The three primaries as one family

`python3 flow1_probe.py family dev/primary_p1_setting.json dev/primary_p2_setting.json`. Holm's step-down at α = 0.05 over the three
(the i-th smallest p multiplied by 3 − i + 1, capped at 1, made non-decreasing). P1 comes from the SR-2 setting's run and P2 and P3
from the SR-1 setting's, so the family spans two settings and two registered runs.

| | Contrast | Setting | Mean difference (SE), ticks | Longer / shorter of 200 | p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| P1 | R − N, one-sided | SR-2, ambient 24 | +909.6 (99.3) | 77 / 0 (123 tied, both alive at T) | 5×10⁻⁶ | 1.5×10⁻⁵ |
| P2 | R − S, two-sided | SR-1, ambient 12 | +389.2 (144.6) | 74 / 45 | 0.0075 | 0.0149 |
| P3 | R − P, two-sided | SR-1, ambient 12 | +2.4 (143.7) | 45 / 50 | 0.987 | 0.987 |

On these development seeds P1 and P2 hold after the correction and P3 does not. The 5×10⁻⁶ is the floor of 200,000 random sign
patterns (the exact one-sided p for P1 is 2⁻⁷⁷), so the adjusted value is the floor times three. None of it is registered: the seeds
are development seeds, the settings were chosen by looking at related runs, and the figures describe this model at these settings.

### What the third version shows, and what it does not

It shows, on development seeds and in this model:

- **Virulence beats the heat arm where the heat arm can live** (P1): at ambient 24, where N has a loop alive at T in 61.5% of runs,
  release at the breakdown site outlives N in every seed in which they differ (77 of 77, by 2,363 ticks on average).
- **Place is what R has over S, and the population is bound to it** (P2, shift): R outlives S by 389 ticks, and in every way of
  matching or stratifying on the size of the population at the fork tick, moving R's release sites half a lattice costs R about
  0.2 more survival than it costs S.
- **The pairing of a release with its own breakdown adds nothing to the place** (P3 null, twice: +2.4 here, −6 at the same setting
  on fresh seeds in the second version's geography control).
- **Calibrating the battery makes the profile discriminate, but most of what it then shows is size**: the scalar index, cull and the
  undisturbed future go with the number of loops at the fork tick; place and, less firmly, quantity do not.

It does not show:

- **Anything about creative against captured.** τ_v and the class mix can be read only at the SR-2 setting, where R and S are at the
  ceiling of the index (38 loops at the fork tick against N's 5), so the class mix there is supply, and R against S is a tie.
- **That the profile is calibrated.** Starve has no dose at which half the replicates fail, at either setting.
- **That the contrasts hold off the development seeds**: nothing here is registered.

Limits of the third version, for the operator (items 2–6 are new, 1 and 7 restate decisions that are mine):

1. **Starve cannot be calibrated** (above). Options: keep it flagged at its maximum (the present amendment A1), drop it from the index
   (the index over cull, thin and shift can be computed from the stored profiles), or replace it with a harsher disturbance, for
   example a cut of the stores together with a gap in the flow.
2. **The class-mix problem.** At ambient 12 N is dead (no τ_v); at ambient 24 R and S saturate and the index is a supply index. A
   regime in which N lives in enough runs for a τ_v and R and S sit short of the ceiling was not looked at; the SR-2 evidence has N
   alive in 0.23 of the selection seeds at ambient 22, and SR-2's grid moves in steps of two. An intermediate supply, or common doses
   at both settings, would be the next thing to try. A heat-arm τ_v read at one setting cannot be carried to the other as it stands,
   because the doses differ (calibrated on N at the SR-2 setting, on R and S pooled at the SR-1 setting).
3. **The reference arms for SR-3** (R and S pooled at the SR-1 setting, N alone at the SR-2 setting) and the pooling of arms are my
   choices. R and S respond very differently at the same dose (at the SR-1 doses R alone has 0.50, 0.88 and 0.72 alive for cull,
   starve and thin and S alone 0.43, 0.70 and 0.36), so "half the replicates fail" is a property of the pool.
4. **Amendment A1** to SR-3 (the nearest dose and a flag, in place of a stop) is mine, made after the stop and before any check seed
   ran at that setting. It needs the operator's confirmation.
5. **The decision code for P3** is not defined: the note's proposed codes (V1 if P1 passes and every gate passes, V2 if P2 also
   passes) were written for two primaries and keep R against P as a diagnostic.
6. **The VI contrast is not size-matched** in the probe, and the size-matched version above is an extra. If the viability profile is
   to carry a claim, a size-matched contrast (or a size-matched variety measure, which was the operator's first wording of decision 4)
   should be declared first.
7. SR-1, SR-2 and SR-3's grids, targets and ranges, h and the number of replicates are researcher choices.

## The amendments of 7 December 2026

The operator amended four parts of the theory: **base materialism as entropy** (to be retested), **virulence as the transmission of
dissolution** (it speeds up the dissolution, which is the speed of entropy circulating in the system), **collapse** (the progress of
intelligence is increased by collapse; deterritorialization gives more creative opportunities in a positive feedback loop), and
**recurrence** (not monogamous; every recurrence repeats with difference, Deleuze's *Difference and Repetition*). The design note's
section "Amendments of 7 December 2026" records each in the operator's words, says what it replaces, and declared the retest and its
predictions before any arm of it was run. What was built and run here:

- **The entropy account** (`flow1_measures.py`, tested): `circulation(sub)` reads from the substrate alone how fast energy goes round the
  bound account (`freed`, `stock`, `omega_bound` = freed / stock, `tau_bound` = 1 / omega_bound, `mean_level`, `overflow_share`);
  `entropy_account(series, params, initial_total, initial_held)` (and `run_account(run, sub)`) reads the ledger of a run as the production of
  entropy σ (the mean rise of the heat series), the stock of quanta not yet dissipated, the circulation speed ω = σ / stock (τ = 1/ω), how
  much of σ passes through loops (`through`, `loop_share`), and how much of the free supply loops take (`capture`). Every line is an
  integer sum from the ledger's own series. Eight new tests: a substrate whose breakdown is known tick by tick, the overflow share, the
  fixed throughput under a transmission, two worlds worked by hand (loops living on their stores; every quantum of the supply taken), a
  world in which all heat is the loops' (so `through` must equal σ through links, births and deaths), agreement with the world's own
  accounts on real runs of every arm with bodies on, and the refusals.
- **The retest** (`dev/extras/entropy_retest.py`, output `dev/extras/entropy_retest_output.txt`; 5 settings × 100 development seeds
  700831–700930 × arms R, S, N, 402 s). Settings A0, A1, A2 raise the cascade (0, 0.10, 0.20) at the SR-1 setting; B1 and B2 reach the
  speeds of A1 and A2 by a higher base breakdown probability b (0.318, 0.394, found by bisection on the substrate alone) with no
  transmission. At the fixed influx, σ is 42.0 quanta per tick in every run (conservation), so what transmission changes is the stock.
  **M1 and E1 were supported; E2, E3 and E4 were not distinguished from zero.**

  | | τ_bound | follow_excess | R lifetime (alive at T) | S lifetime (alive at T) | N |
  | --- | --- | --- | --- | --- | --- |
  | A0, cascade 0 | 19.0 | −0.001 | 5,425 (79) | 4,821 (57) | 124 (0) |
  | A1, cascade 0.10 | 14.7 | 0.170 | 5,247 (69) | 4,933 (52) | 124 (0) |
  | A2, cascade 0.20 | 11.7 | 0.292 | 5,277 (70) | 4,840 (59) | 124 (0) |
  | B1, b 0.318 | 14.7 | −0.001 | 5,448 (77) | 5,169 (64) | 124 (0) |
  | B2, b 0.394 | 11.7 | −0.002 | 5,526 (80) | 5,093 (63) | 124 (0) |

  R(A1) − R(A0) = −178 (SE 211), R(A2) − R(A1) = +30 (213), R(A1) − R(B1) = −200 (196), R(A2) − R(B2) = −249 (172), and
  (R − S)(A2) − (R − S)(A0) = −167 (327). R lives to T in 69 to 80 runs of 100, so the restricted mean is near its ceiling and a
  lifetime contrast has 80% power only above about 430 to 530 ticks (810 for the last). Post hoc (read after the lifetime results; labelled
  so in the report), the share of the free supply that loops take differs between settings by at most 0.02 (all p above 0.15, SE about
  0.015), while R takes 0.09 to 0.135 more of it than S in every setting (p ≤ 0.001): the place effect, read as interception of the
  dissipation. A 63% rise in the circulation speed of the bound account (ω_bound 0.053 to 0.086) changed nothing the run can see, by either
  route to it. What a loop's life answers to here is how much free energy enters the flow (R against N) and where (R against S).
- **Probe C1** (`dev/extras/collapse_opportunities.py`, output `dev/extras/collapse_opportunities_output.txt`; forks at tick 5,000 of the A1
  runs, default strengths, four replicates, arms R and S, 207 s). After a **territorial** collapse the rates of links formed and of births
  per loop-tick over the next 1,000 ticks exceed those after none: cull in R (×1.8 and ×1.7) and in S (×1.9 and ×1.8), shift in R
  (×1.5 and ×1.7), all p ≤ 0.00001 paired by seed; shift in S is null (+0.00002), which is right, because S releases at uniform sites.
  The comparators say what the rate answers to: thin (removes supply) lowers it, starve (empties stores) raises it a little. So it goes
  with the free supply per loop, which is also what any supply-limited population shows when it is knocked below its carrying capacity.
  A link formed is not a *positive connection* (persistence and enlarged reachable states while viable are not measured here), and nothing
  here measures intelligence.

What the amendments left unbuilt at that point, and why: loops could not change the substrate in this engine (the form levels and the
breakdowns are computed once per seed, before any arm, and loops have `body_q = 0`), so **the speed of dissolution could reach a loop
only as the timing and clustering of a supply whose amount the influx fixes**. The retest finds that inert within its power. The amended
claim that the speed matters beyond the amount, and the positive feedback of collapse, needed a path from loops to the substrate
(proposal 1 in the note: a loop raises the breakdown probability at its own cell by λ, default 0). Recurrence with difference and
several parents (proposal 2) needed a heritable trait vector and an inheritance stream of its own (default off, so existing runs stay
bit for bit as they are). Both were put to the operator in the note, with what each would cost; the operator approved them, with the
entropy account in the primary report and the wording *connections*, on 7 December, and all are built (next section).

Limits of the amendments' runs (for the operator):

1. **The retest's lifetime outcome is near its ceiling** (restricted mean 5,250–5,530 of 6,000; 69–80 runs alive of 100). Not
   distinguished is not absent; the capture share is the finer instrument, and it was read post hoc.
2. **ω and σ are mine**: σ is the rise of the heat series, ω is σ over the quanta not yet dissipated (the circulation speed of the whole
   account); `omega_bound` is the same for the bound account alone. They follow the operator's wording ("the speed of entropy circulating
   in the system") but the operationalisation is a choice, and `through` is the loops' dissipation only with `recycle` off.
3. **"Creative opportunity" is read as links formed and births per loop-tick, and "territorial collapse" as cull and shift.** Both are
   mine. Starve and thin were kept as comparators and behave differently from cull, which is the point of having them.
4. **The b values of B1 and B2** match the speed of A1 and A2 on the substrate (within 0.3%); they do not make the settings equal in
   anything else: a higher b also lowers the level at which forms break.
5. Development seeds only; the predictions were mine, written down before the run so that it could disagree with them, and it did.

## The approved proposals of 7 December 2026

After the amendments the operator approved four proposals (the mode switch, the approval, and the four as recommended): (1) loop-mediated
dissolution, (2) recurrence with difference, (3) the entropy account in the primary report, (4) the wording of intelligence. Development
seeds only; nothing registered or sealed. Each rule and prediction was written into the design note (section "The approved proposals",
under "Amendments of 7 December 2026") before the run it governs.

- **Proposal 1, loop-mediated dissolution (revision R3).** `Params.lam` (default 0): a loop raises the breakdown probability of the cell it
  stands on by `lam`. A world with `lam` above 0 recomputes the form levels and the breakdowns tick by tick from the random numbers its
  substrate stored (`Draws`; `make_substrate(..., keep_draws=True)`, and automatically when `lam` > 0), so the arms and the values of
  `lam` of one seed share their random numbers. At `lam` = 0 a recomputing world reproduces the precomputed substrate bit for bit (tested
  for every arm, with births, cascade and geography; `online=True` makes a `lam` = 0 run record where its loops stood). Arm P is refused
  when `lam` > 0 (it permutes events that then depend on the loops). `Run.substrate` is the substrate a run had; `loop_dissolution(sub)`
  reads breakdown under loops against elsewhere. 13 tests (34 cases) and 39 planted bugs, all caught.
- **Test F1** (`dev/extras/feedback_test.py`, output `dev/extras/feedback_test_output.txt`, data `dev/feedback_test.json`; the SR-1 setting,
  100 seeds 700101–700200, `lam` in {0, 0.05, 0.10, 0.20}, arms R, S and N, forks at tick 5,000; 735 s). The conservation argument holds:
  σ is 42.0 in every run, so `lam` changes the timing and the form of the supply, not its amount. **The coupling speeds the circulation**
  (ω rises with `lam`: +0.0093 in R at 0.20, +16%, and +0.0061 in S, +10%, every contrast p ≤ 0.0003; the heat arm N, which has no loop
  standing, does not move at all) **and does not buy the loops opportunity**: links and births per loop-tick do not change (R +0.00000
  and +0.00003, p ≥ 0.57), connections per loop-tick rise by 8% in R (+0.00009, SE 0.00007, not distinguished) and by 11% in S
  (+0.00013, one-sided p = 0.011). **Lifetime falls** with `lam` in R (−503 ticks at 0.20, SE 226, two-sided p = 0.028; the prediction that
  survival rises is contradicted) and in S (−303, not distinguished), through more extinctions and not through smaller surviving
  populations; the lift in links and births after a cull is not changed by the coupling (p ≥ 0.2). The reading declared in advance for
  this pattern is *speed without opportunity*: the dissolution that loops cause speeds the circulation of entropy through the system and
  costs the loops more than it gives them in this model. The limit of the test is that loops cannot move: collapse that frees a loop to go
  elsewhere (a line of flight) cannot happen here, so "deterritorialization gives creative opportunities" is tested only as the
  re-use of a place.
- **Proposal 2, recurrence with difference (revision R4).** `Params.traits` (default False, and then the earlier model bit for bit, whatever
  the other trait parameters say): each loop carries two traits in [0, 1], `early` (it divides when its store reaches 30 − round(14x), so
  anywhere from 30 down to 16) and `linking` (a candidate pair links with probability 0.05 × (1 + 6 × the mean of the two loops' linking)).
  A child's traits depend on `birth_kind`: `copy`, exactly its parent's (repetition without difference); `one`, its parent's with each trait
  changed with probability `mu` by `mut_step` up or down and kept within [0, 1] (repetition with difference from one parent); `several`,
  each trait taken from a loop chosen at random among those standing on the four cells next to the child's when the births step began (its
  parent is one of them), then changed as in `one` (repetition with difference from several parents, in which the two traits of one child
  may come from different loops). The draws come from an inheritance stream of its own, so the three kinds of one seed share the substrate,
  the first loops and the numbers that decide whether, and which way, a trait changes; forks carry the traits. 25 test functions (48 cases)
  and 67 planted bugs.
- **Exploration of the traits** (development seeds 700201–700240, 40 runs per configuration; descriptive; both parts were run before H1 was
  declared). Part A (`dev/extras/trait_balance.py`, output `dev/extras/trait_balance_output.txt`, data `dev/trait_balance.json`; 14
  configurations, 772 s). The traits matter: the viability index runs from 0.548 to 0.750 over the nine monomorphic pairs of first loops.
  One pair, early 1 and linking 0 (divide at a store of 16, link at the base rate), is within one standard error of the best on all five
  outcomes (none, cull, starve, thin, shift): the shocks agree on what to carry, more births and little linking. So there is no trade-off
  between the shocks in this trait space, and difference can pay only as a search, not as an insurance. A mixture is worth no more than the
  mean of its parts (n = 9 and 19). At μ = 0.2 and step 0.1, populations from first loops with random traits are nearly clones by the fork
  tick (variance of the traits 0.000, 0.003 and 0.017 in copy, one and several) and only about half the runs have a loop alive then, so the
  contrasts between kinds had n of 11 to 14 and nothing was distinguished. Part B (`dev/extras/trait_difference.py`, output
  `dev/extras/trait_difference_output.txt`, data `dev/trait_difference.json`; the same 40 seeds, 709 s) makes the difference large: first
  loops with all traits 0, all 0.5 or random, and mutation weak (μ 0.2, step 0.1) or strong (μ 0.5, step 0.25). The strong setting gives a
  variance of 0.026 to 0.055 in each trait at the fork tick in the kinds one and several, against 0.000 in copy; from first loops at 0 it
  also raises the mean (early 0.45 to 0.50, linking 0.23 to 0.27), because a trait cannot go below 0, and that is a drift toward the better
  value for early and away from it for linking. **No kind beats exact copy on the viability index from any start.** Several minus copy is
  −0.056 (SE 0.041, n = 19), +0.020 (SE 0.050, n = 16) and +0.016 (SE 0.060, n = 8) from first loops at 0, at 0.5 and at random; one minus
  copy is −0.034 (SE 0.047), +0.040 (SE 0.065) and −0.146 (SE 0.038, n = 12, p = 0.002, against difference). The three copy rows repeat part
  A's in every seed. The setting of H1 (first loops at 0, μ 0.5, step 0.25) was fixed by a rule about the adequacy of the manipulation,
  written before part B reported (the design note has the rule and the numbers).
- **Test H1** (`dev/extras/recurrence_test.py`; output `dev/extras/recurrence_test_output.txt`, data `dev/recurrence_test.json`; 200 seeds
  700301–700500, kinds copy, one and several, first loops with all traits 0, μ 0.5, step 0.25, forks at tick 5,000 in a calibrated and a
  half-strength battery and in three batteries with the difference taken away; 3,889 s on four workers) was declared in the design note
  before any run (the script as committed at `7530fb8`), and nothing was changed after the numbers were seen. **H1.1 is contradicted:
  several parents did worse than exact repetition.** The viability index at the calibrated strengths is lower for several than for copy by
  0.086 (SE 0.018, 102 pairs, two-sided p = 0.00002) and lower for one parent by 0.104 (SE 0.015, 87 pairs); several against one is not
  distinguished (−0.008, SE 0.022, 83 pairs). The manipulation worked (the variance of each trait at the fork tick is about 0.04 larger
  than in copy, all four p < 0.00001), and both robustness versions have the main sign and are themselves contradicted (loop counts
  within 3, 37 pairs: −0.052; every seed, a world with no loop counted 0, 200 pairs: −0.123). Taking the difference away at the fork does
  not bring the loss back: several with its difference taken away is still 0.071 below copy; the difference it keeps is −0.015 (p = 0.054,
  not distinguished); the standing difference is worth −0.003 (SE 0.007), so the variety carried into the shock insured by no more than a
  point, and the mutation that goes on after the fork costs 0.025 (p = 0.0006). The loss is there in undisturbed forks (−0.056). The
  reading, printed by the script from the rules declared in advance: **exact repetition wins**. A drift of the mean traits from (0, 0)
  into the middle of the trait square is the declared candidate for the load (a mutation load), and only a candidate: a post hoc regression
  (`dev/extras/recurrence_posthoc.py`, written after the result was read) finds no consistent dose-response on the mean traits within a
  kind, while the number of loops at the fork tick explains most of the variation. Limits: the comparison starts from the corner of the
  trait square; the traits have no trade-off, so variety could not insure (requisite variety); the strength of mutation was a choice
  made for the adequacy of the manipulation; loops cannot move. Nothing is registered.
- **Revision R5, mobility (the line of flight; `Params.mobile`, off by default, and then the earlier model bit for bit).** It needs `traits`.
  A third heritable trait, `moving` in [0, 1], handed on like the other two (`MOBILE_TRAITS`; the founders `middle` put every trait of the
  first loops at 0.5). After the upkeep (step 8b) every loop whose store is at least `move_cost` and below `move_below` (a loop that is hungry
  and can pay) moves, with probability `move_p` times its moving, to an empty neighbouring cell chosen uniformly at random (blind: no loop
  senses where the flow is), carrying its store and its traits; it pays `move_cost` to heat and its links dissolve at once. The movers go one
  at a time in a random order, so no two take one cell. The draws come from streams of their own (a fixed number every tick), so a mobile
  world in which every loop has moving 0 is the immobile world series for series, and a fork of a mobile world has a move stream of its own;
  a mobile world also keeps its moves per tick, and the digest of a run covers them. 16 test functions (51 cases) and 54 planted bugs: the
  mutation check caught 52 at once, and the two that survived (the order of several movers drawn from the loops' stream; a fork's move
  stream that ignores the tick it was made at) are caught since two tests were strengthened.
- **Exploration part C: is mobility a trade-off?** (`dev/extras/mobility_trade_off.py`, output `dev/extras/mobility_trade_off_output.txt`,
  data `dev/mobility_trade_off_c0.json` to `c3.json`; development seeds 700201–700280; four configurations of (`move_below`, `move_cost`),
  (10, 1), (16, 1), (10, 2) and (16, 2), tried in that order under a rule written into the design note before the script was built; 5,745 s
  in all, on four workers shared with other runs). The rule: a trade-off exists if moving 1 against moving 0 differs in sign between two of
  cull, starve, thin and shift, each by at least two standard errors, and moving 1 makes at least 0.005 moves per loop-tick. **No
  configuration met it.** Moving 1 beats moving 0 under every shock at (10, 1), (16, 1) and (10, 2), by 2.9 to 10.4 standard errors, and
  at (16, 2) under thin and shift (3.5 and 9.3) and not distinguishably under cull and starve (+1.0 and +0.9). So mobility as built is a
  dominant strategy against these shocks and not a trade-off, and **test H2b was not run** (variant h2b of `recurrence_test.py`, with the
  third trait and the survivors' moving, is in the script, smoke-tested on two seeds, and refuses to run until the constants the rule would
  have frozen are written into it). What the exploration does show (descriptive): flight is the largest effect on the viability index found so
  far. At (10, 1) the index is 0.591 (SE 0.022) with moving 0, where 53 of 80 worlds had a loop alive at the fork tick and 60% of the runs
  were alive at T, and 0.918 to 0.936 with any moving from 0.25 to 1, where all 80 worlds and all runs were: +0.33 to +0.35 (SE 0.02 to
  0.03), against 0.20 between the best and the worst of the nine pairs of part A. A little flight is enough (0.25 does as well as 1). Where
  moving costs more, the best value is interior and the same under every shock (the index runs 0.926, 0.912, 0.895, 0.873 from moving 0.25
  to 1 at (10, 2), and 0.909, 0.889, 0.850, 0.768 at (16, 2), where only 67 of 80 worlds with moving 1 had a loop alive at the fork tick):
  an optimum, not an insurance. A mixture of moving 0 and 1 is above the mean of its two parts at cost 1 (+0.157, SE 0.016 at (10, 1);
  +0.111, SE 0.022 at (16, 1)) and not at cost 2 (+0.016, SE 0.030; −0.070, SE 0.032): at cost 1 a minority of movers protects the rest,
  which is a concavity in the share of movers and not a variety that insures against different shocks.
- **Test F2, the line of flight** (`dev/extras/flight_test.py`, output `dev/extras/flight_test_output.txt`, data `dev/flight_test.json`; 100
  seeds 701401–701500; the SR-1 setting, arms R, S and N, `lam` in {0, 0.10, 0.20}, the loops fixed (as in F1) or free (mobility on, moving
  1 for ever, kind copy, early and linking 0, (`move_below`, `move_cost`) = (10, 1), which stands because part C's rule froze nothing);
  forks at tick 5,000 of none and cull in R and S; 1,350 s on four workers; run from the script as committed at `35ec561`). F2.1 to F2.4 and
  their reading were declared in the design note before any of this was built; F2.5 and the survival of forks were added after part C had
  reported and before any number of F2 existed. **F2.5, flight keeps the assemblage alive and busy (a replication of part C on fresh
  seeds), is supported in all four parts** (at `lam` = 0 in R, free against fixed: lifetime +805.7 ticks, SE 156.0; alive at T 1.00 against
  0.72; links per loop-tick 0.00186 against 0.00085; births per loop-tick 0.00141 against 0.00059; each p < 0.00001). **F2.1 is supported
  in every cell**: omega rises with `lam` among the free as among the fixed (R: +0.00895, SE 0.00016, against +0.00897, SE 0.00099), so
  flight neither removes nor enlarges the speed; the free circulate more slowly (omega 0.0449 against 0.0581 at `lam` 0) and capture 0.80
  of the supply against 0.46. **F2.2 is not distinguished** (the rise of connections per loop-tick with `lam` is larger among the free by
  +0.00013, SE 0.00010, one-sided p = 0.081, where 80% power needed 0.00024). **F2.3 is supported through the ceiling the addendum
  predicted**: the fixed lose 555 ticks of lifetime with `lam` (SE 260) and the free none, because every free run was alive at T at every
  `lam`. **F2.4 is marginal** (+0.00023, SE 0.00014, one-sided p = 0.0483, two-sided 0.097) and stands on F2.2's sign. The reading declared
  in the note has a gap for this combination (F2.2 not supported, F2.3 and F2.4 supported): the script as run printed "flight helps, not
  through the circuit" by the order of its rules, which contradicts F2.4; `read_f2` was amended afterwards (its docstring says so; the
  data and tests are untouched) to say that the combination is not covered, and the stored report is the amended one. The reading "line of
  flight" is not reached: **the conversion of the speed into connections is not shown at the declared threshold**. Descriptive and not
  predicted: links formed per loop-tick rise with `lam` more among the free than among the fixed (+0.00039, SE 0.00010, p = 0.00016), and
  connections rise with `lam` among the free (+0.00018, SE 0.00006) and not among the fixed (+0.00005, SE 0.00008): a hypothesis for a
  next test on new seeds (about 400 for 80% power at the size seen), not a result of this one.
- **Test H2a, test H1 from the middle** (`dev/extras/recurrence_test.py --variant=h2a`; output `dev/extras/recurrence_test_h2a_output.txt`,
  data `dev/recurrence_test_h2a.json`; 200 seeds 701001–701200, kinds copy, one and several, first loops with both traits at 0.5, μ 0.5,
  step 0.25, forks at tick 5,000 in the batteries of H1; 9,943 s on four workers shared with other runs (part C, F2 and the mutation checks); run from the snapshot of
  `d417803`; declared in the design note before any run). The reading by H1's rules, printed by the script: **nothing seen**; the reading
  predicted, search and not insurance, was not reached. H2a.1 is not distinguished (several minus copy on the viability index −0.0375, SE
  0.0246, 50 pairs, two-sided p = 0.141; one parent minus copy −0.0457, SE 0.0253, 52 pairs; the corner's were −0.086 and −0.104). H2a.2
  held in half: the mean early of several at the fork tick is above copy's (0.722 against 0.500, p < 0.00001) and its mean linking is not
  below (0.493 against 0.500, SE 0.041 of the difference). H2a.3 did not hold in its first half (the mean reached, −0.0169, SE 0.0256) and
  held in its second (the difference kept, −0.0206, SE 0.0130, not distinguished from 0, as predicted). The manipulation worked (the
  variance of each trait is 0.04 above copy's). The robustness version with loop counts within 3 is contradicted (−0.133, SE 0.035, 19
  pairs) and is not weighed: the rules read it only when H1.1 is supported, it is a subset chosen by a variable the treatment affects, and
  from the corner it went the other way round against the main contrast. Post hoc and unpaired: the varying kinds have about the same
  viability index from the corner and from the middle (one 0.571 and 0.578, several 0.577 and 0.554) and exact copy does not (0.668 and
  0.605), so most of the narrowing of the gap is a worse start for copy. Limits: two traits with no trade-off; the strength of mutation
  was a choice; loops cannot move. Nothing is registered.
- **Proposal 3, the entropy account in the primary report.** `primary-report` prints, per arm, σ, the stock, ω, τ, the throughput of loops,
  their share of the dissipation and the capture of the supply, with two-sided sign-flip contrasts R minus S and R minus P over the seeds
  with a loop alive at T in both arms. The primary file is format 4 (a row holds its run's account over ticks 1,000–5,999 and the
  circulation of its substrate; an older file reports "not recorded"). The two primary files of the third version were re-run at
  format 4 on their own seeds (`dev/primary_p2_setting_v4.json`, 1,043 s; `dev/primary_p1_setting_v4.json`, 1,877 s; reports in
  `dev/extras/primary_p2_setting_v4_report.txt` and `primary_p1_setting_v4_report.txt`): **every field of the format-3 files is identical in
  all 800 and 600 rows**, and the account and the circulation are the only additions. At the SR-1 setting R takes 11 points more of the
  free supply than S, passes 8 points more of the dissipation through its loops and circulates 5% more slowly (ω 0.0579 against 0.0616;
  each p = 5e-06 over the 81 seeds with a loop alive at T in both arms); R against P differs in none of the three (p ≥ 0.72); at the SR-2
  setting, where the supply is abundant, R and S are alike in all three (p ≥ 0.60). Reporting only: no run changed.
- **Proposal 4, the word.** The measure that stands in for the accumulation of positive connections is called *connections* in any
  write-up: links that stood at least 100 ticks, per loop-tick (`new_couplings`). Nothing here measures intelligence; self-prediction, which
  was ticked earlier, waits.

## Decisions of the first version (section 7 of the note; taken 5 December on the operator's delegation; each reversible until registration)

| Decision | Taken | Basis |
|---|---|---|
| Substrate | Standalone (this folder). | The engine's return circuits and refilled pools cannot be switched off cleanly. |
| Influx with a ceiling | Accepted, with the ceiling set cell by cell. A baseline flow that every arm receives is added (finding 1). | Without it the heat arm starves by construction. |
| Coarse-graining | Register A (loops alive × largest assemblage × mean store). Report B and C. | Superseded for the capture-versus-creative claim by the viability index; the three are kept as diagnostics. |
| Return-circuit variant | Secondary variant in stage 1. Built (`body_q`, `recycle`) and passing G3; not yet looked at in the probe. | |
| τ and δ | From the surviving null-arm runs, pooled over seeds, frozen before the run (proposals τ = 6.47 and δ = 0.57 from the 20 surviving N runs of sweep E). | Superseded by τ_v (above): reachable states tracks population size (finding 5). |
| Pair count and horizon | 32 pairs. Horizon 24,000 ticks, final window 2,000. | Survival at fragile settings is still falling at 6,000 ticks (finding 4). The second version's development run used T = 6,000 and 200 seeds; the horizon for a registration is undecided. |
| Registration route | Unchanged. The repository's sealing procedure, when the operator decides. Not started. | |
| Seeds | Development 700001–701999 (701000–701999 added for the next stage: H2a 701001–701200, H2b 701201–701400, F2 701401–701500; part C reuses 700201–700280). A registered run uses other seeds. | |

## Deviations from the note's candidate model

- **Baseline flow (`ambient`).** Quanta placed straight into the flow at random cells, the same in every arm, counted in the constant
  influx. `ambient = 0` is the note's pure model.
- **Births (`birth`, revision R1).** A loop with a large store may place a child on an empty neighbouring cell at a cost. Off is the
  note as written.
- **Geography (`geo`, revision R2) and cascade (`cascade`).** The influx weight along the rows, and breakdown made more likely by
  neighbours that lost a level on the previous tick. Both are zero in the first version and in the note.
- **The note's K** (top form level) is `max_level` here, because the note also uses K for the retention count in G6.
- **Store ceiling and upkeep.** A loop's store above `s_max` is lost to heat. A loop that cannot pay its upkeep in full pays what it has
  and dies. Free flow decays to heat at a fixed rate per quantum.
- **Not built:** the removal test (see finding 8), self-prediction, and an afterglow window for the earlier "haunt" reading.

## Development findings of the first version (descriptive; the parameters were chosen by looking at these seeds; P was called S)

1. **The heat arm starves by construction in the pure model.** In sweep A (no births, 25 settings, 6 seeds each, 3,000 ticks) the heat
   arm N has no survivor at any influx while the baseline flow is 12 or less, and survivors (5 or 6 of 6) only at 16. At baseline 0,
   the note's pure model, R survives in 1 of 6 runs at influx 3 and in all 6 at influx 4 and 6, and in none at 1 or 2. P1 as written
   then asks only whether energy sustains loops.
2. **R and P differ little when breakdown is linear in form level, and can differ in either direction when it is not.** In the
   idealised version (Poisson influx, continuous time, no ceiling) each cell is an infinite-server queue whose departure process is
   Poisson, so moving a release to another site cannot change what the loops see. The model departs from that (ticks, a ceiling, a
   fixed influx per tick, and the rule that P never releases at its own event's site), so equality is approximate, and R and P can
   differ only through clustering that the permutation destroys: events that repeat at one site (a steep law) or spread to neighbours
   (a cascade). P keeps every site's total and every time, so the first version's P2 tested the pairing of a release with its
   breakdown, not the place (which is why S was redefined). `contrasts` over the six sweeps: 123 usable R-minus-P contrasts (mean loops
   and uptake per setting), 13 beyond two standard errors where the t distribution gives about 10.8. Mean |z| is close to or below
   chance in the linear-law sweeps (A 0.86 against 0.95 expected, E 0.87 against 0.82, B 0.97 against 0.95, D 0.68 against 0.90) and
   above it in the two sweeps that vary the law (C 1.19 against 0.86, F 1.11 against 0.82), which is the direction the argument
   predicts. The contrasts beyond two have both signs. Sweep F (32 seeds): steep law, no cascade, R ahead (21 against 15 alive at the
   end; mean loops +2.5, z +2.2); steep law with cascade, P ahead (uptake −10,068, z −2.3). Sweep C: the steepest law with the
   strongest cascade, P ahead (loops z −2.6, uptake z −2.3). Mean lifetime of R lies above that of P in 13 settings and below it in 20
   (39 equal; sign test two-sided p about 0.3). The sweeps share seeds and the settings were chosen after looking at the earlier
   sweeps, so these are leads for a fixed-setting test on new seeds.
3. **Without births, viable runs are static.** In sweep A, 260 of 450 runs survive; reachable states (coarse-graining A) has median 1.00
   and maximum 2.79 among them, 143 still hold their full starting population, and none reaches the proposed τ. With births all four
   classes occur (sweep E, A, τ = 6.47, δ = 0.57): at n_in 1, ambient 20, R has 6 positive, 2 capture, 5 marginal and 19 extinct of 32;
   at n_in 3, ambient 24, R has 0, 24, 8 and 0, and N has 1, 10, 8 and 13.
4. **"Viable but fragile" at the settings tried is a slow decline, not a plateau.** Survival curves to 24,000 ticks (16 seeds; alive
   at 1.5k, 3k, 6k, 9k, 12k, 18k, 24k):

   | Setting | R | N | P |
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
   as capture. (This is why decision 4 replaced it.)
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
   (3.8%) and planted couplings of 0.1, 0.2 and 0.4 in 74, 100 and 100 of 100. G5 as decided (at least 28 of 32 planted flagged, at
   most 4 of 32 noise flagged) was proposed from these: a correct measure exceeds 4 in 1.7% of valid runs, and a limit of 3 would be
   exceeded by a correct measure in 6.4%.
7. **Cost.** About 1.2 core-seconds per arm-run at 6,000 ticks (384 runs in 113 s on four workers); about 13 s for a whole seed (three
   arms, about 37 loops, births) at 24,000.
8. **The removal test is trivially passed by construction here.** Capture is passive, so cutting it must lower persistence and cutting
   an unrelated channel cannot. The test becomes informative only when loops have something to choose, which is the second-loop stage.

## What the operator needs to confirm before a registration is drafted

1. **The viability index as the reading of "viability based"** (decision 4): the four perturbations and their strength, h = 1,000, four
   replicates, persistence as a loop alive at T, and its limits above. If a different operationalisation is wanted (for example a
   size-matched occupancy measure; the strengths are now SR-3's doses, at which half the replicates fail), only `viability_index` and
   the forks' strengths change.
2. **How τ_v is set**: the 90th percentile of the surviving N runs, available only when at least 20 such runs exist, or another rule.
3. **The horizon.** The restricted mean lifetime depends on T. At the frozen setting a share of R runs is alive at T = 6,000 (see the
   development run), and a longer horizon would lower it.
4. **The forms of the geography and the cascade, and SR-1's grids and thresholds**, which were mine and declared before any arm ran.
5. **The correction to SR-1's tie-break** (above): the choice is the one the rule states, not the one the first run printed.
6. **R − P as a third primary contrast** (decided, built): the correction is Holm's over three, which is the note's own correction
   taken over three. R − S mixes the flow's origin with the place it arrives, and R − P is the contrast that separates them. It is
   null on these seeds (+2.4 ticks, p = 0.99) and null on 100 fresh seeds in the second version's geography control (−6), so what
   R has over S here is the place, not the pairing.
7. **A second setting for P1** (decided, built): SR-2 chose ambient 24 on arm N alone. P1 is informative there (R longer in all 77
   non-tied seeds, adjusted p = 1.5×10⁻⁵). The cost is a second registered run, and the family spans two settings.
8. **Calibration of the viability battery** (decided, built): SR-3, the dose at which half the replicates fail, at each setting.
9. **Amendment A1 to SR-3 and the starve plateau** (mine; needs your word). As first declared the rule stopped, because no dose of
   starve brings the pooled share of replicates near a half (the stores are no buffer: emptying them leaves 78% alive). I amended it
   after seeing the stop and before any check seed ran at that setting: a kind with no dose in range takes the nearest dose and is
   flagged off target. Alternatives: keep it as it is, drop starve from the index, or replace it with a harsher disturbance (a cut of
   the stores together with a gap in the flow).
10. **The class-mix regime.** The capture-versus-creative claim, in the form decided (a class mix against a heat-arm threshold),
    cannot be read at either setting: at ambient 12 N is dead, at ambient 24 R and S are at the ceiling of the index and the mix is
    supply. An intermediate supply, or common doses at both settings, is untried. If none serves, the claim may not be readable in this
    model without changing the outcome measure.
11. **The reference arms for SR-3** (R and S pooled at the SR-1 setting, N alone at the SR-2 setting) and the pooling of arms. R and S
    respond very differently at the same dose, so "half the replicates fail" is a property of the pool.
12. **The viability contrast is not size-matched.** Equal supply gives R more loops at the fork tick, and at the calibrated strengths
    the scalar index, cull and the undisturbed future go with that count; place (shift) does not. If the profile is to carry a claim,
    a size-matched contrast, or a size-matched variety measure (your first wording of decision 4), has to be declared first.
13. **The decision code for P3.** The note's V1 and V2 were written for two primaries.
14. **Registration** is not started, and nothing here counts toward it.
15. **My reading of the four amendments** (needs your word; the note's amendments table says it in full). Base materialism as entropy:
    σ, the rise of the heat series, and ω = σ over the quanta not yet dissipated. Virulence: the transmission of dissolution, which is the
    cascade, measured by the rise of ω at a fixed influx. Collapse: loss of territory (cull, shift), with creative opportunities read as
    links formed and births per loop-tick, and progress of intelligence read as the accumulation of positive connections (not measured).
    Recurrence: a birth that draws on several loops and differs from all of them. Correct any of these in the note's table and the
    measures follow.
16. **What the retest says** (development seeds, mine to read, yours to judge): transmission speeds the circulation of entropy at an
    unchanged rate of its production (supported), and the loops' lifetimes and their share of the supply did not respond to the speed, by
    either route to it, within the run's power (about 430 to 530 ticks). The engine cannot express the claim that speed matters beyond
    amount, because loops cannot change the substrate. That is what proposal 1 is for.
17. **Proposal 1, loop-mediated dissolution** (not built): a loop raises the breakdown probability at its own cell by λ (default 0, so
    nothing existing changes). It gives the positive feedback of collapse and a path by which speed can matter. The substrate is then
    recomputed per arm from stored draws, and arm P cannot be defined for λ above 0.
18. **Proposal 2, recurrence with difference and several parents** (not built): a heritable trait vector (appetite, sociability,
    patience) with three forms of birth (exact repetition, difference from one parent, difference from several), compared under the
    disturbance battery and without it. It needs an inheritance stream of its own and a measure of the trait's spread. Which traits, and
    whether the costs and benefits should be balanced so that none dominates, is yours to say.
19. **Proposals 3 and 4**: the entropy account in the primary report (a reporting change), and whether intelligence stays open as
    self-prediction or takes the reading above.

## Closure of the line and the prior-art pass (8 December 2026)

**FLOW-1 is closed.** The operator closed the line on 7 and 8 December 2026 (verdicts below). Nothing in this folder is registered,
sealed or evidence for a claim, nothing is running, and no registered run is planned. F3 was proposed and not approved, and H2b was not
run. The code, the tests, the data and every entry above stay as committed, and the list above, "What the operator needs to confirm
before a registration is drafted", closes with the line: no registration is drafted. This section records the verdicts, what the line
found, and the prior-art pass that was run to see whether any claim was left worth testing. Quotations are as sent, with typing slips
corrected.

### The operator's verdicts

- **7 December 2026, on publication, after F3 was proposed:** "Where this leaves publication. Underpowered and underwhelming. There is
  nothing here of any significant note worth pursuing." F3 was not approved and not run.
- **7 December 2026, a new direction.** The operator quoted a line from the continual-learning literature, "you have to periodically
  inject controlled destruction—reinitialization, pruning, or refactoring—just to keep the system capable of adapting", and asked how
  virulent base materialism and Landian acceleration link to it. The answer given is under "The reading offered" below. The operator
  then asked for a prior-art pass (8 December: "Please run that pass").
- **8 December 2026, after the pass:** "I cannot see - at the moment - any original and provocative entry point that has a core of
  Bataille, Land and Deleuze and Guattari theory and would move the field forward." And, closing both lines of work (this one and
  WHEELER-2): "Yes, record both entries and push closed."

### What the line found

Development seeds, in this model, descriptive. The entries above hold the numbers and the limits.

- **The third version's three primaries** (the table in "The three primaries as one family"). R − N (P1) holds at the second setting
  (+909.6 ticks, R longer in all 77 seeds in which the two differ; at the first setting N is extinct and the contrast is trivial). R − S
  (P2) is +389.2 ticks (SE 144.6, p 0.0075, Holm-adjusted 0.0149), which is place. R − P (P3) is +2.4 (p 0.987), so the pairing of a
  release with its own breakdown adds nothing to the place.
- **F1:** loop-mediated dissolution speeds the circulation of entropy and does not buy the loops opportunity (speed without
  opportunity). Lifetime falls with `lam` in R.
- **H1:** exact repetition wins, against one parent and against several. From the middle (H2a) nothing was seen.
- **Part C:** mobility as built is a dominant strategy against these shocks and not a trade-off, and H2b was not run.
- **F2:** flight keeps the assemblage alive and busy (F2.5 supported). The reading "line of flight" was not reached: the conversion of
  the speed into connections is not shown at the declared threshold.
- **Not shown:** anything about creative against captured, and that any contrast holds off the development seeds.

### The reading offered of why the line found what it found

A reading of the results, offered on 7 December and not tested. The cures for plasticity loss in continual learning (continual
backprop, shrink-and-perturb, ReDo, primacy-bias resets, prune-and-regrow) all return part of the system to noise. FLOW-1 had
destruction and flight, but nothing for destruction to repair: nothing in a loop wears out with age or use, so dissolution could only
subtract. Speed without opportunity, and fixed loops dying faster with dissolution, are what that picture predicts for a world with no
wear-out, and a learner that consolidates would be the instrument such a claim needs. On the operator's two terms: virulence, as the
transmission of dissolution along connections, is the opposite design to the contained resets of that literature, whose cybernetic
partner is Ashby's ultrastability (destruction triggered by the system's own essential variables leaving their bounds, not by a clock);
and acceleration, read as the gain of a positive feedback between recoverability and destruction, meets a stability limit (reset
faster than the system recovers and nothing accumulates), which is the old dispute between Land's no-brakes version and Deleuze and
Guattari's art of dosages. Practice in machine learning sides with dosage, which counts against acceleration as unconditional and for
it as a gain tuned to recovery speed. It bears on learners only, and the mapping to Bataille, Land and capital is analogy. The
philosophical references in this paragraph are from memory and unchecked.

### The prior-art pass

Asked for on 8 December 2026 to settle two questions before anything was built: **Q1**, have failure-triggered resets been compared
with clock-triggered ones at matched destruction? **Q2**, has anyone coupled the reset rate to relearning speed? If both are taken
there is nothing to publish; if either is open it is a testable claim with a stability threshold in it. All queries were generic. Nothing
in the repo or the note was touched while it ran.

**Verdict: Q1 is taken, Q2 is open only in a narrow derivative form, and neither clears the operator's bar ("original, innovative and
provocative").**

**Q1: failure-triggered against clock-triggered resets at matched destruction.** The comparison has been made in at least five fields.
In the ML papers read, the adaptive side wins, though papers that introduce an adaptive method tend to report that. Matching the
destruction is the only thin spot, and it is a control, not an idea.

| Source | Setting | Finding | Destruction matched? |
|---|---|---|---|
| Lim et al. 2026 (2603.03796) | test-time adaptation | Adaptive "when and where" reset beats a fixed T=20000 reset (mean 38.32 vs 35.86; CCC-Hard 21.36 vs 17.16). They also report recovery delay after resets: 214 batches for periodic full resets vs 32. | Not as far as I read. Their own threshold sweep found extra false-positive resets helped, so reset count is a live confound. |
| Gerogiannis et al. 2024 (2410.13772); Su et al. 2025 (2506.12389) | non-stationary bandits | Change-detection restarts beat random restarts. Su raises the replacement rate with a Page–Hinkley drift test. | No matched arm in the passages I read. |
| Pyo, Yu, Merkenschlager & Wingreen 2025 (PMID 40794095) | evolutionary hill-climbing | Mutation probability is tied to relative fitness at a fixed mean rate. | Yes. The best sign of the coupling flips with regime. "Weak mutate more" wins when mutations are frequent and rarely beneficial. |
| Eliazar & Reuveni 2020 (2003.14116); Keidar et al. 2024 (2409.14419) | restart physics | Among timer protocols, a sharp (clock) restart matches any other. State-dependent resetting is studied separately. | Theory, abstracts only. My reading is that a failure signal is worth only its information about remaining time. |
| O'Donoghue & Candès 2012 (1204.3982); Li et al. 2024 (2404.03753) | momentum restarts; SAT solvers | Adaptive restart or reset frequency vs fixed. | Adjacent: restarts momentum or search state, not weights. |

Two neighbours point the other way. Chadha 2026 (2609.00874) found learned revision timing never beat the best fixed schedule. Jain &
Vedam 2026 (2610.36544) show a failure monitor's restart gain is capped by the replacement's success probability, and they found no
replicated gain in practice. The likeliest result of a matched-dose run is that the adaptive advantage is mostly dose. Ashby's
ultrastability is the original failure-triggered reset; the index returned only Toutounji & Pasemann 2014 (plasticity that switches on
when output leaves a homeostatic domain), with no clock comparison.

**Q2: reset rate coupled to relearning speed.** No paper was found that closes the loop: reset rate set from measured relearning
time, with a derived collapse threshold, in a network with wear. Every ingredient exists, though.

| Source | What it couples | Distance from Q2 |
|---|---|---|
| Nikishin et al. 2022 (2205.07802) | Says the best reset frequency "should depend on how fast an algorithm can recover"; recommends 3–10 resets per run. | The idea itself, as an untested sentence. |
| Dohare et al. (2306.13812), continual backprop | Units under a maturity threshold can't be replaced (100 in their ImageNet sweep); replacement rate is fixed. | A fixed floor, not a measurement. |
| Besbes, Gur & Zeevi 2014 (1405.3316); Zhao et al. 2021 (2103.05324) | Restart period set by drift budget against relearning cost; batch size scales as (T/V)^(2/3). | Closest theory, in bandits. |
| Ma et al. 2023 (2310.07418) | Replay ratio raised once critic plasticity stops recovering. | Couples the wear side, not the repair side. |
| Jain & Vedam 2026 | Restart gain ≤ (1−q)p, positive only above a threshold on p. | A one-shot restart threshold, not a rate. |
| Error threshold (Ochoa 2006, for GAs; Baake & Gabriel review) | Destruction rate beyond which structures are "destroyed more frequently than selection can reproduce them". | The threshold concept itself, roughly 50 years old. |
| Skriloff 2026 (2608.23889) | Optimal period × learning rate ∝ task disagreement^−1.18. | Same dimensionless form, for task switching rather than resets. |

Reset cascades (a reset's dip re-triggering the reset) show up three ways. One is a "cooldown" in an anti-jamming paper (PMC13469470).
Another is refractory-period resetting physics (Evans & Majumdar 2018). The third is Baer's 2008 "upwardly spiraling mutation rate".
Nothing was found that treats it as a stability threshold for learned-network resets.

**How far to trust "not found".**

- **Search effort:** about 25 searches in the Firecrawl paper index (arXiv, PubMed/PMC, bioRxiv; current to early December 2026), one
  citation-graph query, one web query and one page scrape. All queries were generic.
- **Reading depth:** ten papers were read as retrieved passages, not whole papers (Lim et al.; Pyo et al.; Farias and Jozefiak,
  2410.20098; Ma et al.; Dohare et al.; Su et al.; Nikishin et al.; Besbes et al.; Gerogiannis et al.; Jain and Vedam). The rest are
  abstract-level.
- **Wang et al. (2412.20034):** it would have been a fourth direct Q1 hit, but only the abstract was seen and arXiv shows that
  version as withdrawn, so it was not counted.
- **Access:** arXiv was not reachable from the container (the egress proxy refused it), so reading depth was limited to what the
  index returned. Semantic search misses things, so "not found" is weaker than "absent".
- **From memory, not checked in the index:** Ashby's and Di Paolo's ultrastability beyond Toutounji & Pasemann 2014, Luby, Sinclair
  and Zuckerman 1993, D'Oro et al. 2023, and Eigen 1971 (seen only through reviews). Every philosophical citation is from memory.

**Not searched.** Destruction triggered by a surplus (idle capacity, saturated loss), rather than by failure or the clock. In the
papers read, destruction is clocked or triggered by failure, and the near exceptions choose which unit goes by a utility or activity
score (continual backprop, ReDo). Surplus-triggered destruction may therefore collapse into them as a mechanism. Nothing on it is built
or planned.

**Against the operator's bar.** What is left is a transplant: the error threshold and loop-gain stability applied to resets in a
learner with wear, plus a matched-dose control. The only form with a sting is negative: failure-triggered resets' advantage is a dose
effect, and above a loop-gain threshold they do worse. By the standard set earlier in the line ("honest, but not yet provocative"),
it was not carried forward. On the philosophy side, one web query found nobody linking accelerationism or deterritorialisation to
plasticity loss or resets: a gap in the literature, not a testable claim. Bataille, Land and Deleuze and Guattari would add a
description of the clocked and failure-triggered mechanisms, not a new mechanism, and FLOW-1 found none.

**Status: closed on 8 December 2026.** No further runs, no registration, no submission. Development seeds only; nothing here is sealed.

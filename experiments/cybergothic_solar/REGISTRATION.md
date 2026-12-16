# SOLAR-1: solar influx and the critical band in the CyberGothic digit-string ecology

**Status: SEALED.** The seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, which pins the SHA-256 of every frozen file. As with the December CyberGothic follow-ups, the record is a public GitHub commit and not an RFC 3161 timestamp. The confirmatory cohort had not been run when this was sealed.

## 1. Question

In the paper's own digit-string ecology, where surplus energy is reinvested into capacity (fission and a faster clock) and overheated hosts melt down,
(Q1) is there a sharp transition in the supply of solar energy between extinction and persistence, and does the wiring of the furnace move it?
(Q2) Is novelty highest in the transition band, or does it rise monotonically with influx?

## 2. What is frozen

* **Engine:** `engine/legacy_engine.py` SHA-256 `2472c39ff63fa3aee…` and `engine/topology.py` SHA-256 `979a844ee79d0a82e…` (full values in `PILOT_DISCLOSURE.md`), canonical topology, unchanged.
* **Harness:** `solar_world.py` and `graph_control.py` as committed in `ccd1b965` (the pilot commit). With S = 1 and g = 0.15 the harness reproduces the archived engine (`regress.py`).
* **Operationalisations (owner's decision):** S multiplies the per-action intake cap (native 0.34) and the per-action renewal cap (native 0.30) and nothing else.
  **g is fixed at the native 0.15 and is not a factor.** No surplus-to-mutation rule is added. Any such arm is a separate, later, exploratory experiment.
* **Added at registration (SHA-256 recorded in the seal):** `confirm.py` (runner), `analyse.py` (analysis), `replay_check.py` (replay audit), this file.

## 3. Design

* **Arms (graph):** canonical Numogram (Warp closed); random closed (8,192 degree-preserving swaps, Warp kept closed); random open (the same graph plus exactly one Warp exit).
  The generator seed for the random graphs is the world seed, as in the pilot.
* **Solar influx S:** 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.5, 3.0 (15 values).
* **Seeds:** 96 confirmatory seeds 186000001 to 186000096, **the same seeds at every S and in every arm** (paired by seed). One world per (arm, S, seed): 4,320 worlds.
* **World:** 36 founders, native configuration, **population cap 1,500** (primary), model-time horizon 300, genome sampling every 5 time units.
* **Disclosed non-confirmatory seeds, excluded:** pilot seeds 1000 to 1007, 5000 to 5011, 7000 to 7007, 8000 to 8011; development seeds 186099901 to 186099940
  (8 seeds on S in 0.5 to 3.0, 32 seeds on the full grid; outputs in `dev_results/`).
  **The development runs showed the direction of the answer** (open transition below closed; novelty per birth rising across the grid). This registration is not blind to them.
* The 96 confirmatory seeds were not run before this registration.

## 4. Measures

* **Survived:** at least one living agent at t = 300.
* **Persisting innovation:** a genome string whose first sampled appearance in a living agent is in (100, 250] and that is carried by a living agent at t = 300.
  (Genome strings are sampled every 5 time units from t = 5; a string already present at t <= 100 is not an innovation.)
* **Births in window:** birth events with 100 < t <= 250 (the offset for the novelty rate).
* **nu (primary), persisting innovations per birth:** over surviving worlds in a cell, sum of persisting innovations divided by sum of births in the window.
  This is the intercept of a Poisson count model with a log(births) offset, with cluster-robust (seed-cluster bootstrap) uncertainty instead of a raw per-world ratio.
  **nu per living agent (secondary):** the same sum of persisting innovations divided by the sum of living agents at t = 300.
  Both are conditional on survival; an unconditional version (extinct worlds counted with zero innovations) is reported as a secondary.
* **S50:** the S at which survival crosses 0.5, from an increasing isotonic (PAVA) fit of survival over the 15 grid values (equal weights), with linear interpolation.
  If the curve is at or above 0.5 at S = 0.8, or never reaches it, S50 is reported as censored by the grid. **S10 and S90** are defined the same way at 0.1 and 0.9; **width** = S90 minus S10.
* **Band:** the grid values at which the isotonic survival lies in [0.10, 0.90].
* **Cap-hit diagnostic:** a world hits the cap if any attempted birth was refused for the population cap at any time. **A cell is censored if at least 25% of its worlds hit the cap.**
  Censored cells are excluded from the band claim (never used as S_top) and listed in the report.

## 5. Registered claims and rules

All tests are two-sided, with 20,000 bootstrap resamples of seeds (resampled jointly across arms for the S50 contrasts), percentile 95% intervals, and a **Holm step-down at familywise 0.05 over the five claims below.**
Resampling uses a numpy generator seeded from the SHA-256 of a fixed label (`analyse.py`).

* **C1.** S50(random closed) minus S50(random open). Claim: the Warp exit lowers the influx needed for persistence (difference above zero).
* **C2.** S50(canonical) minus S50(random closed). Registered as a difference test. A non-rejection is inconclusive and not equivalence.
* **P_canonical, P_closed, P_open (Q2, split-sample).** Seeds 186000001 to 186000048 are the *selection* half, 186000049 to 186000096 the *estimation* half.
  In the selection half, S* is the in-band grid value with the largest nu among cells with at least 5 surviving worlds. In the estimation half the contrast is
  D = nu(S*) minus nu(S_top), where S_top is the highest uncensored grid value above the band (isotonic survival > 0.90).
  D > 0 supported means **band-peaked** (novelty is higher in the band than above it). D < 0 supported means **monotone or plateau** (novelty is higher above the band).
  Neither supported is inconclusive. If no in-band cell has 5 survivors in the selection half, or no uncensored cell lies above the band, the arm's P claim is reported as not evaluable and the Holm family shrinks accordingly.

## 6. Secondary and exploratory analyses (not confirmatory)

* The same split-sample contrast for nu per living agent, and the unconditional nu, for each arm.
* Survival curves, S10 to S90 width, the coefficient of variation of living size across seeds by S (a susceptibility curve), and the S at which it is largest.
* Meltdown share of deaths by S and arm.
* **Cap sensitivity at 180:** the same grid and seeds run with `--cap 180`, analysed with the same script, reported as a secondary and a comparability check to the paper.
  Cells that hit the cap are censored by the same rule, so the 180 analysis will be censored at most S above the transition.
* The g effect is not tested here. A powered factorial in g, or an arm with a surplus-to-mutation rule, would be a separate registration.

## 7. Audits

* **Replay audit:** `replay_check.py` re-runs 48 cells chosen by a fixed rule and requires byte-identical records.
* The harness regression (`regress.py`) is re-run at seal time and again after the cohort.
* The raw results file is hashed (SHA-256) in the report. The reduced data and the analysis script are public in this directory.

## 8. Limits, stated now

* **Persisting innovation depends on survival for 50 time units**, so it is mechanically near zero where worlds barely persist. A rise of nu with S therefore partly reflects the survivability of new strings.
  The first-seen rule counts any new string (including a child's half-genome and a point mutant) and is not a measure of adaptive novelty.
* Lempel-Ziv complexity and twin-divergence (Lyapunov-style) measures were tried in the pilot and are not used (see `PILOT_DISCLOSURE.md`). This study does not test a critical-dynamics claim in the physical sense;
  "critical band" means the S range over which survival crosses from near 0 to near 1.
* S operationalises energy supply. It is not the hypothesis that surplus directly raises mutation.
* Horizon 300 and cap 1,500 are the only values tested. Runs near the cap, or whose transition moves with horizon, are outside the claim.
* One engine, one grid, one set of random graphs per seed. Seeds are shared across arms, so arm contrasts are paired, not independent replications.
* The cohort is run by the same analyst, on the same code, so replay is reproducibility and not independence.

## 9. Possible readings

* C1 supported: closing the furnace raises the influx a population needs; with C2 inconclusive the canonical wiring is not shown to differ from a random closed one.
* P claims with D < 0: novelty per birth is highest above the band and the critical-band reading of novelty is not supported in this model. D > 0 would support it for that arm.

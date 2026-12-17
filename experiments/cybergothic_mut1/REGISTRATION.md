# MUT-1: surplus-driven mutation, capacity, heat and novelty in the CyberGothic digit-string ecology

**Status: SEALED.** The seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, which pins the SHA-256 of every frozen file. As with SOLAR-1, the record is a public GitHub commit and not an RFC 3161 timestamp.
The confirmatory cohort had not been run when this was sealed.

## 0. This is a model extension

The archived engine has no rule in which a host's energy surplus affects its mutation. **MUT-1 adds one** (section 2). Every claim below is about the **extended** model. A result here is not a result about the archived engine,
and "mutation-born" means "born of the surplus-driven mutation rule added here". The archived engine is recovered exactly at base = 1, K = 0 (the regression gate).

## 1. Question

The price of generativity: in an ecology where surplus energy is reinvested into capacity (fission, a faster clock), **do capacity, heat deaths and persisting behavioural novelty come from surplus-driven mutation, and does this depend on where the mutation is applied or only on how much there is?**

* **Q1 (dose).** At the two S50 points, compared with the sterile baseline (no mutation at all), does surplus-driven mutation raise (A) behavioural novelty per birth, (B) meltdown deaths per birth, (E) births per world?
* **Q2 (allocation).** At equal mutation *volume*, does applying the mutation to hosts in proportion to their energy surplus differ from applying it at a constant rate to every host: (C) novelty, (D) meltdowns, (F) births?

## 2. The rule and what is frozen

After each action both mutation probabilities of the archived engine (genome mutation 0.12 in the Warp furnace and 0.035 elsewhere; opcode-matrix rewrite 0.025) are multiplied by
`f = base + K * max(0, energy - 4) / 4`, capped at probability 1. `base = 1, K = 0` is the archived engine. `base = 0` makes all mutation surplus-driven (K = 0 then means no genome or opcode mutation from these two sources).
`base = c, K = 0` is a constant rate of c times the native rate for every host (the volume-matched control).

* **Engine:** `../cybergothic_solar/engine/legacy_engine.py` SHA-256 `2472c39ff63fa3aee…` and `topology.py` SHA-256 `979a844ee79d0a82e…` (full values in the seal file), canonical topology, unchanged.
* **Harnesses, imported unchanged:** `../cybergothic_solar/solar_world.py`, `graph_control.py` (as in `ccd1b965`) and `confirm.py` (as sealed in SOLAR-1); `../cybergothic_mutation/mut_world.py` (as in `4386b6e9`).
* **Added at registration (SHA-256 recorded in the seal):** `tri_world.py` (read-only instrumentation), `mut1_run.py` (runner), `make_jobs.py` (the grid), `analyse_mut1.py` (analysis), `regress_mut1.py` (gate), `replay_mut1.py` (replay audit), `run_cohort.sh`, this file.
* **Fixed settings:** g = 0.15 (native), population cap 1,500, 36 founders, model-time horizon 300, S as in the grid below.

## 3. Design

* **Gate (hard, before any confirmatory run):** `regress_mut1.py` must print `GATE PASS`: `TriWorld` with base = 1, K = 0 reproduces the archived engine on seeds 1 to 3 (counters, actions, clock, every living agent's genome, energy and zone, and the opcode matrix), and base = 0, K = 0 differs. It is re-run after the cohort. If it fails at either time, no claim is reported.
* **Arms (graph):** canonical Numogram (Warp closed), random closed (degree-preserving swaps, Warp closed), random open (random closed plus exactly one Warp exit); graph seed = world seed, as in SOLAR-1.
* **Solar influx S:** closed arms (canonical and random closed) {1.0, 1.1, 1.2, 1.3, 1.4, 1.6, 2.0}; open arm {1.0, 1.3, 1.6}. (S = 0.8 and 3.0 are not run.)
* **Surplus-driven arms (base = 0):** K in {0, 0.1, 0.3, 1, 3} in every (arm, S) cell. K = 0 is the sterile baseline, pre-specified. **The primary manipulation is base = 0.**
* **Native reference (base = 1, K = 0):** every (arm, S) cell, for context.
* **Volume-matched constant-rate controls (base = c, K = 0)** at the two S50 points, P_c = (canonical, S = 1.2) and P_o = (random open, S = 1.0) (the grid points nearest the SOLAR-1 S50 of 1.22 and 0.92),
  for three K values, with c frozen from development seeds so that the constant arm's per-action volume of gated mutation events (background or furnace genome mutations plus opcode rewrites) matches the base = 0 arm's:

  | Point | K = 0.3 | K = 1 | K = 3 |
  |---|---|---|---|
  | P_c | c = 0.24 | c = 0.49 | c = 0.85 |
  | P_o | c = 0.07 | c = 0.20 | c = 0.46 |

  (K = 0.3 is on the steep rise of the pilot's birth curve, K = 1 to 3 at its plateau.) The match is S-specific: it is made at these two points only.
* **Seeds:** 128 confirmatory seeds `187000001` to `187000128`, the same seeds in every cell. 108 cells (17 native, 85 surplus-driven, 6 matched), **13,824 worlds**, one world per cell and seed.
* **Disclosed non-confirmatory seeds, excluded:** mutation pilot seeds 9000 to 9011, 9100 to 9107, 9200 to 9207, 9300 to 9307; SOLAR-1 seeds 1000 to 1007, 5000 to 5011, 7000 to 7007, 8000 to 8011, 186000001 to 186000096, 186099901 to 186099940; MUT-1 development seeds 186199901 to 186199996 (`DEV_DISCLOSURE.md`).
  **The development runs showed the direction of the dose answers (A, B, E); this registration is not blind to them.** The pilot's K ranges are not confirmatory.
* The 128 confirmatory seeds were not run before this registration.

## 4. Measures

* **Post-founding births:** the engine's birth counter minus the 36 founders.
* **Executed opcode trigram:** three consecutive opcodes executed by the same agent (10^3 = 1,000 possible). An agent's first two executions form no trigram. A child starts a new sequence.
* **Novelty per birth, nu (primary):** the number of *new distinct* trigrams first seen in the world between post-founding births 25 and 50, divided by 25. For a cell, the sum of these counts over the worlds that reach 50 post-founding births, divided by 25 times the number of such worlds
  (the estimate of a Poisson count model with a births offset, with seed-cluster bootstrap uncertainty in place of a raw per-world ratio).
  **Guards:** a cell's novelty is not evaluable if fewer than 20 worlds reach the window; and it is **censored** if the mean observed fraction of the 1,000-trigram vocabulary at post-founding birth 50 exceeds 0.9. The fraction is reported for every cell.
  The window (25, 50] and the guard were chosen on development seeds (`DEV_DISCLOSURE.md`).
* **Meltdowns per birth:** meltdown deaths over the whole run divided by post-founding births (ratio of sums over worlds).
* **Births per world (capacity):** post-founding births over the whole run, mean over worlds, extinct worlds included.
* **Cap diagnostic (corrected, population-based):** a world is near the cap if 95% of the cap (1,425 agents) was living at some sampling tick (every 5 time units). **A cell is censored if at least 25% of its worlds are near the cap.** A claim that involves a censored cell is not evaluable.
* **Volume per action:** f-gated mutation events divided by actions. A volume match is accepted at (point, K) if the constant arm's volume over the surplus-driven arm's lies in [0.8, 1.25].

## 5. Registered claims and rules

Two-sided tests; 20,000 seed-cluster bootstrap resamples (seeds resampled jointly across the cells in a claim, numpy generator seeded from the SHA-256 of a fixed label); percentile 95% intervals; p-value
`min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`; a **Holm step-down at familywise 0.05 over the claims that are evaluable** (the family shrinks when claims are not evaluable, as in SOLAR-1).
Each claim is made at P_c and at P_o (up to 12 claims).

* **A_p.** nu(K = 1, base = 0) minus nu(K = 0, base = 0). **B_p.** meltdowns per birth, K = 1 minus K = 0. **E_p.** births per world, K = 1 minus K = 0.
* **C_p.** nu(surplus-driven, K) minus nu(constant c_K), mean over the K in {0.3, 1, 3} whose volume match is accepted. **D_p.** the same for meltdowns per birth. **F_p.** the same for births per world.
  If no K is matched, C, D and F are not evaluable at that point.
* **Reading.** A, B and E positive and supported at a point: novelty, heat deaths and capacity there come from the surplus-driven mutation rule, **in the extended model**. C, D or F supported: the allocation of mutation to hosts in proportion to surplus matters beyond its volume (sign reported);
  not supported is inconclusive and not equivalence. A reach, saturation or cap guard failure makes the claim not evaluable, and says so.
* A and C use only worlds that reach the window; because the sterile baseline reaches it less often, the K = 0 estimate is from its most productive worlds and the contrast is conservative. The reach fraction is reported.

## 6. Secondary and descriptive analyses (not confirmatory)

* All 108 cells (`analysis.json`): survival at t = 300, post-founding births, reach fraction, nu in (25, 50] and (50, 100], meltdowns per birth and share of deaths, gated volume per action, near-cap fraction, vocabulary fraction.
* **Structural secondary:** the Jensen-Shannon divergence (base 2) between the opcode histogram of the 45-entry matrix at post-founding birth 100 and the founding matrix. It is labelled structural: it counts matrix drift and not behaviour.
* **Persisting genome strings** per birth in the window (100, 250], as in SOLAR-1: **descriptive only, with its noise stated** (the pilot found no peak in K and large between-seed variance).
* The K curve at every S and arm (the K = 0 point is the sterile baseline), and the S at which survival crosses one half for each K where the grid spans it.
* **Not tested:** an error catastrophe at large K (the pilot found none up to K = 100), g (held at 0.15), a rule in which surplus raises S or rewires the graph, and any critical-point statistic.

## 7. Audits

* **Replay audit:** `replay_mut1.py` re-runs 48 worlds chosen by a fixed rule and requires identical records.
* The gate (`regress_mut1.py`) runs before and after the cohort (`run_cohort.sh`).
* The raw results file is hashed (SHA-256) in the report. Reduced data and scripts are public in this directory.

## 8. Limits, stated now

* **The rule is an addition to the model.** Nothing here tests the archived engine, and nothing says that real surplus drives real mutation.
* Mutation volume at K up to 3 is *below* the native rate at the S50 points (development calibration), so the dose claims compare a sterile world with a world that is still less mutable than the native one; the native reference is descriptive.
* Novelty is a count of new executed opcode trigrams. It saturates (1,000 possible), is not adaptive novelty, and depends on how many hosts execute what; the guard and the window handle saturation and not meaning.
* One horizon (300), one cap (1,500), two S50 points, two arms in the claims; seeds are shared across cells, so contrasts are paired.
* The volume match is on the gated-event count only. The constant and surplus-driven arms differ in who mutates, and therefore in which hosts' lines are affected; that difference is the thing C, D and F test, and it also changes survival and the number of actions.
* The same analyst ran the development runs and runs the cohort, on the same code, so replay is reproducibility and not independence.

## 9. Possible readings

* A, B and E supported with C, D and F not: the price of generativity is paid in volume, not in allocation.
* C, D or F supported: the hosts that mutate matter; surplus-driven mutation is a different thing from background mutation of the same size.
* A supported with B not: novelty without more combustion at that point. B supported with A not: heat without novelty.

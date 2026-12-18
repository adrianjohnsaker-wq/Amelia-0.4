# PLACEBO-1: is the SOLAR-1 Warp-exit effect the exit, or the swap?

**Status: DRAFT, NOT SEALED; superseded by SOLAR-2 (see SUPERSEDED.md).** When sealed, the seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, which pins the SHA-256 of every frozen file.
As with the other CyberGothic records the record is a public GitHub commit, not an RFC 3161 timestamp. The cohort has not been run.

## 1. Question

SOLAR-1 found that adding exactly one Warp exit to a random closed furnace, by one degree-preserving two-gate swap, lowers the influx needed for persistence
(S50 1.20 closed, 0.92 open; C1 = +0.276 [0.236, 0.316]). The closed arm had no control for the swap itself: the open graph differs from the closed graph by
two gates, the closed graph differs from nothing. **Is the drop due to the exit, or to making any two-gate swap on top of the closed graph?**

## 2. What is frozen

* The SOLAR-1 harness, imported unchanged from `../cybergothic_solar/` at its sealed state (`solar_world.py`, `graph_control.py`, `confirm.py`, `analyse.py`, `engine/`; hashes in that wing's `SEALED_REGISTRATION_SHA.txt`).
* `solar1_cap1500.json.xz` from SOLAR-1, which supplies the closed and open arms (SHA-256 pinned in the seal). No closed or open world is re-run in the cohort. A regression gate re-runs 24 of them and requires byte-identical records.
* Added here (SHA-256 recorded in the seal): `placebo_graph.py`, `placebo_run.py`, `regress_placebo.py`, `replay_placebo.py`, `analyse_placebo.py`, `run_cohort.sh`, this file.
* g = 0.15 (native), horizon 300, 36 founders, population cap 1,500, genome sampling and all measures exactly as SOLAR-1. The line of flight is off, as in SOLAR-1.

## 3. Design

Two placebo arms, each the SOLAR-1 closed graph for the same seed plus **one** legal degree-preserving two-gate swap that leaves the Warp {3, 6} **closed** (no gate from 3 or 6 to another zone). The swap is drawn uniformly from the legal candidates with a SHA-256-derived generator (label `warp-placebo-<kind>-swap-v1`, seed = world seed).

* **placebo_outside:** two non-loop gates (c,d), (e,f) whose sources are outside the Warp are replaced by (c,f), (e,d). No Warp-sourced and no Warp-targeted gate is touched in a way that opens the Warp. (256-graph audit: 66 to 82 legal candidates.)
* **placebo_entrance:** one gate entering the Warp (x,b) and an outside-to-outside gate (c,d) are replaced by (x,d), (c,b). The Warp keeps its number of entrances, and its inputs are re-sourced as the opening swap re-sources them, but it has no exit. (15 to 38 candidates.)

Both preserve every zone's in- and out-degree and the loop set (`GC.validate` with zero exits). The open arm of SOLAR-1 is a swap of the same kind that also produces one Warp exit.

* **Grid:** S = 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6 (the transition region; 9 values). S50 for all four arms is computed on this grid by the SOLAR-1 procedure (isotonic fit, linear interpolation).
  On this grid the sealed SOLAR-1 data give S50 closed 1.20 and open 0.92 (same as the 15-value grid; computed before this registration, from public data).
* **Seeds:** the 96 SOLAR-1 seeds 186000001 to 186000096, **the same seeds as the closed and open arms** (paired). 2 arms x 9 S x 96 seeds = 1,728 new worlds.
* **Excluded disclosed seeds:** the SOLAR-1 pilot and development seeds, and 187099901 to 187099912 (the PLACEBO-1 development run, `DEV_DISCLOSURE.md`).
  **The development run showed the direction of the answer** (both placebo arms closer to closed than to open). This registration is not blind to it. The confirmatory data are new worlds on new graphs, but the seeds are SOLAR-1's.

## 4. Registered claims and rules

All intervals: 20,000 bootstrap resamples of seeds, resampled jointly across the four arms, percentile intervals; RNG seeded from the SHA-256 of a fixed label (`analyse_placebo.py`).
**Holm step-down at familywise 0.05 over four p-values**:

* **PC1.** S50(placebo_outside) minus S50(open) > 0: the exit, and not an outside swap, lowers S50. Two-sided bootstrap p.
* **PC2.** S50(placebo_entrance) minus S50(open) > 0: the same against the entrance placebo.
* **PE1.** Equivalence: |S50(closed) minus S50(placebo_outside)| < 0.10 (one grid step). Two one-sided tests; the p-value is the larger of the two bootstrap one-sided p-values.
* **PE2.** The same for placebo_entrance.

The margin 0.10 is chosen before the cohort as one grid step and about a third of the C1 effect (0.276). It is a judgement, not an estimate of a smallest effect of interest.
PC1 and PC2 are supported only if the Holm rule supports them. If PE1 or PE2 is not supported, the placebo swap is *not shown* to leave S50 unchanged; that is inconclusive, not evidence that it shifts S50.
As a check the C1 contrast (closed minus open) is recomputed on the restricted grid; it is not in the Holm family.

## 5. Secondary analyses (not confirmatory)

* Survival curves by arm and S, and survival difference from the closed arm at each S.
* Cap-hit fractions by cell (cap-hit worlds are listed, as in SOLAR-1). If any cell at S <= 1.6 has 25% or more worlds at the cap, it is reported, and S50 is affected only if that cell lies at or below the crossing.

## 6. Audits

* `regress_placebo.py` (before and after the cohort): 12 closed and 12 open SOLAR-1 cells in this grid re-run byte-identical; placebo graphs legal over 256 seeds; placebo graphs differ from the closed graph.
* `replay_placebo.py`: 48 placebo cells re-run byte-identical.
* The raw results file is hashed in the report. Reduced data and analysis are public in this directory.

## 7. Limits, stated now

* One swap on one closed graph per seed. The closed graphs are the output of a finite swap chain from the canonical graph, not a uniform draw (see `graph_control.py`); the placebo draws inherit this.
* The placebo arms test whether *an unrelated two-gate swap* moves S50. They do not rule out that particular gate changes in the open swap matter beyond opening the exit (the entrance placebo addresses part of this).
* One engine, one horizon, one g. Pairing by seed means the arm contrasts are not independent replications.
* Same analyst, same code: replay is reproducibility, not independence.

## 8. Possible readings

* PC1 and PC2 supported, PE1 and PE2 supported: the effect is the exit, and the swap alone does not move S50 by as much as one grid step.
* PC1 and PC2 supported, PE1 or PE2 unsupported: the exit lowers S50 below both placebos, but a placebo swap may itself shift S50 and the closed-arm baseline is not shown to be a clean zero.
* PC1 or PC2 not supported: the SOLAR-1 C1 result cannot be attributed to the exit, and the paper's wiring claim must be withdrawn or restated.

# GAIN-1: does the persistence threshold depend on the feedback gain g?

**Status: DRAFT, NOT SEALED; superseded by SOLAR-2 (see SUPERSEDED.md).** When sealed, the seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, which pins the SHA-256 of every frozen file. As with the other CyberGothic records, the record is a public GitHub commit, not an RFC 3161 timestamp. The cohort has not been run.

## 1. Question

SOLAR-1 fixed the heat-to-clock coupling g at its native 0.15 and reported S50 at that one value. The paper's reading of the cycle (excess feeds its own acceleration) is a statement about g, but g was not varied. Three questions, at g in {0, 0.5, 1.5, 4} against SOLAR-1's 0.15:
(Q1) does the closed-furnace S50 move with g? (Q2) does the Warp-exit effect (closed minus open S50, SOLAR-1's C1) survive at every g? (Q3, secondary) does the open-graph S50 move with g?

## 2. What is frozen

* The SOLAR-1 harness imported unchanged from `../cybergothic_solar/` (hashes in its seal): `solar_world.py` (g is its own parameter, `World.rate = base * (1 + g * heat) / congestion`), `graph_control.py`, `confirm.run_cell`. The only change is the value of g passed to `run_cell`.
* The line of flight is off, as in SOLAR-1; the base engine has no `catastrophe` opcode (see `../cybergothic_conformance/RESULTS.md`). The only heat feedback in this world is the clock rate, so g is the whole of the feedback in this engine. **g > 0.15 is outside the range the paper's ecology uses.**
* Added here (hashes in the seal): `gain_run.py`, `regress_gain.py`, `replay_gain.py`, `analyse_gain.py`, `run_cohort.sh`, this file.

## 3. Design

* **g:** 0, 0.5, 1.5, 4 (new); 0.15 is SOLAR-1's own data (closed and open arms) on the same seeds and grid, with no re-run.
* **Arms:** closed (random closed graph) and open (the same plus one Warp exit), the graphs of SOLAR-1, same generator seeds. The canonical arm is not re-run.
* **S:** 0.8, 0.9, ..., 2.0 (13 values). All measures, cap (1,500), horizon (300), founders (36) and survival definitions as SOLAR-1.
* **Seeds:** the 96 SOLAR-1 seeds 186000001 to 186000096 at every g (paired with the g = 0.15 data). 4 x 2 x 13 x 96 = 9,984 new worlds. Excluded and disclosed: development seeds 190099901 to 190099912.
* S50 by the SOLAR-1 procedure (isotonic fit over the 13-value grid, linear interpolation, flagged `below_grid` or `above_grid` if the curve is at or above 0.5 at 0.8 or never reaches it).

## 4. Registered claims and rules

20,000 bootstrap resamples of seeds, resampled jointly across all (g, arm) cells, RNG seeded from the SHA-256 of `gain-1-v1`. **Holm step-down at 0.05 over eight two-sided p-values:**

* **GA_g (four):** S50_closed(g) minus S50_closed(0.15).
* **GC_g (four):** S50_closed(g) minus S50_open(g); supported only if it is positive.

**Secondary (intervals reported, no multiplicity adjustment):** the change in C1 from 0.15 (C1(g) minus C1(0.15)); S50_open(g) minus S50_open(0.15); survival curves; cap-hit fractions by cell.
If a S50 is censored by the grid it is reported as such and the corresponding contrast is reported with the censoring flag and not interpreted as a point estimate.

## 5. Readings fixed in advance

* GA supported with S50 rising in g: stronger heat-to-clock feedback raises the influx a closed furnace needs, as the mean-field reading of runaway heat predicts. GA supported with S50 falling in g: the feedback helps persistence in this world. Neither: S50 is not shown to depend on g in this range.
* GC supported at every g: the Warp-exit effect does not depend on the feedback gain. GC not supported at some g: the SOLAR-1 C1 result is conditional on g and the paper must say so.
* Nothing here tests whether g could be *evolved* or whether it corresponds to anything outside the model.

## 6. Audits

* `regress_gain.py` (before and after the cohort): 12 closed and 12 open SOLAR-1 cells reproduced byte-for-byte at g = 0.15; g = 0 and g = 4 change trajectories; at g = 0 the clock does not depend on heat.
* `replay_gain.py`: 48 cells re-run byte-identical.
* The raw results file is hashed in the report. Reduced data and analysis are public in this directory.

## 7. Limits, stated now

* g changes the clock only; it is not a general positive-feedback knob. g = 4 makes a heated agent's clock up to 1 + 4 x 5 = 21 times faster (capped at 8), which is outside the native engine's regime and may behave unlike it.
* One engine, one horizon, one cap, 96 seeds. The seed set is shared with SOLAR-1, so the g = 0.15 comparison is paired by seed.
* The closed-arm grid may not reach survival of 0.5 inside 0.8 to 2.0 at some g; the claim is then censored.
* Same analyst, same code: replay is reproducibility, not independence.

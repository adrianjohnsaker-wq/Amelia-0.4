# LOOP-1: does Land's long loop build furnaces? Endogenous capture in the CyberGothic digit-string ecology

**Status: SEALED.** The seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, which pins the SHA-256 of every frozen file. As with SOLAR-1 and MUT-1, the record is a public GitHub commit and not an RFC 3161 timestamp.
The confirmatory cohort had not been run when this was sealed.

## 0. This is a model extension

The archived engine and the engine's feedback gain g are local: g couples a host's heat to its clock speed inside a fixed architecture, and the energy supply S is set from outside.
**LOOP-1 adds a rule in which surplus is reinvested in energy capture** (section 2), which is the part of Land's positive feedback that the registered studies could not test. Every claim is about the **extended** model.
Wiring (surplus adding gates to the graph) is implemented in the harness but switched off here (WIRE = 0); a wiring study would be a separate registration.

## 1. Question

* **Q1 (does spending surplus on capture lower the supply a world needs?)** Compared with the native engine, and compared with spending the same surplus without getting capture back.
* **Q2 (is it the feedback, or only the capture?)** Compared with the same capture trajectory applied from outside, with the same cost paid, does the endogenous loop do anything more?
* **Q3 (does the loop build the furnace?)** Where does the capture accumulate: in the Warp furnace when the Warp is closed, and elsewhere when one exit is open?

## 2. The rule and what is frozen

After each action, a host whose energy exceeds the fission gate (4.0) pays `inv = RHO * (energy - 4)` out of its own energy, with RHO = 0.05, and its zone's capture multiplier rises:
`Sz[z] += LAM * inv * (1 - Sz[z] / 3)`. `Sz` starts at S0 in every zone and multiplies that zone's per-action intake and renewal caps (as S does in SOLAR-1).
* **native:** RHO = 0 (the archived engine at S = S0; reproduced exactly by the gate).
* **expend (expenditure only):** RHO = 0.05, LAM = 0: the surplus is spent and not reinvested.
* **loop:** RHO = 0.05, LAM in {0.01, 0.1}.
* **replay (cost-matched exogenous capture):** for each loop world, the per-zone `Sz(t)` it realised is recorded every time unit; the same seed is re-run with capture set from that schedule by linear interpolation (so capture no longer depends on the replay world's own surplus), **with the same investment cost RHO paid**. loop minus replay isolates the feedback.

* **Engine:** `../cybergothic_solar/engine/legacy_engine.py` SHA-256 `2472c39ff63fa3aee…` and `topology.py` `979a844ee79d0a82e…`, unchanged. **Harnesses imported unchanged:** `../cybergothic_solar/solar_world.py`, `graph_control.py`, `confirm.py`, and (for PAVA, the crossing rule and Holm) `analyse.py`.
* **Added at registration (SHA-256 recorded in the seal):** `loop_world.py`, `loop1_run.py`, `analyse_loop1.py`, `regress_loop.py`, `replay_loop1.py`, `run_cohort.sh`, this file.
* **Fixed:** g = 0.15 (native), population cap 1,500, 36 founders, horizon 300, RHO = 0.05, WIRE = 0.

## 3. Design

* **Gate (hard, before any confirmatory run, and again after it):** `regress_loop.py` must print `GATE PASS`: with RHO = 0 the loop world reproduces the SOLAR-1 harness exactly on seeds 1 to 3 at S = 1 and 1.5 (counters, actions, clock, agents, matrix and graph), even with capture and wiring switched on but unfunded;
  RHO > 0 differs; a replay with RHO = 0 and a constant schedule S equals SolarWorld(S) exactly; a replay that pays the cost differs. If it fails, no claim is reported.
* **Arms:** canonical Numogram (Warp closed) and random graph with exactly one Warp exit (graph seed = world seed, as in SOLAR-1).
* **S0:** 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6.
* **Cells per (arm, S0):** native, expend, loop at LAM = 0.01, loop at LAM = 0.1, and their two replays: six cells. Two arms x twelve S0 x six cells x 96 seeds = **13,824 worlds**, the same seeds everywhere.
* **Seeds:** 96 confirmatory seeds `188000001` to `188000096`. **Excluded:** every seed excluded in SOLAR-1 and MUT-1, the long-loop pilot seeds 186299901 to 186299924 and the LOOP-1 development seeds 186399901 to 186399924 (`DEV_DISCLOSURE_LOOP1.md`).
  **The development runs showed the direction of several answers (strong loop lowers S50; replay close to loop; Warp share high when closed); this registration is not blind to them.**
* The 96 confirmatory seeds were not run before this registration.

## 4. Measures

* **Survived:** at least one living agent at t = 300.
* **S50:** the S0 at which survival crosses one half, from an increasing isotonic (PAVA) fit over the 12 grid values with linear interpolation (SOLAR-1's functions). If the fit is already at or above 0.5 at S0 = 0.3, or never reaches it, S50 is **censored by the grid**, and a claim that uses it is not evaluable.
* **Warp share of capture:** for a loop world, with M_z = max(0, Sz[z] - S0) at the end of the run, (M_3 + M_6) / sum of M_z if the sum is at least 0.05, else undefined. The two Warp zones would hold 0.2 if capture were spread evenly over ten zones. **Pooled** over all S0 cells at LAM = 0.1 and over the worlds that persisted.
* **Cap diagnostic (corrected, population-based):** a world is near the cap if 95% of the cap (1,425) was living at some sampling tick; a cell is censored if at least 25% of its worlds are near the cap; a claim that uses a censored cell is not evaluable.
* **Meltdown share of deaths**, **births**, **peak population**: descriptive.

## 5. Registered claims and rules

Two-sided; 20,000 seed-cluster bootstrap resamples (seeds resampled jointly across the cells in a claim; numpy generator seeded from the SHA-256 of a fixed label); percentile 95% intervals; p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`;
a **Holm step-down at familywise 0.05 over the evaluable claims** (the family shrinks if claims are not evaluable). Twelve claims:

* **X_arm** (2): S50(expend) minus S50(native). Spending surplus without return raises the supply needed (difference above zero), in the canonical and in the open arm.
* **L_arm_LAM** (4): S50(native) minus S50(loop). The loop lowers the supply needed (difference above zero), for each arm and each LAM.
* **F_arm_LAM** (4): S50(replay) minus S50(loop). The endogenous loop beats the same capture applied from outside at the same cost (difference above zero). Not supported is inconclusive and **not equivalence**.
* **W_uniform:** canonical Warp share of capture (loop, LAM = 0.1) minus 0.2. **W_closed_open:** canonical minus open Warp share of capture (loop, LAM = 0.1). The loop builds the furnace where the Warp is closed (differences above zero).
* **Reading.** X supported: unreinvested spending of surplus is a cost. L supported: reinvestment lowers the supply needed. F supported: the feedback form adds to the capture. W supported: the loop builds the furnace where it is closed, and not where an exit is open.
  If the loop is supported in L and not in F, the loop works through the level of capture and the feedback form is not shown to matter.

## 6. Secondary and descriptive analyses (not confirmatory)

* All 144 cells (`analysis.json`): survival by S0, births, meltdown share of deaths, near-cap fraction, Warp share.
* S50 for every arm and kind, including the censored ones (as bounds).
* The non-monotone survival of the strong loop at low S0 (ignition-limited persistence), reported as a plateau and not tested.
* **Not tested:** wiring (WIRE), other values of RHO, a saturation ceiling other than 3, decay of capture, and any critical-point statistic.

## 7. Audits

* **Replay audit:** `replay_loop1.py` re-runs 48 rows chosen by a fixed rule (including replay rows, which re-run the loop world and the replay) and requires identical records. The gate runs before and after the cohort (`run_cohort.sh`).
* The raw results file is hashed (SHA-256) in the report.

## 8. Limits, stated now

* One rule among many: saturating capture, no decay, zone-level capture, one cost fraction. The constants were chosen by looking at development runs.
* The replay is a different sample path of the same seed with the loop's capture schedule recorded at one-time-unit resolution; it matches the capture the loop realised on average and not event by event.
  A loop that is better than its replay would show that feedback with the world's own state matters; a loop that is not better shows no evidence of it at this resolution.
* S0 is the starting capture; the loop's effective supply is higher, so S50 here is a statement about the starting capture needed.
* One horizon (300) and one cap (1,500); seeds are shared across cells, so contrasts are paired. Same analyst and same code: replay is reproducibility, not independence.
* This is not a test of Land's text, of capital, or of any real recursion. It asks whether surplus reinvested into capture, in this model, lowers the supply needed, where the capture goes, and whether the feedback matters beyond the capture.

## 9. Possible readings

* L supported with F not: the long loop works through the level of capture it builds, and not through feedback as such.
* F supported: the endogenous coupling adds something to a matched exogenous schedule.
* W supported with L supported: reinvested surplus builds the furnace where the Warp is closed. W not supported with the exit open fits the exit spreading the capture.

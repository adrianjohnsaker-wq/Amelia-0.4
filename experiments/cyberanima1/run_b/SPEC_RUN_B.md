# CYBERANIMA-1, run 2 (option b): per-action stream, predictor, controls

**Status:** NOT REGISTERED. Written and committed before any run on the test seeds. Any later change is a dated amendment, committed and kept.

## 1. Why this run (what run 1 got wrong)

- Run 1, the feasibility look, scored one modal symbol per interval (`dyad_pilot.py`, Orange line). That discards the within-interval structure the design asks to keep.
- Its positive control validated that feasibility measure, not the measure the design registers.
- The "richer emission" proposed for run 1 (the zone of each acting agent) is the same stream as the pilot's. Identity was checked over 2,000 intervals for both worlds of replicate 0, so this is not a one-line fix.
- The design's registered measure, QUATERMASS v2's predictor (AdaGrad over 4, 8 and 24 tick windows), has no code in any repository or worktree available to this run. Its results (31 of 32, p = 1.9e-9) are unverified (`experiments/MOTOR_GAP_ANALYSIS.md`). Run 2 therefore uses the predictor specified here. It is the **run-2 predictor**, not QUATERMASS v2.
- Run 1's numbers were typed by hand. Run 2 writes every number to JSON, and the notes are generated from that JSON.

## 2. Clock

Both worlds advance on one model-time axis in intervals of 1.0 unit, with deliveries at interval boundaries as in the pilot. Each action is a point (time, zone). For a target action at time t, the partner's past is the partner's actions with time strictly before t. Nothing from the partner's future is read.

## 3. The run-2 predictor

- Target: the zone (0 to 9) of the target's action j.
- Own inputs (31): a bias of 1, and for each window W in (4, 8, 24), the zone frequencies of the target's previous W actions (strictly before j; zeros where there are none).
- Partner inputs (30): the zone frequencies of the partner's previous W actions before t_j, for W in (4, 8, 24).
- Model: multinomial logistic regression trained by AdaGrad (eta = 0.1, eps = 1e-8). Weights start at 0. One pass in time order; each action is scored before it updates the weights (prequential).
- Own-only model: 31 inputs. Joint model: 61 inputs.
- Gain in bits per action: g = mean over actions of (own-only loss − joint loss) / ln 2.

## 4. Surrogates, corrected gain and flag

- Surrogates: 20 circular shifts of the partner's zone sequence, by k_s = round((s+1) · n_partner / 21) actions. Times are kept.
- g_0 is the observed gain and g_s the surrogate gains. The corrected gain is C = g_0 − mean(g_s). The flag is set if g_0 > max(g_s). Null rate 1/21.
- Forward: target = Q, partner = P ("does P's past predict Q's next zone?"). Reverse: target = P, partner = Q.

## 5. Classes (our reading of the design's words, fixed here)

- Forward flagged, reverse not: **attending other** (Q responds to P).
- Reverse flagged, forward not: **us** (P's zones are predicted from Q's past; P echoes Q).
- Both flagged: **mutual**. Neither: **indifferent other**.

## 6. Positive control (synthetic; runs first; gates the engine run)

- Partner P: about 21 actions per unit time over [0, 2000) (Poisson count, uniform times). Zones from a persistence chain (stay with probability 0.5, else uniform).
- Target Q: the same rate, independent times. At each action, with probability PC = 0.6 it copies a zone from the partner, as set by the condition below; otherwise it keeps its previous zone with probability 0.5 or draws uniformly.
  - **live:** the partner's most recent zone before t.
  - **uncued:** no copy.
  - **shuffled:** the rule of live, using a permuted copy of the partner's zones at the same index.
  - **delayed:** the partner's most recent zone before t − 20 units.
- Validity: **mirror** = the live target's zones delayed by 2 actions, times kept, tested in reverse with the live target as partner. **Noise** = i.i.d. zones on the target's times, tested in both directions.
- 24 replicates. Pass if: live forward is flagged in at least 22 of 24; mirror reverse is flagged in at least 22 of 24; and uncued, shuffled and delayed forward, and noise forward and reverse, are each flagged at a rate whose one-sided binomial p against 1/21 exceeds 0.05.
- Detectability (descriptive): live forward at PC in {0.02, 0.05, 0.1, 0.2}, 8 replicates each.

## 7. Engine run

- Engine: `can2/engine_r7` in the local Orange clone. GitHub has blocked that repository, so no Orange code is pushed; its HEAD and the hashes of the files used go in the outputs.
- Worlds: `create_world(seed)` with a subclass that records each act's time and zone. A check confirms that each act gives one `field_harvest` in the same zone.
- Test seeds (32 replicates, new): P = 47001 + 2r, Q = 47002 + 2r, r = 0 to 31.
- Calibration seeds (used only to set the lag): P = 48001 + 2r, r = 0 to 7.
- Intervals K = 2,000 of 1.0 unit. Dose 1: one copy per delivered corpse, the engine's own rate.
- Modes: **live**; **delayed** (deliveries of the partner's own corpses from L* intervals earlier); **shuffled** (deliveries of a random earlier interval's corpses, RNG Random(7 + r)); **uncued** (no partner-to-target deliveries).
- Per replicate and mode: forward and reverse gains and flags.
- Per replicate, on the live run: **mirror** (the live Q's zones delayed by 2 actions, reverse) and **noise** (forward and reverse).
- **S0:** lag-1 mutual information of the partner's zone sequence, observed above all 20 shuffles, on the live run (both worlds).
- **Determinism (Z):** the live run of replicate 0 is repeated; the time and zone arrays must be identical.
- **Invariants, each run:** the number of acts equals the number of field_harvest events; no import corpse appears in a world's own corpse list; times are non-decreasing.
- Dose 8 is not part of run 2. It is a next step.

## 8. The lag L* (fixed by calibration before the test)

- Time-lag mutual information of the partner's zones at lags L in {20, 30, 40, 60, 80, 100} intervals (each action paired with the last partner action at or before t − L), minus the mean over 20 shuffles of the lagged labels, on the calibration seeds.
- L* is the smallest L whose calibration-mean bias-corrected value is at most 0.005 bits. If none qualifies, L* = 100 and that is reported.

## 9. Decision rule (I4 within populations)

The design's wording is "live exceeds delayed, shuffled and uncued in at least 24 of 32 replicates and none is lower". Read here as:

- For each replicate, live's forward corrected gain is above each of delayed, shuffled and uncued.
- **Code I4** if (a) live is above all three in at least 24 of 32 replicates, and (b) live's mean corrected gain is the highest of the four. The phrase "none is lower" is read as (b).
- **Void** (not null) if S0 fails in any test replicate, if the determinism check fails, or if the mirror is flagged in fewer than 22 of 32 test replicates.
- Otherwise the result is reported as it is. If I4 is not coded, the result is "not established", never "absent".

## 10. Not in this run

Step B (the QUATERMASS-sized run with Amelia). Nothing from the Orange line is pushed.

## Amendment A1 (written before the positive control's result was read, and before any test-seed run)

Section 9's void rules are extended as follows.

- **Noise.** The noise neighbour must read indifferent in the engine as well as in the control. For each direction (forward and reverse), the number of the 32 test replicates flagged must give a one-sided binomial p above 0.05 against the null rate 1/21. Otherwise the run is void.
- **S0.** S0 must pass in both worlds (P and Q) of every test replicate, on the live run. A failure in either world in any replicate voids the run.

Reason: section 9 omitted the noise check that section 6 applies to the control, and did not say whether S0 applies to one world or both. Both are fixed here, before any test run.

## Amendment A2 (a record of a deviation; no rule changed)

Section 6 says the positive control "runs first; gates the engine run". The determinism check (section 7) and the calibration (section 8) ran on the engine while the synthetic control was still running. Neither uses test seeds. The determinism result and L* were computed before the control's result existed, and the control cannot change either of them. The engine test still refuses to run unless the control passed (enforced in `runb_engine.py`). This deviation is recorded here, before the control's result is read, and is reported with the results.

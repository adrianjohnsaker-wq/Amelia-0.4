# CYBERANIMA-1, run 10: result (valid rerun, after amendment A1)

**Status.** The test ran to completion (`run10_b.json`, 2 December 2026, 19:24 UTC, 1,527 s). Not registered with the operator. The gates passed: V2 (the variant repeats itself) and G0 (the variant changes the trajectories), in `determinism_b10.json`. V3 (bookkeeping and acts) passed. The run is not void. The first run, `run10_b_INVALID.json`, was void and is not a result (`SPEC_RUN10_A1.md`).

## 1. What the run was for (concept first)

- **Base materialism (Bataille).** Form imposed on matter, versus form that follows matter. In the base engine an agent's walk is a uniform choice among its exits. It is blind to the stock of the zone it enters, so form is detached from matter. The variant weights each exit by the total stock of its destination, so movement follows what a zone holds.
- **The prediction.** When the feed lands in a zone, agents in the variant should drift toward that stock, and the recipient's zone echo of the partner's harvest zone should rise above its uncued baseline more than in the base. The rival is no matter–form link, which gives no difference.

## 2. What it found

| Corrected zone echo (live, uncued, shuffled) | Base | Variant |
|---|---|---|
| Live minus uncued, mean (SD over 64 replicates) | −0.00025 (0.0030); positive in 29 | +0.00027 (0.0029); positive in 30 |
| Live, mean | 0.00005 | 0.00049 |
| Uncued, mean | 0.00030 | 0.00022 |
| Shuffled, mean (variant only) | — | 0.00013 |

- **The primary, variant minus base, live minus uncued:** +0.00053, SD 0.0039, t = 1.08, positive in 36 of 64 replicates, one-sided p = 0.14. **Not significant.** The 95% interval is roughly −0.0004 to +0.0015.
- **The direction is the predicted one.** The feed lifts the variant's echo above its uncued baseline, and it leaves the base's echo slightly below. The size is about one-eighth of the replicate SD.
- **Power.** Detecting a difference of 0.0005 with 80% power needs about 350 replicates at the observed effect (the first note said 500; the figure is 335 to 376 for a one-sided test). This run had 64.

## 3. What it does not show

- It does not show that form fails to follow matter. At 64 replicates the test is underpowered for an effect of this size.
- The echo is small in both engines (the corrected means lie between 0.0001 and 0.0005), so the measure barely separates from its null.
- **A hypothesis, not a finding.** The feed saturates the visited zones at the cap (run 9, and the step-B probes), which may flatten the stock gradient that the variant needs to draw agents. A lower dose would test this.

## 4. What follows

- **For Step B (SPEC_STEP_B.md §6, D1).** The variant branch was to be taken only if this primary passed. It did not pass, so the pre-stated rule closes the zone route for the moment. The focus route needs a new decision: a bridge from focus to Amelia's ten zones.
- **Options for the operator.** (a) Close the zone route as it stands. (b) Register a larger run 10b on fresh seeds, about 350 replicates, with the same primary and rule, which takes a few hours locally. (c) Run a lower-dose check first, to test the saturation hypothesis.

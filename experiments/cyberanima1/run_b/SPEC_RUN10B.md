# CYBERANIMA-1, run 10b: does form follow matter? Run 10's design on fresh seeds, 350 replicates

**Status: DECIDED, NOT YET SEALED.** The operator chose option (b) on 2 December 2026, after run 10's valid result: replicate and extend run 10 with the same primary and the same decision rule. It becomes registered when it is sealed (§6). Not a rescue of run 10: run 10's result stands as reported in `RESULTS_RUN10.md`. Before the run, this specification, the driver `runb10b_engine.py` and the workflow `.github/workflows/cyberanima10b.yml` are sealed (RFC 3161), and the run waits on the seal (§6).

## 1. The concept (base materialism, Bataille)

Matter is the base; form is what matter does. Here matter is a zone's stock in the field, and form is the zone in which agents act. In the base engine an agent's walk is a uniform choice among its exits, blind to stock, so the matter–form link is absent by construction. In the variant each exit is weighted by the total stock of its destination, so movement follows what a zone holds.

- **Prediction (base materialism).** In the variant, the recipient's zones follow the partner's material flow: the zone echo of the partner's harvest zone rises above its uncued baseline more than in the base engine.
- **Rival (structural).** No difference between the engines, because the feed does not reach the zone stream, or the feed does not move form in either engine.

## 2. What is the same as run 10, and what changed

**The same** (SPEC_RUN10.md and SPEC_RUN10_A1.md, unchanged):
- the engine and the variant: a patch in memory of one line, the uniform walk, with weight `1 + 0.2 × total stock of the destination` (gate V1);
- the arms: base live and base uncued; variant live, variant shuffled and variant uncued;
- the feed: the partner's harvest intake is deposited into the recipient's stock at the same zone and channel, capped at 2.5 (run 4's feed, as in run 10);
- the zone echo, its cross-replicate null, the primary test, the decision rule and the gates V1, V2, G0 and V3.

**Changed, and why:**
1. **Seeds.** Fresh seeds: P = 70001 + 2r and Q = 70002 + 2r, for r = 0 to 349. Run 10 used 68001 and 68002, and run 9b used 69001 and 69002, so no seed is shared with an earlier run.
2. **Replicates.** N = 350 (run 10 had 64). At run 10's estimates (a difference of +0.00053 and a standard deviation of 0.0039 in the primary), the one-sided test at alpha 0.05 needs about 335 replicates for 80% power. 350 is registered. The report will give the realised effect and standard deviation, and the power they imply.
3. **The p-value.** The one-sided p is computed from Student's t with 349 degrees of freedom, exactly (the regularised incomplete beta function). Run 10 used a normal approximation, which differs by about 0.0004 at t = 1.08.
4. **Gate V3.** Run 10's V3 did not check ranges, though SPEC_RUN10 §7 required them. Run 10b checks that zones lie in 0 to 9 and foci in 0 to 2, in both engines. Digits are not in the harvest log, so they are not checked here.
5. **The feed dose is run 10's, not the Step B dose.** The partner's harvest is deposited at dose 1, as in run 10. The dose of 0.015 per tick chosen for Step B (`SPEC_STEP_B.md` D4) is defined for Amelia's feed, which deposits once per tick at one zone (`probe_dose_look.py`). It does not transfer to run 10's feed, which deposits once per harvest event, so its rate and its saturation differ. An earlier suggestion in this programme that run 10b use 0.015 was wrong for this reason. A lower-dose check of run 10's feed, if wanted, is a separate registration.
6. **Not computed.** SPEC_RUN10 §6 lists a focus-level difference-in-differences as secondary. Neither run 10 nor run 10b computes it. It is not reported here.

## 3. Design (fixed)

- **Engine.** `experiments/cybergothic/engine_r7` in this repository, read from the environment variable `CYBERANIMA_ENGINE` (set in the workflow). The source file is read and never written. The patch line must match exactly once (V1), or the run refuses.
- **Length.** K = 2,000 intervals per run.
- **Replicates.** N = 350. For replicate r: P = 70001 + 2r, Q = 70002 + 2r.
- **Runs per replicate.** Base live and base uncued. Variant live, then variant shuffled (feeds from a random earlier interval of the same replicate's variant live run, with RNG `Random(7 + r)`), then variant uncued.

## 4. Measures

- **Zone echo.** In each interval k+1, a hit is recorded when Q's action zone equals P's most recent harvest zone in interval k. The observed hit rate is corrected by subtracting the mean rate of the same record against the other replicates' P (the null), within the same engine and condition. This is the primary measure, as in run 10.

## 5. Primary test, gates and decision (fixed)

- **Primary.** DiD = [C(variant live) − C(variant uncued)] − [C(base live) − C(base uncued)], one value per replicate. One-sided t-test, df 349, alpha 0.05, greater than zero.
- **Secondary (reported, not gating).** C(base live) − C(base uncued); C(variant live) − C(variant uncued); C(variant live) − C(variant shuffled); the corrected means of each condition.
- **Gates.** A failed gate voids the run.
  - **V1.** The patch line matches exactly once.
  - **V2.** The variant live run of replicate 0 (seeds 70001 and 70002) is repeated; the zone and focus arrays must match.
  - **G0.** On the same seeds, the variant's live zone sequence differs from the base engine's (the variant changes the trajectories).
  - **V3.** In both engines the living count changes by births minus deaths from interval 2; acts equal harvest events; zones lie in 0 to 9 and foci in 0 to 2.
- **Decision.** "Matter shapes form in the variant (primary passes)" if the one-sided p is below 0.05 and the mean is above zero. Otherwise: "form does not follow matter at this coupling in this variant; not established". It is never reported as absent.

**Consequence for Step B (`SPEC_STEP_B.md` §6 D1 and amendment A4).** Only the first branch of D1 depends on this result. If the primary passes, the Step B zone route, on the variant engine, may run as registered. If it does not pass, the zone route stays closed. Step B then stops at the zone channel and the operator decides the focus bridge.

## 6. Environment and run

- Actions, workflow `cyberanima10b.yml`: Python 3.13 and numpy 2.5.3, as in run 9b. The engine is `experiments/cybergothic/engine_r7` in this repository.
- Sequence: seal (RFC 3161, pinned `drift1a_c1` at commit `f1875b5`), then verify the seal and every source, then the gates (`determinism_b10b.json`), then the test (`run10b_b.json`). The workflow commits its outputs to the branch and uploads them as an artifact.
- Before sealing, the driver is run on run 10's own seeds (68001 and 68002) with 64 replicates, in a scratch directory, and its primary is compared with `run10_b.json`. The comparison is recorded in `REGRESSION_RUN10B.md`, which is committed before the seal. It is a development check, not a result. A mismatch voids the registration.

## 7. Not in this run

- No dose sweep and no strength sweep (the variant's 0.2 is fixed).
- No Step B feed, no Amelia, and no focus-level test.
- No change to the primary, the decision rule or the gates after the seal. Any later change is a dated amendment, committed and kept.

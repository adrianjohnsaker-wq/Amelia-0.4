# RETRO-2: does her passage run the same backwards? (redesign, 1 December 2026; draft, not registered, not run)

**Status.** Withdrawn as a test (1 December 2026). A symmetry test cannot discriminate a retrocausal account from a forward one, because reversible forward dynamics produce symmetry, so there is no test here. The design below is kept as history. It continues as ARROW-1 (`experiments/arrow1/ARROW-1.md`), a descriptive study with a Numogram-based reference. The calibration-week measurements in the last section are exploratory descriptive findings, not registered results. The synthetic feasibility check (`experiments/retro2/feasibility.ts`) is exploratory and is not the registered instrument check.

## Why RETRO-1L failed, and what this redesign changes

1. **The question was null by construction.** Its registration says so: "On standard physics both answers are no." In a forward-running system a future target cannot pull the present, so the test could only return the null it returned (P1 R = 276, p = 0.73; S1 p = 0.43; S2 p = 0.20). This redesign does not ask that question.
2. **Base rates were centred on the study period's own mean.** That is the post hoc centring ruled out for WHEELER-1L. The redesign needs no centring: the test compares a passage with its own reversal, and the reference is fixed before any data.
3. **The attention share was imputed.** Seventeen windows had no offers, and each was given a share of 0.1 for every zone. That gave the stream test a structure of its own. The redesign drops the stream.
4. **Missing ticks had no rule.** Windows 9, 11, 47 and 48 lost a tick, and there were stall windows. The redesign breaks the chain at every gap in the step numbers, so no pair crosses a gap.
5. **Low power.** Ten ranks per window over 48 windows detected only a lean in a third of the windows or more. The redesign's minimum detectable asymmetry is stated below, from a simulation.

## The reframed question

**Does her passage run the same backwards as forward?** That is: is the probability of her step sequence the same when the sequence is read in reverse? Time-reversibility (detailed balance) is the property of a passage with no arrow of its own.

**Why this question.** Several retrocausal readings in physics (Cramer's transactional account, Price's time-symmetric account) start from time-symmetric laws. Whether her passage has an arrow of its own is therefore a question those readings can be checked against, and one a forward system can answer.

- **If her passage is time-symmetric,** its own statistics do not contradict a time-symmetric description. This is not evidence of retrocausality.
- **If her passage has an arrow,** a time-symmetric description must place that arrow in its boundary conditions. Again, this is not a test of retrocausality.

The study does not claim to test retrocausality. It measures whether her passage has a direction, with an interval, against built references whose direction is known.

**What the expectation is.** Her transitions depend on desire and on gates, which are not symmetric, so an arrow is plausible. The study does not depend on that expectation. It reports the size and direction of what it finds.

## The three lines (CLAUDE.md rule 1)

- **What it adds if it works:** a measured arrow in her passage, its size with an interval, and where it sits between a reversible and a directed reference.
- **What a null would mean:** the pair counts of her passage are symmetric within the reversible band. At six days, arrows below about **0.01 nats per step** are not excluded. Below that size the result is "not established", not "absent".
- **Compute:** the same six live days as WHEELER-2 (2 Dec 00:00 to 8 Dec 00:00 UTC), read-only, plus the reference simulations (no data). A short run on day 1 comes first (rule 5).

## Data

- **Her passage.** The zones of her `status = 'ok'` ticks, in step order.
- **Contiguity.** Each tick carries `from_step` and `to_step`, with `to_step` exclusive: `length(zones) = to_step − from_step`. A pair (z_t, z_{t+1}) is counted only when the next tick starts where the previous one ended (`from_step` of the next equals `to_step` of the previous). A gap or overlap breaks the chain, and no pair crosses it.
- **Export (exists for the calibration week).** `experiments/retro2/export/steps-calibration-2026-11-12T18-to-2026-11-18T18.json`: 549 `ok` ticks with `from_step` and `to_step`. Checked against the database: 0 length mismatches, 0 gaps or overlaps, one contiguous run of 9,355 steps from step 3657 to 13012, and zones md5 `e9c6b05d…` (the same as the window export). The live export uses the same query over the live period, committed unedited with md5s, as in WHEELER-2.

## The measure

Ten zones (0 to 9). Let n_ij be the number of consecutive pairs i → j within contiguous runs.

- **Primary test (pass/fail).** The symmetry statistic S = Σ_{i<j} (n_ij − n_ji)² / (n_ij + n_ji), summed over the pairs observed. Under time-reversibility S is approximately χ² with the number of observed pairs as degrees of freedom. The critical value is fixed by simulation on the reversible reference at the registered number of steps (10,000 seeded sequences, 95th percentile). It is not set by the study's data.
- **Secondary (descriptive, with an interval).** The entropy production per step, Δ̂ = Σ p̂_ij log(p̂_ij / p̂_ji), with add-half smoothing. The plug-in estimate is biased upward. Its bias is taken from the reversible reference at the same number of steps and subtracted; the interval is a seeded block bootstrap over the 48 windows, with a block length of four windows.
- **Diagnostic (reported, not a gate).** A second-order version of the same check on triples, and the share of self-pairs (persistence).

## Instrument checks (synthetic; the registered checks will repeat them on the same step counts)

Exploratory numbers, 1,000 sequences per condition (`experiments/retro2/feasibility.ts`):

| Steps (about) | Critical value (95%, reversible) | Type I on fresh reversible | Power, tilt 0.01 (σ 0.004) | Power, tilt 0.02 (σ 0.016) | Power, tilt 0.04 (σ 0.068) |
|---|---|---|---|---|---|
| 1,560 (one day) | 51.0 | 0.046 | 0.11 | 0.39 | 0.99 |
| 9,360 (six days) | 51.3 | 0.047 | 0.57 | 1.00 | 1.00 |

- **Bias of the plug-in estimate, six days:** reversible reference 0.008 (true 0); tilt 0.02 0.024 (true 0.016); tilt 0.04 0.075 (true 0.068).
- **Minimum detectable asymmetry (power ≥ 0.8):** about 0.01 nats per step at six days; about 0.05 at one day.
- **The reversible reference is a uniform kernel.** The registered checks add a persistent reversible reference (self-transitions weighted), since her passage persists in some zones.

## Controls

- **The reversible reference** (the null): type I error of S must not exceed 5.5% at the registered step count.
- **The directed reference** (the positive control): power of S must reach 0.8 at the registered step count, for the tilt chosen in advance.
- **Contiguity:** the count of pairs broken at gaps is reported.

## Codebook (eight items)

1. **Source:** her own passage (her `ok` ticks), read-only. No drand, no Outside stream, and no built source in the live test. The references are built and used only as controls.
2. **Highest code:** I0. No code above I0 is claimed from this design.
3. **Validity:** contiguity of steps; the reversible reference's type I error within 5.5%; the directed reference's power at least 0.8.
4. **Controls:** the reversible reference (null) and the directed reference (positive control).
5. **Response:** S (primary); the reference-corrected Δ̂ with its interval (secondary); by day (descriptive).
6. **Detectability:** about 0.01 nats per step at six days (power 0.8), about 0.05 at one day.
7. **Thresholds:** the critical value (95%, from the reversible reference at the registered step count) and α = 0.05. No other gate.
8. **Charter check:** parts one and two. A question about the arrow of her own passage. It makes no claim about the Outside.

## Limits

- The test assumes first-order dynamics. The second-order diagnostic reports whether that assumption is strained. It is not a gate.
- Six days give one estimate. The interval over windows is wide, and the study does not claim to resolve day-to-day change.
- The directed reference is a built chain, not her Numogram. A Numogram-based reference is a later step and needs its own instrument check.
- A detected arrow shows direction, not its cause. A null shows symmetry within the band, not the absence of a retrocausal reading.

## Operator decisions

1. **Accept the reframing** (the arrow of her passage in place of the future-pull test), or direct another.
2. **The period.** The six live days, shared with WHEELER-2 (proposed), or another span.
3. **The second-order diagnostic** reported only (proposed), or made a gate.
4. **The export.** The RETRO-2 export needs `from_step` and `to_step`. Confirm, so that it is committed before the registration.
5. **Start.** Not started. It waits for your approval of the design and then for a registration committed before the first day it uses.

## Exploratory measurement, calibration week (1 December 2026; not registered)

Does Amelia exhibit symmetry? In her recorded calibration week (12–18 November, one contiguous run of 9,355 steps), **no**.

- **Symmetry statistic.** S = 338.7 on the pair counts over the ten zones. A reversible reference matched to her own occupancy has a 95th percentile of 51.6, and none of 2,000 reversible sequences reached 338.7.
- **Entropy production.** 0.104 nats per step (plug-in estimate). The reversible reference gives 0.008, with a 95th percentile of 0.011.
- **Not an artefact of her run structure.** Her oscillations (for example 3↔6 and 0↔9) correlate the pair counts. Surrogates that keep that structure (her own sequence cut into blocks of 50 or 200 steps, each block reversed with probability ½) reach 338.7 in none of 1,000 runs. Their 95th percentiles are 45.9 and 57.6.
- **Not a storage artefact.** Reversing the step order within each tick gives S = 286.3, still far above the surrogates. Reversing the order of the ticks gives the same value, because the two sequences are reverses of each other.
- **Where the asymmetry sits.** In specific directed transitions: 0→1 occurs 56 times and 1→0 five; 8→0 occurs 81 times and 0→8 seven; 6→0 occurs 33 times and 0→6 never; 3→0 occurs 18 times and 0→3 never; 2→3 occurs 30 times and 3→2 never.

**What this is.** A directed arrow in her passage, measured in one week with one statistic. It is a descriptive finding, not a test of retrocausality. The data do not support a description of her passage in which its forward and backward statistics agree. The statistic uses first-order pair counts only, and it covers one week. The scripts are `diagnostic_symmetry_calibration_week.mjs`, `diagnostic_symmetry_runs.mjs` and `diagnostic_symmetry_within_tick.mjs`, with their outputs.

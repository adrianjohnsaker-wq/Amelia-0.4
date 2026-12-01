# NDAX-1 Stage 2b — Calibration report (seeds 7000–7019): OPTION 3, ecology calibration not possible at the current substrate

Governing rule: `RULES_2b_cal.md` (committed before running; SHA-256 `ee8ce96d…`). Analysis: `analyze_2b_cal.py` → `stage2b_cal/calibration_analysis.json`. Data: `stage2b_cal/calibration_7000-7019.jsonl` (180 runs).

## Registered outcome

**Option 3.** Both graded gates failed, so the registered outcome is "ecology calibration not possible at the current substrate." Stage 2b is **not sealed**. No period, magnitude or confirmatory run is set.

## Gates

| Gate | Result | Pass? |
|---|---|---|
| 1. Live window (median graded latency in (1 000, 5 000) steps) | median = **1 000 steps**, pinned at the search floor, both cores; 0 censored | **No** |
| 2. Amplitude ≥ 3 × control noise | A = 0.0063, N = 0.0093, ratio **0.68** | **No** |

**Graded latency** is pinned because the proximity dip after a 50% replacement is smaller than the 1 000-step block noise in the no-shift control, so the 0.9 × baseline threshold is met immediately.

**Magnitude check (not used, since the gates failed):** proximity retained one step after a shift is M = 0.996 of baseline, so a 50% replacement barely moves the graded measure. This is consistent with the gate failure.

## Structural reason

The controllers pick composition pairs uniformly at random and do not use target information (as predicted in the rule). Shifts change which targets count, but nothing in the substrate searches toward targets. There is therefore no re-acquisition dip to recover from, and recovery latency has nothing to measure. This is a property of the substrate, not of the calibration.

## Secondary: hit-based R_HIT sweep (not a gate)

| R_HIT | Median hit-based latency | Censored (of 40) | Baseline hits/step |
|---|---|---|---|
| 0.07 | 1 118 | 1 | 0.0005 |
| 0.12 | 1 190 | 1 | 0.0035 |
| 0.20 | 1 000 (pinned) | 3 | 0.0243 |
| 0.30 | 1 000 (pinned) | 3 | 0.1010 |

R_HIT = 0.12 gives a median just above the floor, but its baseline is about 7 hits per 2 000 steps. That is too thin to estimate recovery. R_HIT = 0.20 and 0.30 are pinned. No R_HIT gives a usable hit-based window. Per the rule, R_HIT arms are not mixed into the primary analysis, and none qualifies as a calibrated signal.

## Confirmation checks

- **Aperiodicity holds.** The syzygy-transition spectrum has peak/median 1.77 (threshold 5), with peak period about 78 steps. The earlier 1.39 was not a one-window fluke. The gate transitions are aperiodic, so any periodic arm would test regular shifts, not phase-locking.
- **Acceptance gap is replicated.** Post-shift accepted connections in [10 000, 12 000): true 1 272, shuffled 1 406 (Mann–Whitney p = 7 × 10⁻⁸). This matches the pilot (1 279 vs 1 416) and the 1b acceptance gap. It is the only live signal for the 2b hypothesis.

## What this does and does not show

- **The 2b hypothesis is untested, not refuted.** The calibration failed to produce a recovery measure, so the question "does the acceptance constraint pay off under volatility?" has no answer yet. The recovery-latency and magnitude outputs from the pilot and this calibration are calibration failures of the specified measures. They are not evidence against the hypothesis.
- **The 2b hypothesis is currently supported only by the acceptance gap.** That gap is real (p ≈ 10⁻⁷), but it is an acceptance result, not a recovery result.
- **Abstract wording:** the claim that the acceptance constraint pays off under volatility is untested in this substrate. Ecology calibration was not possible at the current substrate.

## What would be needed

A test of 2b needs a substrate in which the agent's composition is target-directed, so that a shift produces a measurable re-acquisition process. That is a substrate change (for example, selecting pairs with information from the targets, or a directed proposal distribution), and it needs its own registration. It is out of scope for the current substrate and is not built here.

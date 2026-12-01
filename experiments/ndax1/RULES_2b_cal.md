# Stage 2b calibration rule — graded reward, R_HIT sweep, gates (sealed before running)

## Why
The 2b recovery pilot (`REPORT_2b_pilot.md`) produced degenerate outputs because the hit-based measure had a ~0.0005/step baseline. 2b's task is re-acquisition after a shift, not accumulation. The 1b R_HIT rule selected on an accumulation baseline and does not apply. This calibration replaces the hit-based measure with a graded one, reports a hit-based R_HIT sweep as secondary, and gates on both.

**Structural prediction (stated before running).** The controllers in 1c and 2a pick composition pairs uniformly at random and do not use target information. Nothing in the substrate is directed at a target, so a shift may produce no re-acquisition dip. If so, the graded gate fails for structural reasons, and option 3 is the registered outcome. That would be a result about the substrate, not a tuning failure.

## Substrate and seeds
- Uncapped composition, moderate viability, active α = 2, environment as in `ndax2b.py` (12-target pool, 6 active, 50% replacement).
- **Calibration seeds 7000–7019.** Not 5000–5019 as first suggested, because 5000–5079 were used by the 2a extension. Not 2000–2049, 3000–3049, 4000–4019, or 6000–6019.

## Graded reward (primary measure)
- Proximity at time t: `prox(t) = max over composites alive at t of (1 − d_min / √D)`, where `d_min` is the Euclidean distance from the composite's feature to the nearest **active** target. Range [0, 1]. Primitives are excluded.
- Sampled every 100 steps. Smoothed by a trailing 10-sample mean (1 000 steps).

## Designs
- **Single-shift arm:** shift at t = 10 000, horizon 20 000, cores true and shuffled, 20 seeds each.
- **No-shift control arm:** schedule `none`, true core, 20 seeds. Used only for the amplitude gate.
- **R_HIT sweep (secondary, hit-based):** R_HIT ∈ {0.07, 0.12, 0.20, 0.30}, single-shift arm, both cores, 20 seeds each. Hit-based latency uses the earlier definition: baseline = hits per step over [8 000, 10 000); recovery = first t ≥ 11 000 with the 1 000-step rolling hit rate ≥ 0.8 × baseline. Reported per R. R_HIT is not mixed into the graded primary analysis.

## Recovery latency (graded, primary)
- Baseline B = mean smoothed proximity over [8 000, 10 000).
- Recovery time = first sample t ≥ 11 000 at which the smoothed proximity ≥ **0.9 × B**.
- Latency = t − 10 000. Censored at 10 000 if not reached by the horizon.

## Gates (both must pass for "live")
1. **Live window:** median latency (pooled over cores) strictly > 1 000 steps **and** < 5 000 steps (50% of the 10 000-step maximum window).
2. **Amplitude:** the post-shift dip A = B − mean smoothed proximity over [10 000, 11 000), pooled over cores, must be ≥ 3 × N, where N = standard deviation of the 1 000-step block means of proximity in the no-shift control over [10 000, 20 000).

**Outcome.**
- Both gates pass → graded reward is live. Proceed to period and magnitude setting (below).
- Either gate fails → **option 3.** "Ecology calibration not possible at the current substrate." Recorded as the registered outcome. 2b is not sealed.
- A pinned latency at exactly 1 000 steps is treated as too weak (fails gate 1).

## Period setting (only if live)
- T_r = median pooled graded latency. P_slow = 4 × T_r (primary periodic arm). P_fast = T_r (stress). Poisson rate-matched to P_slow.

## Magnitude (only if live)
- M = smoothed proximity at shift + 100, divided by B (fraction of pre-shift proximity retained immediately after a 50% replacement).
- If M > 0.90, 50% is too gentle; extend once upward to 75%.
- If M < 0.10, 50% saturates; extend once downward to 25%.
- Otherwise 50% stands.

## Gate-transition spectrum (confirmation, not a gate)
- Repeat the syzygy-transition periodogram on the calibration runs, pre-shift window [0, 10 000). Peak/median threshold 5. This checks that the earlier 1.39 was not a one-window fluke. Its outcome is reported either way.

## Logging
- Post-shift accepted connections in [10 000, 12 000), per core (denominator for any efficiency metric).
- Acceptance is a secondary signal for the 2b hypothesis. It is not a substitute for the recovery measure.

## What this calibration does not decide
- The 2b hypothesis direction (two-sided, as registered). Phase-locking is not claimed: the periodogram is aperiodic, and the registration will say so.

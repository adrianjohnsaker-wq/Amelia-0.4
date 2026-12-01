# Stage 2b recovery pilot — pre-analysis rules (committed before any analysis)

**Disclosure.** The pilot simulation (`stage2b_pilot_6000-6019.jsonl`, seeds 6000–6019, uncapped substrate, both cores, single shift) was executed once before these rules were committed. No output was inspected or analysed before this file was written. Simulation is deterministic, so the rules below are applied to that file as written.

## Substrate and environment
- Uncapped composition (Stage 1c substrate). Moderate viability. Active α = 2.
- Target pool of 12; 6 active. Shift replaces `round(magnitude × 6)` active targets, sampled without replacement, with targets from the inactive pool.
- Shifts act on the **environment**. They do not remove composites. The magnitude calibration below therefore uses a usefulness measure, not composite survival (see §3).

## 1. Recovery latency (definition)
- Single shift at t = 10 000. Horizon 20 000.
- Baseline B = hits per step over [8 000, 10 000) (hits = steps with a target hit).
- Rolling rate r(t) = hits per step over the window [t − 1 000, t).
- Recovery time = first t ≥ 11 000 with r(t) ≥ 0.8 × B. Latency = t − 10 000.
- If no such t ≤ 20 000, the run is **censored** at 10 000 steps.

## 2. Period-setting rule
- Pooled median latency T_r over both cores (censored runs at their censoring value).
- **Valid only if** the censored fraction is ≤ 50%. If > 50%, the rule fails and no period is set; report and stop.
- Periods: **P_slow = 4 × T_r (primary periodic arm)**; **P_fast = 1 × T_r (stress arm)**.
- Poisson arm: mean inter-shift interval = P_slow (rate-matched to the primary periodic arm).
- Per-condition latencies (true, shuffled) are reported with median and a Mann–Whitney test. A true-core difference in recovery speed is an acceptance-timing signal and is recorded in the registration; it does not change the pooled period.

## 3. Magnitude calibration (usefulness survival)
- At the shift, for each flagged (viable and novel) composite alive, define **useful** = within R_HIT of at least one post-shift active target.
- Survival fraction S = Σ useful / Σ flagged, pooled over both cores and all pilot seeds at the shift.
- **If S > 0.90:** 50% is too gentle. Extend once, upward, to 75%, and repeat the pilot's magnitude check under the same rule.
- **If S < 0.10:** 50% saturates. Extend once, downward, to 25%, and repeat the check.
- **Otherwise:** 50% stands.
- The extension is at most once. The rule applies to a single shift only.

## 4. Gate harmonic check (phase-locking note)
- Step-indexed syzygy-transition indicator s(t) = 1 at steps with a syzygy gate transition, over the **pre-shift** window [0, 10 000), pooled over cores.
- Power spectrum over periods 20–5 000 steps (Lomb–Scargle or periodogram on the step grid).
- **Harmonic present** if the peak power is ≥ 5 × the median power over the grid. The dominant period is T_g.
- If a harmonic is present: state whether T_r is within ±25% of k × T_g for k = 1, …, 4. If yes, the periodic-vs-Poisson interaction is a phase-locking test. If no, the periodic arm tests regular shifts only, and the report says so.
- If no harmonic is present: the periodic arm tests regular shifts only, and the registration says so.

## 5. Logging (required in the sealed registration)
- Post-shift attempts: accepted connections in [10 000, 12 000) per core. Denominator for any recovery-efficiency metric.
- Per-condition latency distributions (§2).
- Gate-transition (syzygy) times, for §4.
- Survival fractions per shift (§3).

## 6. What is decided by the pilot
- Period (§2), magnitude (§3), harmonic status and the phase-locking claim it supports (§4).
- The confirmatory 2b registration is sealed after this analysis, with those values filled in. Confirmatory seeds are fresh (not 2000–2049, 3000–3049, 4000–4019, 5000–5079, 6000–6019).

## 7. Not decided by the pilot
- Acceptance-timing hypothesis direction: registered as **two-sided** in the confirmatory registration, regardless of pilot results.
- The phase-locking interaction is **primary** only if §4 finds a harmonic whose ±25% window contains T_r. Otherwise it is reported as a regular-shift test.

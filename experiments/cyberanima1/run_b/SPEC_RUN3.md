# CYBERANIMA-1, run 3: powered confirmatory test of the forward live-minus-uncued contrast

**Status:** written after run 2, before any run 3 result. Fixed in this commit. Run 2's verdict is unchanged.

## 1. Question

At the engine's own dose (1), is the forward corrected gain (the partner's past predicting Q's next zone beyond Q's own history) higher in the live mode than in the uncued mode?

## 2. Why this run

Run 2's rule (live above all three controls in 24 of 32 replicates) requires a per-replicate advantage of about 75% against each control. Its observed per-replicate advantage was far below that, and the rule cannot be met at this effect size. The per-replicate SD of the live-minus-uncued forward contrast is about 0.0009 bits per action (run 2 and the exploratory look). Run 3 therefore uses one paired contrast, with N set for 80% power to detect 0.0002 bits per action.

## 3. Seeds and design

- New seeds: P = 53001 + 2r, Q = 53002 + 2r, r = 0 to 127 (128 replicates).
- Conditions: **live** and **uncued**, dose 1, K = 2,000 intervals. No delayed, shuffled or dose-8 conditions in this run.
- Measures per replicate and condition: forward and reverse corrected gains, with run 2's circular-shift null (20 shifts).

## 4. Primary test (fixed here)

- d_r = forward corrected gain of live in replicate r, minus that of uncued.
- One-sided paired test that mean(d) > 0 at alpha = 0.05 (normal approximation to the t distribution, 127 degrees of freedom).
- Sign test (count of d_r > 0; one-sided binomial p against 1/2), reported alongside.
- **Decision.** "Live exceeds uncued on the forward measure at this dose" if the primary test gives p < 0.05 and mean(d) > 0. Otherwise "not established". Never "absent".

## 5. Power basis

With per-replicate SD of about 0.00088 and N = 128, the power to detect a mean difference of 0.0002 is about 82%.

## 6. Secondary (reported, not gating)

- Reverse corrected gains: live minus uncued. The exploratory look showed a sign change between seed sets, so this is reported only.
- Determinism (Z): replicate 0 of live re-run; the stream hashes must match.
- S0 on the live partner stream: count of replicates passing.
- Engine invariants (acts equal field_harvest events; times non-decreasing; zones in range).

## 7. Void rules

The run is void if determinism fails or an engine invariant fails in any replicate. S0 failures are reported and counted; they do not void the run.

## 8. Not in this run

Delayed and shuffled controls, dose 8, and isolated pairs. Those were run or are planned separately. Results are built-population results only.

# Amendment 3 to REGISTRATION_WALKER.md — residual-clock estimand

Sealed before the residual estimand is run on the N = 400 000 data.

## Why

The registered estimand (I(info; next | zone, clock)) detects a time-varying information effect as well as any walk-driven moderation. On the amplitude-1.0 data the gate-blind control is detected (`SENSITIVITY_N400K_REPORT.md`). Diagnostics on 40 000 items (`residual_est.py`):
- I(clock; elapsed-time bin | zone) = 1.49 bits, against H(clock | zone) = 2.26 bits. About 82% of the clock's variation is explained by elapsed time within the item. A clock wholly independent of time does not exist in this mechanism, because the activation dynamics are time-driven.
- I(clock; prior-visit bin | zone) = 0.22 bits. Information's dependence on time and on visits is 0.01–0.03 bits.
- H(clock | zone, time) = 0.40 bits. This residual is the walk-driven part of the clock.

## Residual estimand (registered here)

- **Conditioning set:** zone (transient), elapsed-time bin tbin ∈ {0–3, 4–7, 8–15, 16+}, prior-visit bin vbin = min(visits from the current zone so far, 2). cell = (zone, tbin, vbin).
- **Estimand:** M* = I(info; next | cell, clock), plug-in, bits.
- **Interaction:** I* = M*_obs − M*_A − M*_B + M*_C, with
  - A: clock shuffled **within cell** (preserves time and visit structure; breaks the walk-driven clock coupling),
  - B: info shuffled across items (realizable),
  - C: both.
- **Null and decision:** as registered in `REGISTRATION_WALKER.md` (R = 1 000 replicates; each replicate draws a fresh within-cell reference clock; two-sided empirical p; detection when p < 0.05 and the observed value lies outside the 2.5–97.5% null interval).
- **Stratum gate and pooling:** strata (cell, clock) with fewer than 50 items are pooled into a single rare code **within the cell**, applied to the observed data before shuffling. The gate is then ≥ 50 items per pooled stratum.

## Validity conditions (registered)

The residual estimand is interpretable only if the gate-blind control (κ = 0, same information amplitude) is **not** detected under it. A control detection makes the result invalid, as before.

## What this amendment does and does not change

- The registered primary and control results under the original estimand (`REPORT_WALKER_N400K.md`, `SENSITIVITY_N400K_REPORT.md`) stand as registered.
- The residual estimand is reported as a **separate, labelled analysis** alongside them, for the same conditions and items (amplitude 0.2 primary and control; amplitude 1.0 sensitivity and control).
- Nothing in the mechanism, the items, the generation or the replicate count changes.

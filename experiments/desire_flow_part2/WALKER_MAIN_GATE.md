# Walker main run (primary and control, amplitude 0.2): gate outcome

Registration: `REGISTRATION_WALKER.md` (sealed at `0aa75d26`). Items 200 000–229 999 (N = 30 000 per condition); η = 5.0; L = 30; Orange; start over {0, 1, 4, 7, 8, 9}.

| Gate | Primary (κ = 1) | Control (κ = 0) | Requirement | Result |
|---|---|---|---|---|
| Walk-level screen | 1.000 | 1.000 | ≥ 0.90 | pass |
| Walk-dependent (zone, time) cells | 51.9% | 51.9% | ≥ 25% | pass |
| I(info; clock \| zone), bits | 0.00061 | 0.00060 | < 0.2 | pass |
| Censored at L = 30 | 24.6% | 26.2% | reported | — |
| **Stratum gate (all pooled strata ≥ 50 items)** | smallest 6 | smallest 7 | ≥ 50 | **fail** |

The failing stratum is zone 1 with clock = {target 7 open}: 6 items in the primary and 7 in the control, against 1 000–23 000 items in the other zone-1 strata. It is the same stratum that failed in the amplitude-1.0 sensitivity run, so it does not depend on the information amplitude. The registered per-zone pooling cannot rescue it, because zone 1's only rare stratum pooled alone still has 6 items.

**Under the registration, a failed gate makes the result invalid. No null replicates were run, and no codetermination estimate is reported.**

## What the registration does not allow

Changing the pooling rule now, so that (zone 1, target 7 open) merges with another zone-1 stratum, would be a new rule chosen after seeing this data. That is fitting the gate to the data. The same applies to dropping the stratum.

## Options for the operator (each needs its own registration before any run)

1. **Pooling amendment on fresh items.** Pool any rare stratum into the zone's nearest-clock stratum, registered before a new run, applied to fresh item indices.
2. **Larger N.** The stratum has a frequency of about 2 × 10⁻⁴ per item, so ≥ 50 items needs about 250 000 items per condition. This is affordable but large.
3. **Stop the codetermination line** and report that the walker mechanism, at these settings, does not produce a stratum structure that can support the estimand.

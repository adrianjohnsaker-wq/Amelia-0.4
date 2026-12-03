# Part 2 — per-item pre-flight v2 (design phase; pre-registration input, not inference)

Regenerate: `python3 gen_rows.py SUBSTRATE EPS START END OUT` (deterministic: item i uses seed 1000003·i + 17). Diagnostics: `python3 analyze_preflight.py LABEL FILE...`. Pinned sources: `FullNumogram.py`, `DynamicNumogram.py` (p316, `60bc57df`), `Numogram.py` not used here.

Design: per item, fresh CCRU dynamic state; start zone uniform over the transient set {0,1,2,4,5,7,8,9}; info uniform over K = 2 classes, constant within the item and not fed into the gate dynamics; walk of at most L = 30 steps; truncated at first entry into the absorbing set {3,6} (orange) with the entry transition kept; soft gating with closed-gate weight ε × permeability.

N = 30 000 items per condition.

## Orange topology (primary substrate), transient-uniform start (as specified)

| ε | Walk screen (≥2 informative transitions) | Absorption median (5/25/75/95%) | Censored at L | I(info; clock \| zone) | M (plug-in) | Self-transition | Strata (n ≥ 50) |
|---|---|---|---|---|---|---|---|
| 0.05 | **0.856** | 5 (1/2/14/21) | 12.1% | 0.0168 | 0.0459 | 0.077 | 54 / 54 |
| 0.10 | **0.866** | 5 (1/2/14/22) | 13.0% | 0.0153 | 0.0489 | 0.084 | 54 / 54 |
| 0.25 | **0.889** | 7 (1/3/15/22) | 15.3% | 0.0129 | 0.0533 | 0.105 | 54 / 54 |

The walk screen fails the pre-registered threshold of 0.90 at every ε.

**Cause (verified).** The screen is set by one-step absorption. All 11% of walks that stop after one informative transition start in zone 2 (25% of those starts) or zone 5 (64%). Both have a direct gate into {3, 6}. Starts in zones 0, 1, 4, 7, 8 and 9 always pass the screen. Run length L cannot change this, because L does not affect walks that absorb at step 1.

## Orange topology, start restricted to non-direct-entry zones {0, 1, 4, 7, 8, 9} (proposed amendment; not approved)

| ε | Walk screen | Absorption median (5/25/75/95%) | Censored at L | I(info; clock \| zone) | M (plug-in) | Self-transition | Strata (n ≥ 50) |
|---|---|---|---|---|---|---|---|
| 0.05 | 1.000 | 8 (2/3/17/22) | 15.1% | 0.0181 | 0.0465 | 0.083 | 54 / 54 |
| 0.10 | 1.000 | 8 (2/3/17/22) | 16.0% | 0.0166 | 0.0493 | 0.091 | 54 / 54 |
| 0.25 | 1.000 | 10 (2/4/17/23) | 18.1% | 0.0148 | 0.0534 | 0.113 | 54 / 54 |

This is a change to the start distribution. It is not the registered design unless the operator approves it before sealing.

## Warp variant (secondary substrate; irreducible; no absorbing set)

| ε | Walk screen | Censored at L | I(info; clock \| zone) | M (plug-in) | Self-transition | Strata (n ≥ 50) |
|---|---|---|---|---|---|---|
| 0.05 | 1.000 | 100% | 0.0069 | 0.0443 | 0.099 | 56 / 56 |
| 0.10 | 1.000 | 100% | 0.0059 | 0.0463 | 0.106 | 56 / 56 |
| 0.25 | 1.000 | 100% | 0.0043 | 0.0491 | 0.125 | 56 / 56 |

The screen is trivially met, because the walks never absorb and every walk runs the full 30 steps. Warp is a different substrate and its diagnostics are reported separately.

## Re-measured diagnostics (replaces the withdrawn pass)

- **Info–clock:** I(info; clock | zone) = 0.013–0.018 bits (Orange) and 0.004–0.007 bits (warp), against H(info) = 1 bit. Not near-deterministic, so the design is not structurally null. Gate passes (< 0.2 bits).
- **Stall/self-transition:** 0.08–0.13, under the 50% gate.
- **Strata:** all 54 (Orange) and 56 (warp) strata have ≥ 50 items at N = 30 000. The minimum is 84 items (Orange, ε = 0.05).
- **M:** about 0.045–0.053 bits, flat across ε. Plug-in bias not yet calibrated; the null ensemble does that.

## Not yet done

The null ensemble (R replicates per ε and substrate) is part of the main run, not this pre-flight. R = 1000 is the recommended value.

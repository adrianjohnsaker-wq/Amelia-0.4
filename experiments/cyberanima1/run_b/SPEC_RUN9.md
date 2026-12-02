# CYBERANIMA-1, run 9: reproduction across the dose sweep (accursed share) and the echo delay curve (haunt)

**Status:** written after run 8 (20d4087), before any run 9 result. Fresh seeds (67001 onward). The engine is unchanged. Two tests share one run and are corrected together (Holm).

## 0. What each test animates

- **Test 1, the accursed share (Bataille).** Surplus must be spent. Expenditure beyond use is lost, not stored. The prediction is that reproduction attempts keep rising after the answer (the focus effect) stops rising. The rival is saturation: attempts track the answer and flatten with it. The engine's population cap is where surplus meets a limit, so refusals at the cap are counted as attempts.
- **Test 2, the haunt (cybergothic).** The partner's trace returns in the recipient's focus and fades with delay. The prediction is a residual echo at lags where the field's own memory is gone, so the haunt outlives the stock. The rival is a decaying stock: the echo disappears when the stock's memory does.

## 1. Design (fixed)

- **Seeds:** P = 67001 + 2r and Q = 67002 + 2r, r = 0 to 63 (64 replicates). K = 2,000 intervals.
- **Live at doses d in {0.25, 0.5, 1, 2, 4}:** both directions fed from the partner's harvests of the same interval (as in run 5).
- **Delayed at dose 1, lags L in {2, 5, 10, 20}:** both directions fed from the partner's harvests L intervals earlier, taken from the same replicate's live dose-1 record. L = 0 is the live dose-1 condition.
- **Uncued:** no feeds.
- **Recorded per world and interval:** births; population-cap refusals (the engine's `population_cap` events); deaths; living count; the field snapshot (10 zones by 3 channels); every harvest (zone, focus, intake, digit).

## 2. Measures

- **Focus effect at dose d:** C(live, d) minus C(uncued), the corrected forward focus-following rate (cross-replicate null within each condition).
- **Echo at lag L:** E(L) = C(delayed, L) minus C(uncued), with E(0) = C(live, 1) minus C(uncued).
- **Reproduction attempts:** births plus cap refusals, summed over both worlds, per replicate. Births alone are also reported.
- **Stock memory rho(L):** for each zone-channel, the autocorrelation of its stock across intervals at lag L, computed on the live dose-1 snapshots, averaged over channels and worlds, then over replicates.
- **Surplus at the cap:** the share of zone-channel stocks at the cap (2.5) at interval ends, by dose.

## 3. Primary tests (Holm across the two, one-sided, alpha 0.05)

- **P1 (accursed share).** Per replicate, the least-squares slope of reproduction attempts on log2(d) over d in {1, 2, 4}. One-sided test that the mean slope is greater than 0.
- **P2 (haunt).** Lags with a mean stock memory below 0.05 are identified from the data before the test: the lags in {10, 20} where rho-bar(L) < 0.05. Per replicate, the mean of E(L) over those lags. One-sided test that its mean is greater than 0. If no lag qualifies, P2 is reported as not applicable, and the curve is descriptive.

## 4. Secondary (reported, not gating)

- Births alone across doses (the same slope), and the focus-effect slope over {1, 2, 4} (run 5 found it negative).
- The echo curve E(L) and its correlation with rho(L) across lags.
- The surplus-at-cap share by dose.

## 5. Validity and void rules

- **Determinism:** the live dose-1 run of replicate 0 is repeated; harvest and stock arrays must match. This runs first.
- **Invariants:** acts equal harvest events; the living count changes by births minus deaths from interval 2 (cap refusals do not change it); digits, zones and foci in range.
- A failure of determinism or invariants voids the run.

## 6. Not in this run

The variant engine (test 3 of the programme) and step B.

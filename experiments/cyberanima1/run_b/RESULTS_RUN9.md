# CYBERANIMA-1, run 9: result

**Status:** the test ran to completion (`run9_b.json`, 2 December 2026, 18:16 UTC, 3,614 s). Not registered with the operator. Determinism passed (`determinism_b9.json`, commit b23cb1d), and the invariants held in every condition.

**Two things first.** P1 does not test what it was written to test: its attempts were births, under a population ceiling (§3). P2 is not applicable under the pre-registered rule (§2). The secondary results stand. A corrected run, 9b, is specified in `SPEC_RUN9_A1.md`.

## 1. What the run was for

- **The accursed share (Bataille).** Surplus must be spent, and expenditure beyond use is lost rather than stored. The prediction is that reproduction attempts keep rising after the answer stops rising. The rival is saturation: attempts flatten together with the answer. The population ceiling is where surplus meets a limit.
- **The haunt (cybergothic).** The partner's trace returns in the recipient's focus and fades with delay. The prediction is a residual echo at lags where the field's own memory is gone, so the haunt outlives the stock. The rival is a decaying stock, in which the echo disappears when the stock's memory does.

## 2. What it found

### Expenditure, the answer, and the surplus

| Dose | 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| Focus effect (corrected, live minus uncued) | +0.0069 | +0.0109 | +0.0106 | +0.0078 | +0.0068 |
| Share of field stocks held at the cap (2.5) | 0.050 | 0.049 | 0.073 | 0.185 | 0.224 |
| Attempts, as implemented (equal to births) | 1,381 | 1,904 | 2,992 | 3,026 | 3,019 |

- **The answer peaks and then erodes.** The focus effect rises to dose 0.5 and 1, then falls. Its slope over log2 dose 1 to 4 is −0.0019 (t = −4.5, n = 64, positive in 19 replicates). This is secondary and was not gated. Run 5 found the same negative direction.
- **Surplus accumulates while the answer falls.** The share of field stocks at the cap rises from about 0.05 at doses 0.25 and 0.5 to 0.19 at dose 2 and 0.22 at dose 4. Read in Bataille's terms, past dose 1 the expenditure is no longer turned into response, and it sits at the limit instead. This is a description across five doses. It is not a test.
- **P1 is uninformative (§3).** Attempts plateau from dose 1. The pre-registered slope on attempts is +13.4 per log2 dose (t = 0.84, one-sided p = 0.20, positive in 31 of 64). The plateau is what a ceiling would produce, so it does not decide between expenditure and saturation.

### The echo and the haunt

| Lag | 0 (live, dose 1) | 2 | 5 | 10 | 20 |
|---|---|---|---|---|---|
| Echo (delayed minus uncued) | +0.0106 | +0.0017 | +0.0016 | +0.0017 | +0.0021 |
| SD across replicates | 0.0093 | 0.0056 | 0.0053 | 0.0063 | 0.0059 |
| Stock memory, rho | — | 0.92 | 0.82 | 0.70 | 0.54 |

- **The echo collapses at once.** The timing-specific part of the effect is most of it, and it is gone by lag 2. A flat floor of about 0.002 remains from lag 2 to lag 20, about two to three standard errors above zero, uncorrected.
- **P2 is not applicable.** The pre-registered rule takes lags 10 and 20 only if their stock memory is below 0.05. It is 0.70 and 0.54, so no lag qualifies, and the haunt test could not run. The stock memory never decays in the window, so the test as specified could not distinguish a haunt from a decaying stock.
- **The floor is not yet attributable.** A generic energy effect would also look flat, because each delayed feed carries the same total energy as the live feed. A shuffled-timing arm at the same total feed would separate a haunt from energy. Run 9 has no such arm.

## 3. The defect

- `SPEC_RUN9.md` §2 defines attempts as births plus population-cap events. The engine emits `population_cap` only inside `add_agent` (`legacy_engine.py`, line 204).
- Reproduction reaches the cap through `fission`, which returns before `add_agent` when the population is at `max_agents` (180). A refused reproduction at the cap is silent, so the count never sees it.
- The population did sit at the ceiling. In a development check (`probe_cap_check.json`: eight run-9 live replicates at doses 1 and 4, same seeds), the living count was at 180 in a median of 52 percent of intervals across the 32 worlds. The engine recorded zero population-cap events in all 32.
- Run 9's attempts equal its births exactly, so run 9 measured births. The null on P1 is a null for births under a ceiling.
- The defect was found after P1 had been seen. The correction, run 9b, uses fresh seeds and a counter for refused fissions. Its specification is `SPEC_RUN9_A1.md`.

## 4. What is still open

- P2 needs a lag set in which the stock memory has decayed below 0.05, and run 9 has none. Choosing one is a new pre-registered decision, which I leave to the operator.
- The floor of about 0.002 at lags 2 to 20 needs a shuffled-timing control at the same total feed before it can be read as a haunt.

# CYBERANIMA-1, run 9b: result (registered, SPEC_RUN9_A2.md; sealed; run on Actions, 2 December 2026)

**Status.** The registered run completed (`run9b_b.json`, `determinism_b9b.json`, `ENV9B.txt`, run 46952000833, 21:53 UTC). The determinism gates passed (G1 repeat, G2 non-invasive against run 9, G3 ceiling, G4 invariants). The run is not void. Environment: Python 3.13.18, numpy 2.5.3. Seeds 69001 + 2r and 69002 + 2r, r = 0 to 63.

## 1. Philosophy first

**Accursed share (Bataille).** The gift the feed gives is spent, not stored. Where a surplus cannot be held, it has to be expended, and in this build the expenditure takes the form of reproduction attempts that the ceiling refuses. Run 9b supports this reading. As the dose rises, the field sits at its cap more often (the surplus share at ceiling 90 goes from 0.05 at dose 0.25 to 0.26 at dose 4), and reproduction attempts rise with it (from about 1,400 at dose 0.25 to about 8,400 at dose 4, at ceiling 90). Of the roughly 7,000 extra attempts, about 5,900 are refused by the ceiling, so the surplus is spent into refusal, which is expenditure with no return.

**Connection (Deleuze and Guattari).** The connection is direct and immediate. In the same interval, the partner's harvest raises the recipient's echo of the partner's zone well above the uncued baseline (+0.0093, t = 10.6, positive in 62 of 64 replicates). The flow of the feed is connected to the recipient's next action in the same interval.

**Cybergothic haunt.** The trace of the other outlasts its material substrate, but only at one lag. The stock of the field is forgotten by lag 200 (its memory is 0.009, against 0.92 at lag 2). The residual above the shuffled-timing control survives there (+0.0011, t = 2.21, p = 0.014, positive in 38 of 64). That is a trace-specific residual, not a generic energy floor. It is one lag, at the edge of the grid, and small, so I report it as a trace at one lag, not as haunting across the grid.

## 2. The registered tests

| Test | Result | Verdict under the rule |
|---|---|---|
| P1 at ceiling 90 (attempts slope on log2 dose) | slope 279 (t 3.17, p 0.0008; positive in 44 of 64) | passes Holm |
| P1 at ceiling 180 | slope 154 (t 1.98, p 0.024; positive in 36 of 64) | passes Holm |
| P2 (haunt, residual above the shuffled control, lag 200 only) | +0.0011 (t 2.21, p 0.014; positive in 38 of 64) | passes Holm; applicable (one lag qualifies) |
| P1 at ceiling 360 (control, not gating) | slope 99 (t 1.55, p 0.060) | not significant |

**Verdicts (SPEC_RUN9_A2 §5).** Accursed share: **supported** (P1 at 90 and at 180 both pass Holm). Haunt: **supported** (P2 passes Holm and is applicable). Both verdicts are the registered rule's output; §3 says what they do and do not carry.

## 3. What it does and does not show

- **The accursed share depends on the ceiling.** The attempts slope is largest where the ceiling refuses most, and weakest at 360, where the ceiling binds in 38% of intervals against 51% to 56% at 90 and 180. The control at 360 is not gating and is not significant. So the expenditure shows up as refused surplus only where a limit refuses it. That is the mechanism, and it is worth stating plainly.
- **The haunt rests on one lag.** The rule admits only lags whose stock memory is below 0.05. At lags 50, 100 and 150 the memory is 0.30, 0.13 and 0.055, so those lags carry the stock and cannot test a trace. Lag 200 is the only one admitted, at the top of the grid, and its residual is about 0.3 of the replicate standard deviation.
- **The focus route shows no dose gain.** The focus slope over doses 1, 2 and 4 is negative at all three ceilings (about −0.0015, p near 1). The focus effect is about 0.006 to 0.012 at every dose, not rising with the feed. The run-4 focus measure does not carry the expenditure here.
- **The shuffled control is near zero** (shuffled minus uncued: −0.00036, SD 0.0065), as the design requires.

## 4. Corrections to earlier statements

- Run 9's P1 null was not evidence against the accursed share, because its attempts count missed refused fissions. Run 9b counts them, and P1 now passes at ceilings 90 and 180. I had said that before the run; the result is consistent with it.
- The haunt verdict is "supported" under the rule, but the rule admits one lag. I am not reporting it as a demonstration across lags. The lag-200 result is the single qualifying one, so the test is thin, and a longer grid would be needed to show a trace across lags.

## 5. Next

- Run 9b's verdicts feed no step of the registered programme directly. They are reported as they stand.
- Step B's first branch depends on run 10b, which is still running. Its result will decide whether the zone route can run.

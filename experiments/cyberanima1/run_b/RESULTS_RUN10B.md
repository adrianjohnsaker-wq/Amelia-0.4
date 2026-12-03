# CYBERANIMA-1, run 10b: result (registered, SPEC_RUN10B.md; sealed; run on Actions, 3 December 2026)

**Status.** The registered run completed (run 46973742787, job finished 02:06 UTC): `run10b_b.json`, `determinism_b10b.json`, `ENV10B.txt`. Gates: V1 (the patch matches once) passed; V2 (the variant repeats) passed; G0 (the variant changes the trajectories) passed; V3 (bookkeeping, acts and ranges) passed. The run is not void. Environment: Python 3.13.18, numpy 2.5.3. Seeds 70001 + 2r and 70002 + 2r, r = 0 to 349 (350 replicates, K = 2,000 intervals).

## 1. Philosophy first

**Base materialism (Bataille).** Form follows matter. In the variant, movement weights each exit by its destination's stock, and the recipient's zone follows the partner's harvest. The zone echo sits above its uncued baseline by +0.00044 (t 2.5), and above its shuffled-timing control by +0.00042 (t 3.9). In the base engine, where movement ignores stock, the same echo is absent (−0.00017, t −1.1). The link appears where the build puts it, and nowhere else.

**Flows and connections (Deleuze and Guattari).** The feed is a flow. In the variant, the flow bends the recipient's line toward the zone it fills. The shuffled comparison says the bend depends on when the feed arrives, not only on the feed being present: the echo under live timing exceeds the echo under shuffled timing (t 3.9).

**The primary.** Variant minus base, live minus uncued: **+0.00061**, t = 2.66, one-sided p = 0.004. Matter shapes form in the variant.

## 2. The numbers

| Quantity (350 replicates) | Mean | SD | t | Positive replicates |
|---|---|---|---|---|
| **Primary: variant minus base (live minus uncued)** | **+0.000614** | 0.004317 | **+2.66** (p 0.0041) | 185 of 350 |
| Variant: live minus uncued | +0.000443 | 0.003270 | +2.53 | 192 of 350 |
| Variant: live minus shuffled | +0.000420 | 0.002011 | +3.91 | 203 of 350 |
| Base: live minus uncued | −0.000171 | 0.002993 | −1.07 | 162 of 350 |

Corrected zone means: base live −0.000004, base uncued 0.000166, variant live 0.000454, variant uncued 0.000011, variant shuffled 0.000034.

**Decision (SPEC_RUN10B §5):** "matter shapes form in the variant (primary passes)."

**Step B (SPEC_STEP_B §6 D1).** The first branch applies. The zone route is open, and Step B may run on the variant engine, named as a variant and read as a built other. The Step B run is gated in its code on this result, and its trigger is on the branch.

## 3. What it does and does not show

- **The effect is small.** The primary mean is about one-seventh of the replicate SD.
- **The sign test is weaker than the t-test.** The primary is positive in 185 of 350 replicates (53%). The mean is shifted, not a majority of replicates.
- **The effect is in the variant only.** That is the variant engine, with a stock-weighted walk, and it is not a finding about the base engine, which is blind to stock by construction.
- **The measure is the zone echo** (the recipient's action zone equals the partner's last harvest zone). Step B uses the predictive gain instead, so this result does not settle Step B's measure.
- **Relation to run 10.** Run 10 (64 replicates) reported +0.00053 (p 0.14). Run 10b (350 replicates, fresh seeds) reports +0.00061 (p 0.004). They agree in sign and size, and the larger sample separates them from zero. Run 10's result stands as reported; run 10b is a separate registered test, not a rescue.

## 4. Next

- Step B's run (run 47018195275) is in progress on the branch. Its code refuses to run unless this primary passed, and it does.

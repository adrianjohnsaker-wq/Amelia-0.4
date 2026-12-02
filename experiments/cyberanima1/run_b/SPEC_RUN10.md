# CYBERANIMA-1, run 10: does form follow matter? A variant engine in which zone movement depends on the field

**Status:** written while run 9 is running, before any run 10 result. The variant is an in-memory patch of one line of the engine's movement rule. The engine source in the Orange clone is not modified, and no engine code is copied into the repository.

## 1. The concept (base materialism, Bataille)

Matter is the base; form is what matter does. Here, matter is the field's stock and form is the zone in which agents act. In the base engine, form does not depend on matter: an agent moves by zone-number preference (`1 + 0.2 × zone`, with an inverted option), whatever the stock. So the matter–form link is absent by construction. The test asks: once movement depends on the stock, does the feed (the flow of matter between populations) change where agents act (form)?

- **Prediction (base materialism).** In the variant, the recipient's zones follow the partner's material flow: a zone echo appears. In the base engine it does not.
- **Rival (structural).** The zone echo is absent in both engines, because the feed does not reach the zone.

## 2. The two engines

- **Base:** the engine as it is.
- **Variant:** the movement weight `1 + 0.2 × (9 − to)` (or its inverted form) is replaced by `1 + 0.2 × sum(field[to])`, the total stock of the destination zone over its three channels. Everything else is unchanged: the move probability (0.62), the zone graph, and the weighted mode.
- **Patch.** The source line is matched exactly once; the match count is asserted. The original and patched source hashes are recorded.

## 3. Design (fixed)

- **Seeds:** P = 68001 + 2r and Q = 68002 + 2r, r = 0 to 63 (64 replicates). K = 2,000 intervals.
- **Base engine:** live (dose 1, both directions) and uncued.
- **Variant engine:** live (dose 1), shuffled (feeds from a random earlier interval of the same replicate's variant live run, RNG `Random(7 + r)`), and uncued.
- **Feeds:** as in run 4. The partner's harvest intake is deposited into the recipient's stock in the same zone and channel, with the cap of 2.5.

## 4. Measures

- **Zone echo (primary measure).** A recipient's action in interval k+1 is a hit if its zone equals the partner's most recent harvest zone in interval k. The corrected rate is the observed rate minus the mean over the other replicates' partners within the same engine and condition.
- **Focus echo (secondary).** The run 4 focus-following measure, computed in both engines.

## 5. Primary test (one-sided, alpha 0.05)

DiD_zone = [C_zone(variant live) − C_zone(variant uncued)] − [C_zone(base live) − C_zone(base uncued)]

Greater than 0 means that matter shapes form more in the variant than in the base engine. The per-replicate paired differences are tested with the one-sided t-test.

## 6. Secondary (reported, not gating)

- C_zone(base live) − C_zone(base uncued), expected near 0 by construction.
- C_zone(variant live) − C_zone(variant shuffled): does the zone echo depend on timing?
- The focus-level difference-in-differences, in the same form.

## 7. Gates and validity

- **V1 (patch).** The movement line is matched exactly once. If not, the run is refused.
- **V2 (determinism).** The variant live run of replicate 0 is repeated; zone and focus arrays must match.
- **V3 (bookkeeping and invariants).** In both engines, the living count changes by births minus deaths from interval 2; acts equal harvest events; zones, foci and digits are in range.
- A failure of V2 or V3 voids the run.

## 8. Decision

- "Matter shapes form in the variant" if the primary test is significant with a positive mean.
- Otherwise: "form does not follow matter at this coupling in this variant", reported as not established, never as absent.

## 9. Not in this run

The variant's strength (0.2) is not swept; that would be the next step. Nothing from the Orange line is pushed.

# CYBERANIMA-1, run 10, amendment A1 (made after the first run 10 test, before any valid run 10 result)

**Status:** not registered with the operator. Written on 2 December 2026, after `run10_b_INVALID.json` (18:46 UTC) and before the rerun. The seeds, the measure, the primary test and the gates of `SPEC_RUN10.md` are unchanged except for the gate added in §2.

## 1. The defect

- The first test reported a primary difference in differences of exactly zero in all 64 replicates. The variant's zone curves were identical to the base engine's, to sixteen digits.
- Cause: the variant patched the weighted branch of the walk, `weights = ([1.0] * len(exits) if self.weight_mode == "uniform" else [(1 + 0.2 * (9 - to ...)) ...])`. The digit worlds run with `weight_mode == "uniform"`, so the patched expression was never executed. Two single-process checks confirmed this. The patch was in place, with the expected hash, in the class the worlds use, but the base and variant zone sequences were identical over 300 intervals on seed 68001.
- The gate that was meant to catch this, V2, checks only that the variant repeats itself. It passed. The first run 10 had no gate on whether the variant differs from the base at all.
- The base description in `SPEC_RUN10.md` was also wrong for the engine the runs use. Its walk is not weighted by zone number. It is uniform over the exits, so it is blind to zone number and to stock alike. The base is still field-blind, so the test's logic holds. The description was incorrect.

## 2. The correction

- **The variant.** The uniform branch of the walk is patched in memory, once, and only if the patched line matches exactly once. The weight of each exit becomes `1 + 0.2 * (total stock of the destination)`, in place of `1`. The source file is read and never written. This is form following matter: movement follows the stock a zone holds.
- **Gate G0 (new).** On replicate 0's seeds (68001, 68002) the variant's live zone sequence must differ from the base engine's. A variant that changes nothing is void, not null. Measured before the rerun: the variant run has 7,301 acts against the base's 5,869 over 300 intervals, and the zone sequences differ.
- **Determinism file.** `determinism_b10.json` now records V2 and G0 together. `test` refuses unless both pass.
- **The first result.** `run10_b_INVALID.json` is kept as a record. It is not a result.

## 3. Unchanged

- The seeds 68001 + 2r and 68002 + 2r, r = 0 to 63.
- The zone echo: the recipient's zone equals the partner's most recent harvest zone, corrected by the cross-replicate null, as in `SPEC_RUN10.md`.
- The primary: the difference in differences of the corrected zone echo, variant minus base, live minus uncued, one-sided above zero.
- The shuffled arm, and the bookkeeping check V3.

## 4. What this changes elsewhere

- Step B's engine decision (D1) rested on the wrong description of the base walk. The Step B amendment that records this is `SPEC_STEP_B.md` §12 (amendment A4). The zone-blindness probes (P3 and P3b) measured the zone effect directly and are unaffected.

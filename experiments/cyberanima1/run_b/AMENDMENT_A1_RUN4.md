# Amendment A1 to SPEC_RUN4.md (written after Gate 2 failed on the first 16 isolated pairs; before any new calibration run)

**What happened.** Gate 2 on 16 isolated pairs (seeds 55001 + 2r and 55002 + 2r, r = 0 to 15) gave a forward mean corrected hit rate of −0.00123 (SD 0.00395, t = −1.25). The mean criterion (|mean| < 0.0005) failed; the t criterion (|t| < 2) passed. Under SPEC section 5 that failure stops the test. The record is kept: `gate2_b4.json`.

**Diagnosis (calibration seeds only).** The own-pair hit rate is 0.33354 and the other-pair mean is 0.33477. The difference does not depend on seed distance: the seed-distance groups 1 to 15 give means between 0.33363 and 0.33524 (`gate2_diagnostic_b4.json`). No seed-adjacency structure is visible, so the difference is most likely sampling noise. The standard error of a 16-pair mean is about 0.001, twice the criterion. The mean criterion therefore could not pass at this sample size, even with zero bias. The sample size was the mistake, not the null.

**Change (this amendment).** Gate 2 is repeated on 64 fresh isolated pairs (seeds 55101 + 2r and 55102 + 2r, r = 0 to 63). The criteria are unchanged: |mean| < 0.0005 and |t| < 2. At 64 pairs the standard error of the mean is about 0.0005. The test (96 replicates, seeds 58001 onward) is unchanged, and it runs only if the repeated Gate 2 passes.

**Why this is not tuning.** The new calibration uses seeds that have not been used for any earlier result, and the criteria are the ones already written. Whatever it shows, it is reported.

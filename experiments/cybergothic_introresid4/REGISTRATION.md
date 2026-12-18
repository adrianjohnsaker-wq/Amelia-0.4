# INTRON-RESID-4: is the Chrono cost the count of operations or what each one does? (count-matched exposure)

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 18 December 2026, after the development pilot in DEV_DISCLOSURE.md.

## 1. Question

INTRON-RESID-1 and INTRON-RESID-2 (both sealed and run) place the residual protection of an intact stop codon in the five Chrono operations: necessary (suppress them and the residual goes) and sufficient (run them alone and it appears, +3.4 points [2.2, 4.7]). A ruptured recipient also runs about twice as many Chrono operations as an intact one. The two readings that remain are (a) the gap is a matter of *count*: Chrono operations cost survival and the ruptured recipient runs more of them; (b) *kind*: something about the ruptured recipient's Chrono operations (what they act on, when they fire) costs more per operation.
**If the ruptured recipient is allowed to run only as many Chrono operations as the intact recipient in the same population ran, does it still fare worse?**

## 2. What is frozen

* INTRON-RESID-1's harness, imported unchanged (`../cybergothic_introresid/resid_world.py`, which imports the INTRON-MECH-1 trial and the viral-stop engine files), and INTRON-RESID-2's sealed results file (used by the gate). This seal pins each of those files.
* Added here: `resid4_world.py` (`CapWorld`, a subclass that counts the recipient's executed Chrono operations and suppresses those beyond a cap), `run_resid4.py`, `regress_resid4.py`, `replay_resid4.py`, `analyse_resid4.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection (unchanged):** as INTRON-MECH-1, RESID-1 and RESID-2; no replacement or top-up.
* **Arms (five per population):**
  * `intact_CONLY`: intact stop; every operation except the five Chrono operations suppressed (the dangerous three included). The number of Chrono operations it executes over the 24-unit follow-up is recorded as **n** for the population.
  * `ruptured_CONLY`: ruptured stop (09 to 00), same suppression, no cap (RESID-2's arm).
  * `ruptured_CAP`: the same, but the recipient's first n Chrono operations run and every later Chrono operation is suppressed (that is, the ruptured recipient's exposure is matched in count to the intact recipient's).
  * `intact_ALL`, `ruptured_ALL`: every operation suppressed (ceiling anchors, reported, untested).
  No random draw anywhere. When n is 0 the capped recipient runs no Chrono operation, as in the ceiling arm.
* **Seeds:** 1,800 new seeds 200000001 to 200001800 (about 1,500 eligible expected). Excluded: development seeds 200099901 to 200100020 and every earlier R6, BIRTH-1, MECH-1, RESID-1 and RESID-2 seed.
* **Outcome:** survival of the original recipient at 24 time units, in percentage points.

## 4. Registered claims

Holm step-down at 0.05 over two, two-sided; 20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds shared by all arms, RNG seeded from the SHA-256 of `intron-resid-4-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`:

* **C1 = survival(ruptured, capped) minus survival(ruptured, uncapped).** Matching the count rescues the ruptured recipient.
* **C2 = survival(intact) minus survival(ruptured, capped).** A gap remains at matched count.

**Secondary, with intervals, untested:** P_CONLY = intact minus ruptured uncapped (replicates RESID-2 on new seeds); the share of P_CONLY removed by the cap (C1 over P_CONLY, a point ratio without interval); P_ALL; births (ruptured capped, and uncapped, minus intact); executed Chrono operations by arm; the number of populations in which the cap bound; the number with n = 0.

## 5. Readings fixed in advance

* **C1 supported, C2 not supported:** the cost is a matter of count. Matched in count, the ruptured recipient fares as the intact one. Silence protects here by withholding repetitions of the same operations, not by withholding a different kind.
* **C1 supported, C2 supported:** both. The cap removes part of the gap and a part remains that count does not explain, so something about the ruptured recipient's operations (their operands, their timing, what they act on) costs more.
* **C1 not supported, C2 supported:** count alone does not explain it; the cost is of kind.
* **Neither supported:** inconclusive at this size. A C1 interval that includes both zero and the size of P_CONLY is not evidence of absence.
* P_CONLY not clearly positive: the RESID-2 result did not replicate and nothing else is interpreted.

## 6. Audits

* `regress_resid4.py` (before and after): on the first twelve eligible INTRON-RESID-2 seeds, the CONLY and ALL arms reproduce RESID-2's event-log hashes; a cap of 10**9 reproduces the uncapped ruptured arm; the registered cap leaves the capped arm with at most n Chrono operations executed; a cap of 0 leaves none; and the registered cap binds (capped differs from uncapped) in at least 4 of the 12.
* `replay_resid4.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* n is the intact recipient's *realised* count. A recipient that dies early has run fewer operations, so n is lower when the intact recipient did badly; matching on realised exposure is intended, but it makes the cap depend on the comparison arm's outcome. The cap is by number of operations reached, not by time, so the capped recipient's allowed operations fall earlier than the intact recipient's if it reaches them sooner.
* One engine (the older hybrid), one deadline (24 units), selected encounters only; not the canonical Numogram. The recipient runs only the five Chrono operations in these arms, an artificial organism, as in RESID-2.
* The test cannot say *which* Chrono operations carry the cost; INTRON-RESID-3 looks at that separately.

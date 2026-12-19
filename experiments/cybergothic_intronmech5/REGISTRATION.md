# INTRON-MECH-5: is it the count of forecasts on the R7 graft?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026 (the follow-up to the gap list: "the count cap on the graft"), after the development run in DEV_DISCLOSURE.md.

## 1. Question

INTRON-RESID-4 and INTRON-RESID-5 showed, on the R6 stop codon, that the residual protection follows the *number* of prophecy operations executed: when the ruptured recipient is held to the intact recipient's prophecy count, the gap closes (RESID-5, K2 and K3). INTRON-MECH-3 and INTRON-MECH-4 carried the residual, the Chrono family and the lethality of a failed forecast to the R7 graft, but the count cap has no counterpart there. The graft is the second design, and the only one in which the protection can be tested without the stop-codon edit.
**On the R7 graft, in each topology, with the dangerous operations suppressed: if the founder of a forced-active graft may execute only as many prophecy operations as the founder of the natural graft executed, does it survive as well as the natural founder?** This extends the mechanism of the silent-code finding to the second design and the second topology; it does not re-test whether silence protects.

## 2. What is frozen

* `../cybergothic_intronmech3/mech3_world.py` (INTRON-MECH-3's harness) and everything it imports unchanged (`../cybergothic_intronmech_r7/mech_r7.py` and the frozen CAN-2 engine `../cybergothic_intronmech_r7/engine/`), and INTRON-MECH-3's sealed results files (used by the gate). This seal pins each of them.
* Added here: `mech5_world.py` (`CapBranch`), `run_mech5.py`, `regress_mech5.py`, `replay_mech5.py`, `analyse_mech5.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection and follow-up (unchanged):** a population is eligible when its screen run to time 180 produces a graft; the founder is followed for 48 time units from the dispatch time.
* **Arms per population (three), all with the dangerous operations suppressed (INTRON-MECH-3's D):** `natural_D`, `active_D` (the forced-active graft, uncapped) and `active_PCAP` (the forced-active founder runs its first n prophecy operations; every later one is skipped before its random draw, as a suppressed operation is; the other four Chrono operations are not capped). **n** is the number of prophecy operations the natural graft's founder executed in the same population. When n is 0 the founder executes no prophecy operation. No random draw is added.
* **Topologies:** `hybrid` and `canonical`. **Seeds:** new seeds 212000001 to 212001800 in each topology (about 1,230 eligible in hybrid and 1,270 in canonical expected, from INTRON-MECH-3). Excluded: development seeds 212099901 to 212099930 and every earlier seed range.
* **Outcome:** survival of the founder at 48 time units after dispatch, in percentage points.

## 4. Registered claims

20,000 seed-cluster bootstrap resamples per topology, RNG seeded from the SHA-256 of `intron-mech-5-v1:<topology>`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over four, two-sided** (two claims in each topology):

| id | quantity | meaning |
|---|---|---|
| Q1 | survival(active, capped) minus survival(active, uncapped) | matching the prophecy count rescues the forced-active founder |
| Q2 | P_D = survival(natural) minus survival(active), uncapped | the residual protection, re-measured on new seeds |

**Interval claim (no p-value; met if the 95% bootstrap interval lies wholly inside -1.5 to +1.5 points, a margin below half INTRON-MECH-3's canonical residual):**

* **Q3 = survival(natural) minus survival(active, capped).** No gap remains at matched prophecy count.

**Secondary, with intervals, untested:** survival, forecasts placed, forecast failures, failed-forecast deaths and prophecy executed by arm; populations in which the cap bound; populations with n = 0.

## 5. Readings fixed in advance

* **Q1 and Q2 supported, Q3 met, in a topology:** the count of prophecy operations carries the residual on the graft as on the stop codon: the forced-active founder does as well as the natural one once it runs no more prophecy operations.
* **Q2 supported, Q1 not supported:** a residual exists and a count match does not reduce it at this size; the count account of INTRON-RESID-5 is then not shown to carry to the graft, and the residual may depend on when forecasts fall, not how many.
* **Q2 not supported:** as in INTRON-MECH-3's hybrid topology (+2.1 [-0.1, +4.2]), the residual may be too small to detect at this size, and Q1 and Q3 are read only as descriptions. The topologies are not pooled.
* **Q3 not met** (with Q1 supported): a gap remains at matched count; kind and not only count.
* The capped arm may sit at the survival ceiling (INTRON-MECH-3's suppressed arms did), and a closed gap is then the ceiling as much as the mechanism; this is stated if it applies.

## 6. Audits

* `regress_mech5.py` (before and after, once per topology): on the first 24 eligible INTRON-MECH-3 seeds the natural_D and active_D arms reproduce INTRON-MECH-3's event-log hashes; a cap of 10**9 reproduces active_D; a cap of 0 leaves no prophecy operation executed by the founder; the registered cap leaves at most n; and the cap binds (the capped arm differs from the uncapped) in at least 3 of the 24.
* `replay_mech5.py`: 24 eligible seeds per topology re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One deadline (48 units), selected populations only (those that produce a graft). The founder runs with the dangerous operations suppressed, an artificial organism (as in INTRON-MECH-3 and INTRON-MECH-4).
* n is the natural founder's *realised* prophecy count and depends on the comparison arm's outcome (as in INTRON-RESID-4 and 5); the cap is by number reached, not by time. A third to a half of populations have n = 0 (the natural founder executed no prophecy operation), where the capped founder runs none, so the cap is then an exclusion, not a match.
* The development run (DEV_DISCLOSURE.md) saw the direction of the answer before sealing, at a size too small to read.

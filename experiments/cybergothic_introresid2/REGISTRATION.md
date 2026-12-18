# INTRON-RESID-2: does the Chrono family alone carry the residual protection? (a sufficiency test)

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 18 December 2026, after the development pilot in DEV_DISCLOSURE.md; the cohort runs after the WIRE-1 cohort finishes.

## 1. Question

INTRON-RESID-1 (sealed, run, 738 eligible) found that the residual protection of an intact stop codon, once the three dangerous opcodes are suppressed, is +2.0 points [0.4, 3.7], and that it goes when the five Chrono operations are suppressed too (P_DC −0.1 [−0.7, 0.3]) but not when the five Zino operations are (P_DZ +2.0 [0.8, 3.4]). That is a *necessity* result: take Chrono away and the residual goes. Its second claim (R2, against the all-operations arm) was weak evidence, because with every operation suppressed nearly all recipients survive (730 of 738 in both stop conditions), so P_ALL is a ceiling and R2 says little beyond R1.
**Is Chrono also *sufficient*? If every operation except the five Chrono operations is suppressed (so Chrono is the only family that runs, and the dangerous opcodes stay suppressed), does the intact recipient still outlive the ruptured one? And do the other families, running alone, fail to produce it?**
This replaces the ceiling arm with arms in which something runs, so the contrast cannot be an artefact of a world in which nothing happens. It is a parallel test of the same conclusion by a different route; it does not revisit INTRON-RESID-1's claims.

## 2. What is frozen

* INTRON-RESID-1's harness, imported unchanged: `../cybergothic_introresid/resid_world.py`, which imports the INTRON-MECH-1 trial and the nine viral-stop engine files. Their seals pin them; this seal also pins the hash of each imported file and of INTRON-RESID-1's results file (used by the gate).
* Added here: `resid2_world.py` (adds the sufficiency sets by updating INTRON-RESID-1's set table at run time; no file of INTRON-RESID-1 is changed), `run_resid2.py`, `regress_resid2.py`, `replay_resid2.py`, `analyse_resid2.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection (unchanged):** as INTRON-MECH-1 and INTRON-RESID-1; no replacement or top-up. Report screened, eligible, ineligible.
* **Arms (ten):** {intact stop, ruptured stop (09 to 00)} x five suppression sets applied to the **recipient only** for its 24-unit follow-up (no random draw):
  * **D**: overclock, shrapnel, catastrophe (anchor; INTRON-RESID-1's D);
  * **CONLY**: every operation except the five Chrono operations (freeze, replay, prophecy, delay, recall) is suppressed; only Chrono runs;
  * **ZONLY**: every operation except the five Zino operations (infect, fission, scavenge, timesplice, decoy); only Zino runs;
  * **AONLY**: every operation except invert and corrupt; only those two run;
  * **ALL**: every operation (anchor; the ceiling arm, reported but not tested).
  The dangerous opcodes are suppressed in every arm.
* **Seeds:** 1,800 new seeds 198000001 to 198001800 (about 1,500 eligible expected at INTRON-RESID-1's rate of 738 of 900, giving about twice that study's precision). Excluded: development seeds 198099901 to 198100020 and every earlier R6, BIRTH-1, MECH-1, RESID-1 and REP seed.
* **Outcome:** survival of the original recipient at 24 time units. P_k = survival(intact, k) minus survival(ruptured, k), in percentage points.

## 4. Registered claims

Holm step-down at 0.05 over three, two-sided; 20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds shared by all arms, RNG seeded from the SHA-256 of `intron-resid-2-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`:

* **S1 = P_CONLY.** The Chrono family alone reproduces a protection of the intact stop over the ruptured one.
* **S2 = P_CONLY minus P_ZONLY.** Specificity against the Zino family.
* **S3 = P_CONLY minus P_AONLY.** Specificity against invert and corrupt.

**Secondary, with intervals, untested:** P_D, P_ZONLY, P_AONLY, P_ALL; P_CONLY minus P_D (whether Chrono alone gives as much as everything non-dangerous running); ruptured-minus-intact births per set; executed and suppressed operation counts by arm and operation; meltdown deaths.

## 5. Readings fixed in advance

* **S1 supported, S2 and S3 supported:** the Chrono family is sufficient and the others are not. Together with INTRON-RESID-1 (necessary, and not the volume of operations suppressed) this puts the residual in the Chrono family by two independent routes. We do not say which Chrono operation, nor whether the cost is the operations themselves or what they do to the recipient's own time and memory.
* **S1 supported, S2 or S3 not supported:** Chrono alone reproduces a protection, but so does another family; the specificity that INTRON-RESID-1's R3 suggested is not confirmed in this route.
* **S1 not supported:** the Chrono family is necessary (INTRON-RESID-1) but not shown sufficient; the residual may need an interaction between families. The study does not weaken INTRON-RESID-1's result.
* **Zino-only and Amphi-only arms may sit at ceiling.** In the pilot every recipient survived in both stop conditions in those arms (104 of 104), so P_ZONLY and P_AONLY were exactly 0 with no interval. That is a real null, not a masked one: it says those families, running alone, do not kill the recipient even when it is ruptured. It limits what S2 and S3 can say beyond S1, and they are written as specificity claims for that reason.
* The pilot saw P_CONLY larger than P_D (+6.7 against +1.0 in 104 recipients); no reading here depends on that.

## 6. Audits

* `regress_resid2.py` (before and after): on the first twelve eligible INTRON-RESID-1 seeds the D and ALL arms reproduce INTRON-RESID-1's event-log hashes; in CONLY only Chrono operations are executed, in ZONLY only Zino, in AONLY only invert and corrupt; the dangerous operations are never executed in any arm; CONLY differs from D in at least six of the twelve.
* `replay_resid2.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One engine (the older hybrid), one deadline (24 units), selected encounters only; not the canonical Numogram. Suppression is a research intervention and removes operations everywhere in the recipient's genome, not only in the intron.
* A recipient that runs only one family is an artificial organism. Sufficiency here means that the family produces the intact-versus-ruptured gap *in that artificial setting*, not that in the unmodified ecology the family is the only channel.
* The test does not separate the five Chrono operations from one another, and does not separate the cost of running them from the *count* of times they run (a ruptured recipient runs about twice as many). A count-matched or single-operation follow-up would be a further study.
* The population around the recipient still runs everything; the families are suppressed for the recipient only.

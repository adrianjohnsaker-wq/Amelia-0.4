# INTRON-RESID-1: where does the residual protection of silent introns come from?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 18 December 2026, after the development pilot described in section 7 (WIRE-1) or DEV_DISCLOSURE.md (INTRON-RESID-1).

## 1. Question

INTRON-MECH-1 (sealed, run, 505 eligible recipients) found that suppressing the three dangerous opcodes (overclock, shrapnel, catastrophe) removes 58-61% of the R6 protection of an intact stop codon, **and leaves a residual of +3.6 [1.2, 6.1] (ruptured) and +4.4 [1.8, 6.9] (active) points** that the dangerous opcodes do not explain. The silence finding stands on R4, R6 and R7; this study extends it to the part of its mechanism that INTRON-MECH-1 left open.
**With the dangerous opcodes already withheld, does the remaining intact-versus-ruptured gap run through the recipient's other operations, and which family carries it?**

## 2. What is frozen

* The INTRON-MECH-1 trial, imported unchanged from `../cybergothic_intronmech/` (its `engine/`, `mech_world.py` and `stop_trial` selection). Its own seal pins those files; `SEALED_REGISTRATION_SHA.txt` here additionally pins the hash of each imported file.
* Added here: `resid_world.py` (`ResidWorld`, graded suppression sets), `run_resid.py`, `regress_resid.py`, `replay_resid.py`, `analyse_resid.py`, `run_cohort.sh`, this file and `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection (unchanged):** as INTRON-MECH-1; no replacement or top-up. Report screened, eligible, ineligible.
* **Arms (14):** each eligible population is forked at the selected action into {intact stop, ruptured stop (09 to 00)} x seven suppression sets applied to the **recipient only** for its 24-unit follow-up (no random draw; foraging, metabolism and heat decay untouched):
  * **N**: none (INTRON-MECH-1's execute arm);
  * **D**: overclock, shrapnel, catastrophe (INTRON-MECH-1's suppress arm);
  * **DF**: D plus fission; **DZ**: D plus the five Zino operations (infect, fission, scavenge, timesplice, decoy); **DC**: D plus the five Chrono operations (freeze, replay, prophecy, delay, recall); **DA**: D plus invert and corrupt;
  * **ALL**: every one of the fifteen operations.
* **Seeds:** 900 new seeds 195000001 to 195000900 (about 770 eligible expected at the pilot's rate of 103 of 120; a forecast, not a power calculation). Excluded: development seeds 195099901 to 195100020 and every earlier R6, BIRTH-1, MECH-1 and REP seed.
* **Outcome:** survival of the original recipient at 24 time units. P_k = survival(intact, k) minus survival(ruptured, k), in percentage points, for each set k.

## 4. Registered claims

**Holm step-down at 0.05 over three, two-sided; 20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds shared by all arms, RNG seeded from the SHA-256 of `intron-resid-1-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`:**

* **R1 = P_D** (the INTRON-MECH-1 residual replicated on new seeds, with the sets built to be read against each other).
* **R2 = P_D minus P_ALL** (the residual runs through the recipient's non-dangerous operations).
* **R3 = P_D minus P_DC** (the residual runs through the Chrono family).

**Secondary, reported with intervals, untested for multiplicity:** P_N, P_DF, P_DZ, P_DA; P_D minus P_DZ, P_DF, P_DA; ruptured-minus-intact births under each set; executed and suppressed operation counts by arm and by operation; meltdown deaths.

## 5. Readings fixed in advance

* **R2 is nearly uninformative by construction, and is disclosed as such.** With every operation suppressed the recipient does almost nothing; in the pilot 102 of 103 recipients survived in both stop conditions, so P_ALL is about 0 (a ceiling) and R2 equals P_D. R2 can be supported only if R1 is. It is kept as a floor check that the residual is not a property of the stop codon that survives total inaction. It is not evidence about mechanism.
* **R3 is the mechanism claim, and it was chosen after the pilot.** The pilot (103 eligible; development data, not confirmatory) showed the residual disappearing when the Chrono family is suppressed (P_DC -1.0 [-2.9, 0.0]; P_D minus P_DC +5.8 [1.9, 10.7]) and not when the Zino family is (P_D minus P_DZ +2.9 [-1.9, 7.8]). R3 was therefore written for Chrono rather than Zino, and this registration is not blind to that. The Zino contrast stays as a secondary and its pilot value is disclosed.
* R1 and R3 supported, P_DC interval contains zero: the residual is carried by the Chrono family (freeze, replay, prophecy, delay, recall), the family that works on the recipient's own time and memory. Silence protects by withholding both heat (MECH-1) and temporal operations (this study). We do not say which Chrono operation.
* R1 supported, R3 not supported: the residual replicates but its channel is not shown to be the Chrono family; it may be spread across families or sit outside the operations altogether.
* R1 not supported: the residual of INTRON-MECH-1 does not replicate and nothing else here is interpreted.
* A ruptured recipient executes two to three times as many non-dangerous operations as an intact one (pilot). That is part of what silence withholds; it does not by itself show those operations are harmful.

## 6. Audits

* `regress_resid.py` (before and after the cohort): the N arms reproduce INTRON-MECH-1's execute arms and the D arms its suppress arms (event-log hashes) on the first twelve eligible INTRON-MECH-1 seeds; the ALL arms execute no operation; operations suppressed in DF, DZ, DC, DA lie within their sets; ALL differs from D in at least six of the twelve.
* `replay_resid.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One engine (the older hybrid), one deadline (24 units), selected encounters only; not the canonical Numogram. Suppression is a research intervention, not a naturally occurring state, and removes operations everywhere in the recipient's genome, not only in the intron.
* Suppressing a whole family cannot separate the family's effect on the recipient from its effect on the surrounding population, since the recipient's neighbours still run theirs.
* The sets are cumulative on D, so a family's effect is measured against D, not in isolation.

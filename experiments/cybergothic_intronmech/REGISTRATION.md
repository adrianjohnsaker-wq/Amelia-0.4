# INTRON-MECH-1: is the protection of silent introns carried by the dangerous opcodes they withhold?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file.** As with the other CyberGothic records, the record is a public GitHub commit, not an RFC 3161 timestamp. This registration was reworded before sealing (sections 1 and 5 only, to state the purpose as extending the silent-code finding to its mechanism; no design, claim or rule changed). Its companion INTRON-MECH-2 (the R7 graft, both topologies) had already been run and found that most of the silent graft's protection runs through the three dangerous opcodes; that result is known to the analyst and is disclosed here, so this cohort replicates the question on the R6 design and does not discover it.

## 1. Question

R6 and BIRTH-1 showed that a recipient whose intron keeps its stop codon survives better than one whose stop is ruptured or whose introns are read as active (about +8 to +10 points at 24 time units). The design shows that running the body costs survival. It cannot say *why*: running the body does many things, and the engine's only heat sources are three Amphi opcodes (overclock, shrapnel, catastrophe).
**If the dangerous opcodes the recipient would run are suppressed, does the intact-versus-ruptured (and intact-versus-active) gap disappear?** This is the mechanism test R4 received in R4-REP (there the slide advantage fell from 17.7 to 6.0 points). The silence effect itself is already established (R4, R6, R7; four sealed replications); this test extends it to its mechanism on the R6 design, as INTRON-MECH-2 does on the R7 graft, and identifies the channel through which silence protects.

## 2. What is frozen

* The R6 / BIRTH-1 trial, **unchanged**: `engine/` holds the nine source files of the viral-stop evidence bundle (`stop_trial.py`, `pilot_stop_screen.py`, `digit_world.py`, `legacy_engine.py`, `reactor.py`, `portable.py`, `assemblage.py`, `adaptive.py`, `storage.py`), copied from `CYBERGOTHIC_FOLLOWUP_SOURCES_2026-12-08.zip` on `origin/research/cybergothic-closed-furnace-20261207` (decoded ZIP SHA-256 `3e31ae39f1958306e4882bac7eaf19853d0e3186d214b133fa5647e11c247efc`). Hashes of every file are in the seal.
  This is the older hybrid zone-role engine, as in R6 and BIRTH-1. A canonical-Numogram version has not been built and is outside the claim.
* Added here (hashes in the seal): `mech_world.py` (one subclass, `MechWorld`, that adds the suppression factor), `run_mech.py`, `regress_mech.py`, `replay_mech.py`, `analyse_mech.py`, `birth1_reduced.json` (the public BIRTH-1 seed data, SHA-256 `2edd8bf322157ea29227abfe398ae387cafbfc7ee2d01816c6356e4ac4e5b28c`), `run_cohort.sh`, this file.

## 3. Design

* **Selection (unchanged):** run each population with the original screen and take the first natural direct infection that puts three viral digits inside a recipient's intron such that all three digits switch from silent to active when the stop is ruptured (`stop_trial.select_event`, deadline 150 time units). Selection is made before any branch exists. Report screened, eligible and ineligible counts. No replacement or top-up.
* **Arms (six):** the world is forked at the selected action into {intact stop, ruptured stop (09 to 00), recipient reads its introns as active} x {dangerous opcodes executed, dangerous opcodes suppressed}. The three stop conditions are R6's transfer arms exactly.
* **Suppression:** from the contact onward, whenever the *recipient* is about to execute overclock, shrapnel or catastrophe (and the interpreter is not already treating the action as a silent no-op), the operation is skipped. The action's foraging, metabolism, heat decay and all other rules are untouched; no random number is drawn. This is the same suppression R4-REP used. It is applied to the recipient only, not to its descendants, other agents or the viral donor, and to the recipient's whole 24-unit follow-up (not to one action).
* **Seeds:** 600 new seeds 188000001 to 188000600. Excluded and disclosed: development seeds 188099901 to 188099940, all earlier R6, BIRTH-1 and REP seeds. At BIRTH-1's eligibility rate (262 of 300) about 525 are expected to be eligible; this is a forecast, not a power calculation.
* **Outcome:** survival of the original recipient at 24 time units after the contact (descendants do not count). Secondary: meltdown deaths of the recipient, lineage births, number of dangerous opcodes executed and suppressed, by arm.
* All six arms of a seed share the same pre-contact state and the same future environment signals (asserted, as in R6).

## 4. Registered claims and rules

Protection P = survival(intact) minus survival(ruptured or active), in percentage points, with the dangerous opcodes executed (P_exec) or suppressed (P_supp).
**Co-primary, two-sided, Holm step-down at 0.05 over two:**

* **X_ruptured = P_exec(ruptured) minus P_supp(ruptured).**
* **X_active = P_exec(active) minus P_supp(active).**

X > 0 supported means suppression removes part of the protection: the dangerous opcodes carry part of the cost of running the body. 20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds used for every arm, RNG seeded from the SHA-256 of the label `intron-mech-1-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))` for each X; unadjusted 95% and Bonferroni 97.5% percentile intervals reported.

**Secondary (reported with intervals, not tested for multiplicity):** P_exec and P_supp for both stop conditions (the first replicates R6 and BIRTH-1 on new seeds; the second is the *residual* protection once the dangerous opcodes are gone); the share of protection removed, 1 minus P_supp over P_exec; the effect of suppression within each stop condition; meltdown deaths and lineage births by arm and the ruptured-minus-intact births contrast under each condition; counts of opcodes executed and suppressed.

## 5. Readings fixed in advance

* X supported and P_supp interval contains zero: the cost of running the body is carried by the dangerous opcodes. Silent code protects by withholding heat-raising operations. It does not follow that silence has no other value in the engine; the other value is not shown here.
* X supported and P_supp interval clear of zero: part of the protection is carried by the dangerous opcodes and part by something else the body does (for example the foraging and movement that the body's other opcodes change). We do not identify that part.
* X not supported: this design does not show that the dangerous opcodes carry the protection on the R6 design. The silence effect (P_exec) stands on its own replications either way. An interval that includes both zero and +10 points is inconclusive, not evidence of absence.
* If P_exec is not clearly positive, the replication of R6 failed and nothing else here is interpreted.

## 6. Audits

* `regress_mech.py` (before and after the cohort): with suppression off the harness reproduces `stop_trial.run_seed` event-log hashes in the three transfer arms for the first 40 BIRTH-1 seeds, and the public BIRTH-1 survival and lineage births; with suppression on no dangerous opcode of the recipient is executed.
* `replay_mech.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run byte-identical.
* The raw results file is hashed in the report. The reduced data and analysis are public in this directory.

## 7. Limits, stated now

* One engine (the older hybrid), one deadline (24 units), selected encounters only (a natural infection that lands inside an intron and flips three digits from silent to active). The result does not extend to introns that are never hit by a virus, to other transfers, or to the canonical Numogram.
* Suppression removes the three dangerous opcodes everywhere in the recipient's genome, including genes that it would otherwise run in the intact condition. The design therefore compares conditions *within* suppression and the *difference* of those gaps; it does not isolate the intron's own dangerous digits from the recipient's others.
* Suppression is a research intervention that makes the recipient's heat sources inert. It is not a naturally occurring state, and the recipient remains exposed to heat from other agents' actions (shrapnel by neighbours).
* This does not test the chance baseline of intron formation (R5) or whether introns evolve to protect; it tests the cost side of running one.
* Same analyst, same code: replay is reproducibility, not independence.

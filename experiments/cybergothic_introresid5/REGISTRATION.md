# INTRON-RESID-5: is the prophecy wager the mechanism? (a causal test: nonlethal failure, prophecy-only count match, alternative rupture edit)

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026, after the development pilot in DEV_DISCLOSURE.md.

## 1. Question

INTRON-RESID-1 to 4 place the residual protection of an intact stop codon (what remains once the three dangerous operations are suppressed) in the Chrono family, in prophecy within it (RESID-3), and in the count of operations executed (RESID-4). Two post-hoc audits (`../cybergothic_introresid3/post_hoc/`) describe how: prophecy is a wager (a forecast that kills its owner if it expires unmet, costing 0.4 energy to place), every death that prophecy accounts for is a failed forecast, and a ruptured recipient places about twice as many forecasts because rupture lets about 60% more of its actions run, at an unchanged share of digits that decode to prophecy. Nothing so far has *intervened on the lethality*, and the count-match of RESID-4 matched Chrono operations as a family, not prophecy alone. The rupture used throughout (09 to 00) also turns the stop's own two digits into running code.
**(a) If a failed forecast no longer kills its owner, does the intact stop still protect? (b) If the ruptured recipient may run only as many prophecy operations as the intact one ran, with the other four Chrono operations free, does it still fare worse? (c) Does a different rupture edit (09 to 90) give the same survival as 09 to 00?**

## 2. What is frozen

* INTRON-RESID-1's harness, imported unchanged (`../cybergothic_introresid/resid_world.py`, which imports the INTRON-MECH-1 trial and the viral-stop engine files), and INTRON-RESID-4's sealed results file (used by the gate). This seal pins each of those files.
* Added here: `resid5_world.py` (`WagerWorld`, a subclass with three research interventions, below), `run_resid5.py`, `regress_resid5.py`, `replay_resid5.py`, `analyse_resid5.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.
* `WagerWorld.infect` repeats `TrialWorld.infect`'s contact logic with a different stop-codon rewrite in the ALT arm only (it is a copy, not an import, because the original hard-codes 00); every other arm calls the frozen code.

## 3. Design

* **Selection (unchanged):** as INTRON-MECH-1, RESID-1 to 4; no replacement or top-up.
* **Suppression (every arm):** the five Chrono operations run; every other operation, the dangerous three included, is suppressed (INTRON-RESID-2's CONLY set).
* **Arms (six per population; the last only where it applies):**
  * `intact_CONLY`, `ruptured_CONLY`: the RESID-2 and RESID-4 arms. The number **n** of prophecy operations the intact recipient executes over the 24-unit follow-up is recorded.
  * `intact_NOKILL`, `ruptured_NOKILL`: the same, except that a forecast of the recipient that expires unmet is removed and logged (`prophecy_failure`, `lethal=False`) and does not kill its owner. The 0.4-energy stake is still paid when the forecast is placed; a success is unchanged; forecasts of other hosts are unchanged. Applies to the recipient only, after the contact.
  * `ruptured_PCAP`: the ruptured recipient runs its first n prophecy operations; every later prophecy operation is skipped before its random draw, as a suppressed operation is. The other four Chrono operations are not capped. When n is 0 the recipient runs no prophecy operation.
  * `ruptured_ALT`: the stop codon is rewritten 09 to 90 (signature kept) instead of 09 to 00. Run only where, after the edit and the insertion, all three transferred digits decode as active; where they do not, the arm is absent for that population and the population is excluded from the K4 comparison only.
  No random draw is added anywhere.
* **Seeds:** 3,600 new seeds 201000001 to 201003600 (about 3,000 eligible expected). Excluded: development seeds 201099901 to 201100020 and every earlier R6, BIRTH-1, MECH-1 and RESID seed.
* **Outcome:** survival of the original recipient at 24 time units, in percentage points.

## 4. Registered claims

20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds shared by all contrasts, RNG seeded from the SHA-256 of `intron-resid-5-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`.

**Holm step-down at 0.05 over two, two-sided:**

* **K1 = (survival(intact) minus survival(ruptured)) in the standard arms, minus the same gap in the NOKILL arms.** Removing the lethality removes part of the gap.
* **K2 = survival(ruptured, prophecy capped) minus survival(ruptured, uncapped).** Matching the prophecy count alone rescues the ruptured recipient.

**Interval claims (no p-value; met if the 95% bootstrap interval lies wholly inside -1.5 to +1.5 percentage points, a margin set at under half the RESID-2 gap of +3.4):**

* **K3 = survival(intact) minus survival(ruptured, prophecy capped).** No gap remains at matched prophecy count.
* **K4 = survival(ruptured, 09 to 90) minus survival(ruptured, 09 to 00), on the populations in which the ALT arm ran.** The finding does not depend on the particular rupture edit.

**Secondary, with intervals, untested:** P_CONLY = intact minus ruptured (replicates RESID-2 and RESID-4 on new seeds); G_NOKILL = intact minus ruptured in the NOKILL arms; the share of P_CONLY removed by NOKILL and by the cap (point ratios without interval); the within-stop effect of NOKILL (intact and ruptured separately); intact minus ruptured-ALT on the ALT populations; births; forecasts placed, failed and failed-prophecy deaths by arm; prophecy operations executed by arm; populations in which the cap bound; populations with n = 0; ALT populations.

## 5. Readings fixed in advance

* **K1 supported, K2 supported, K3 met:** the wager is the mechanism, in the sense the paper describes. Failure's lethality carries part of the gap, matching prophecy count alone closes it, and no gap remains at matched prophecy count. (Whether lethality carries *all* of the gap is read from G_NOKILL, secondary.)
* **K1 not supported, K2 supported:** the count of prophecy operations matters but not through death at the end of a failed forecast; the cost is the stake, or what a standing forecast does to the host. The wager reading in the paper would then be revised: the loss is the stake and not the lethality.
* **K1 supported, K2 not supported:** lethality carries part of the gap but a prophecy count match does not rescue the recipient; the cost depends on when or where the forecasts fall and not on how many.
* **Neither supported:** inconclusive at this size. A K1 or K2 interval that includes both zero and the size of P_CONLY is not evidence of absence.
* **K3 not met** (with K2 supported): a gap remains at matched prophecy count; kind and not only count.
* **K4 not met:** the size of the rupture effect depends on the edit; the paper's reading of the stop codon as protective would be limited to this edit. **K4 met:** the finding does not depend on the exposed `00`.
* P_CONLY not clearly positive: the RESID-2 and RESID-4 result did not replicate on these seeds and nothing else is interpreted.

## 6. Audits

* `regress_resid5.py` (before and after): on the first 24 eligible INTRON-RESID-4 seeds, intact_CONLY and ruptured_CONLY reproduce RESID-4's event-log hashes; no recipient dies by failed prophecy in either NOKILL arm, and where the matching standard arm had no failed forecast of the recipient the NOKILL arm reproduces its hash; a cap of 10**9 reproduces ruptured_CONLY; a cap of 0 leaves no prophecy operation executed; the registered cap leaves at most n; the stop digits in each arm are 09, 00 or 90 as registered and the ALT arm is present exactly where the edit opens the transferred digits; NOKILL binds (differs from the standard arm) in at least one of the 24 for each stop, and the cap binds in at least 3 of 24.
* `replay_resid5.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* NOKILL removes the lethality of the recipient's own failed forecast, and not the cost of other hosts' forecasts, and not the stake. It is a research intervention, not a change to the ecology.
* n is the intact recipient's *realised* prophecy count (as in RESID-4, it depends on the comparison arm's outcome). The cap is by number reached, not by time.
* The ALT edit is one alternative among many (09 to 90 also changes the digits the host executes, 9 and 0 instead of 0 and 0). K4 tests that this change does not matter, not that no edit matters. About a quarter of populations do not open under it.
* One engine (the older hybrid), one deadline (24 units), selected encounters only; not the canonical Numogram. The recipient runs only the five Chrono operations, an artificial organism, as in RESID-2 to 4.
* The development run (DEV_DISCLOSURE.md) showed the direction of the answer before sealing.

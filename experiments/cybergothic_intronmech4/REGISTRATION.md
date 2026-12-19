# INTRON-MECH-4: does lethality carry the residual protection on the R7 graft?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026 (item 2 of the follow-up list), after the development run in DEV_DISCLOSURE.md.

## 1. Question

INTRON-RESID-5 showed, on the R6 stop codon in the hybrid engine, that the prophecy wager is causal: when a failed forecast does not kill its owner, the protection of an intact stop over a ruptured one disappears (+3.4 points [+2.6, +4.3] difference of gaps), and the count and lethality of forecasts, not the edit, carry it. INTRON-MECH-3 carried the family-level steps (the residual, the Chrono operations) to the R7 graft in both topologies, but dropped the non-fatal arm for running time, so whether *lethality* carries the residual on the graft was not tested.
**On the R7 graft, in each topology, with the dangerous operations suppressed: is the natural graft's protection over a forced-active graft reduced when a failed forecast of the founder is non-fatal?** This extends the mechanism of the silent-code finding to the second design and the second topology; it does not re-test whether silence protects.

## 2. What is frozen

* `../cybergothic_intronmech3/mech3_world.py` (INTRON-MECH-3's harness) and everything it imports unchanged (`../cybergothic_intronmech_r7/mech_r7.py` and the frozen CAN-2 engine `../cybergothic_intronmech_r7/engine/`), and INTRON-MECH-3's sealed results files (used by the gate). This seal pins each of them.
* Added here: `mech4_world.py` (`NoKillBranch`), `run_mech4.py`, `regress_mech4.py`, `replay_mech4.py`, `analyse_mech4.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection and follow-up (unchanged):** a population is eligible when its screen run to time 180 produces a graft; the founder is followed for 48 time units from the dispatch time.
* **Arms per population (four):** the graft is natural or forced-active, crossed with `D` (overclock, shrapnel and catastrophe skipped by the founder: INTRON-MECH-3's D) and `DNK` (D, and a forecast of the founder that expires unmet is removed and logged but does not kill it; the 0.4 energy stake is still paid at the forecast). The factor applies to the founder only and draws no random number.
* **Topologies:** `hybrid` and `canonical`. **Seeds:** new seeds 210000001 to 210001500 (hybrid) and 210000001 to 210001800 (canonical); the eligible counts are expected near INTRON-MECH-3's (1,024 and 1,267). Excluded: development seeds 210099901 to 210099920 and every earlier seed range.
* **Outcome:** survival of the founder at 48 time units after dispatch, in percentage points.

## 4. Registered claims

P_k = survival(natural graft) minus survival(forced-active graft) under set k, per population. 20,000 seed-cluster bootstrap resamples per topology, RNG seeded from the SHA-256 of `intron-mech-4-v1:<topology>`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over four, two-sided** (two claims in each topology):

| id | quantity | meaning |
|---|---|---|
| N1 | P_D | the residual protection under D, re-measured on new seeds |
| N2 | P_D minus P_DNK | lethality of a failed forecast carries part of that residual |

**Secondary, with intervals, untested:** P_DNK; survival, meltdown deaths, forecasts placed, forecast failures (lethal and non-lethal), failed-forecast deaths and prophecy executed by arm.

## 5. Readings fixed in advance

* **N1 and N2 supported in a topology:** the wager account of INTRON-RESID-5 holds on the R7 graft there: the residual is carried by the lethality of failed forecasts, not only by their count.
* **N1 supported, N2 not supported:** a residual exists and removing lethality does not reduce it at this size. This does not say lethality is irrelevant (the interval for N2 is read against the size of the residual); the R6 account is then not shown to carry to the graft.
* **N1 not supported:** as INTRON-MECH-3 found in the hybrid topology (+2.1 [−0.1, +4.2]), the residual may be too small to detect at this size, and N2 is read only as a description. The topologies are not pooled.
* The DNK arms may sit at the survival ceiling (INTRON-MECH-3's DC arms did); a reduction of P_DNK to zero is then the ceiling as much as the mechanism, as with INTRON-RESID-5's non-fatal arms, and is stated so.

## 6. Audits

* `regress_mech4.py` (before and after, once per topology): on the first 12 eligible INTRON-MECH-3 seeds, the D arms reproduce INTRON-MECH-3's event-log hashes; the founder never dies of a failed forecast in a DNK arm; the DNK arm differs from its D arm when a non-lethal failure was recorded and is identical to it when none was (event hash); at least one non-lethal failure is recorded (further eligible seeds, up to 60, are used if the first 12 have none).
* `replay_mech4.py`: 24 eligible seeds per topology re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One deadline (48 units), selected populations only (those that produce a graft). The founder runs with the dangerous operations suppressed, an artificial organism (as in INTRON-MECH-3).
* The non-fatal arm removes the death but not the stake (0.4 energy per forecast), so a founder that forecasts often still pays; the intervention tests lethality, not cost.
* Only the lethality factor is tested here; the cap and alternative-edit interventions of INTRON-RESID-5 have no counterpart on the graft.
* The development run saw the direction of the answer before sealing.

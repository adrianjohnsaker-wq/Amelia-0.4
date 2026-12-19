# INTRON-RESID-6: the R6 stop codon and its mechanism in the canonical Numogram

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026 (item 3 of the follow-up list), after the development run in DEV_DISCLOSURE.md.

## 1. Question

The R6 design (a natural infection into a host's closed intron, with the intron's stop kept or ruptured) and everything built on it (INTRON-MECH-1, INTRON-RESID-1 to 5 and the audits) were run in the older hybrid engine. R7 and INTRON-MECH-3 carry the finding to the canonical (CCRU) Numogram, but with a different design (a grafted segment, not a stop codon). So the R6 intervention itself and its mechanism chain have never been run in the canonical topology.
**In the canonical Numogram: (1) does keeping the stop codon protect the recipient; (2) does a residual protection remain once the dangerous operations are suppressed; (3) do the Chrono operations carry it; (4) does prophecy alone give protection?** This extends the silent-code finding to a second topology on the original design; it does not re-test whether silence protects in the hybrid engine.

## 2. What is frozen

* The CAN-2 engine `../cybergothic_intronmech_r7/engine/` (topology from `CG_TOPOLOGY`), and `../cybergothic_intronmech/engine/stop_trial.py` (the R6 trial: selection of a natural infection into a vulnerable intron, rupture of the stop, 24-unit follow-up), imported unchanged. `../cybergothic_introresid/results/introresid1.json.xz` is used by the gate. This seal pins each of them.
* Added here: `resid6_world.py`, `run_resid6.py`, `regress_resid6.py`, `replay_resid6.py`, `analyse_resid6.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Trial (unchanged):** the screen run of each seed to model time 180 selects the first natural infection into a vulnerable intron (as INTRON-RESID-1); the recipient is the target; follow-up 24 time units after the contact.
* **Arms per population (eight):** stop `intact` or `ruptured` (the 09 made 00, signature kept) crossed with the recipient's operation set after the contact: `N` none; `D` overclock, shrapnel and catastrophe skipped; `DC` D plus freeze, replay, prophecy, delay and recall; `PROPH` every operation except prophecy. The skip is the R4-REP rule (skipped before its random draw when the recipient is about to execute it and the interpreter is not already treating the action as a silent no-op); no random draw is added.
* **Topology:** canonical (`CG_TOPOLOGY=canonical`). The hybrid topology is run only by the gate, to show that this harness reproduces INTRON-RESID-1's sealed event-log hashes.
* **Seeds:** 3,000 new seeds 208000001 to 208003000 (about 2,700 eligible expected). Excluded: development seeds 208099901 to 208099940 and every earlier range.
* **Outcome:** survival of the recipient at 24 time units after the contact, in percentage points.

## 4. Registered claims

P_k = survival(intact) minus survival(ruptured) under set k, per population. 20,000 seed-cluster bootstrap resamples, RNG seeded from the SHA-256 of `intron-resid-6-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over four, two-sided:**

| id | quantity | meaning |
|---|---|---|
| C1 | P_N | the stop codon protects in the canonical Numogram |
| C2 | P_D | a residual protection remains under the dangerous-operation suppression |
| C3 | P_D minus P_DC | the Chrono operations carry part of the residual (necessity) |
| C4 | P_PROPH | prophecy alone gives protection (sufficiency) |

**Secondary, with intervals, untested:** P_DC; births (ruptured minus intact) by set; survival, meltdown deaths, forecasts placed, forecast failures and operations executed by arm.

## 5. Readings fixed in advance

* **C1 supported:** the R6 finding holds in the canonical Numogram. C2 to C4 supported: so does the mechanism chain (residual, Chrono, prophecy) found in the hybrid engine.
* **C1 supported, C2 not supported:** the stop's protection in the canonical Numogram is the dangerous operations not running and nothing measurable beyond; the hybrid residual does not carry over at this size. C3 and C4 are then descriptions only.
* **C1 not supported:** the stop codon does not protect at this size in this topology; this would be reported at the same prominence, as a limit on the paper's claim that the R6 finding is topology-independent.
* **C2 supported, C3 not:** a residual exists and the Chrono family does not carry it on this topology. The topologies differ in which operations belong to the Chrono family (canonical: by the CCRU class of the zone pair), so a different split is not surprising and would be stated.
* Nothing here is pooled with the hybrid results.

## 6. Audits

* `regress_resid6.py`, before and after, in each topology. Hybrid: on the first 12 eligible INTRON-RESID-1 seeds the N, D and DC arms reproduce INTRON-RESID-1's event-log hashes. Both: DC arms execute no Chrono or dangerous operation; PROPH arms execute nothing but prophecy; D arms suppress nothing outside the dangerous three; the stop changes the trajectory in at least 8 of 12 populations and PROPH differs from D in at least 8 of 12.
* `replay_resid6.py`: 24 eligible seeds re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One deadline (24 units), selected populations only (those with a natural infection into a vulnerable intron before time 180), as INTRON-RESID-1.
* A recipient running only the operations its set allows is an artificial organism (as in RESID-2 to 4). The non-fatal-failure and cap interventions of INTRON-RESID-5 are not repeated here.
* The canonical-topology survival rates may sit near the ceiling (the development run shows 25 of 36 ruptured recipients surviving the N arm and 31 to 36 under the suppressed sets); a null in C2 to C4 may say only that.
* The development run saw the direction of the answer before sealing.

# INTRON-MECH-3: does the prophecy mechanism hold on the R7 graft, in both topologies?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026, after the development pilot in DEV_DISCLOSURE.md.

## 1. Question

The silent-code finding rests on R4, R6 and R7, in both topologies. INTRON-MECH-1 and INTRON-MECH-2 extend it with a mechanism: more than half of the protection is the dangerous operations not running. For R6 (the stop codon, hybrid engine only) INTRON-RESID-1 to 4 and two post-hoc audits go further: the part left after the dangerous operations are suppressed sits in the Chrono family (necessary and sufficient), in prophecy within it, and in how often a ruptured host runs it. None of that has been tried on the R7 graft, and none of it in the canonical Numogram. INTRON-MECH-2 left a smaller residual there: +3.7 points [0.0, 7.3] hybrid and +1.9 [-1.2, 5.0] canonical, from about 420 populations per topology.
**On the R7 graft, in each topology: (1) is there a residual protection under the dangerous-operation suppression; (2) do the Chrono operations carry it; (3) does prophecy alone, with everything else suppressed, give protection?** This extends the silent-code finding's mechanism to the second design and to the second topology; it does not re-test whether silence protects.

## 2. What is frozen

* INTRON-MECH-2's harness, imported unchanged (`../cybergothic_intronmech_r7/mech_r7.py`, with the frozen CAN-2 engine `../cybergothic_intronmech_r7/engine/`), and its sealed results files (used by the gate). This seal pins each of those files.
* Added here: `mech3_world.py` (`WagerBranch`, a subclass with an operation-suppression set and a nonlethal-failure switch), `run_mech3.py`, `regress_mech3.py`, `replay_mech3.py`, `analyse_mech3.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection (unchanged):** a population is eligible when its screen run to model time 180 produces a graft (as INTRON-MECH-2). The founder is the host carrying the graft and is followed for 48 time units from the dispatch time. No replacement or top-up.
* **Arms per population (six):** the graft is natural (silent) or forced-active, crossed with the founder's operation set:
  * `D`: overclock, shrapnel and catastrophe skipped (INTRON-MECH-2's suppressed branch).
  * `DC`: D, and also freeze, replay, prophecy, delay and recall skipped.
  * `PROPH`: every operation except prophecy skipped (the founder can only prophesy).
  The skip is the R4-REP rule used throughout (the operation is skipped before its random draw when the founder is about to execute it and the interpreter is not already treating the action as a silent no-op). No random draw is added anywhere.
* **Topologies:** `hybrid` and `canonical`, selected by `CG_TOPOLOGY` before import.
* **Seeds:** new seeds 194000001 to 194001500 in the hybrid topology (about 1,050 eligible expected) and 194000001 to 194001800 in the canonical (about 1,350 expected; canonical populations are the smaller effect and the slower to run). Excluded: development seeds 194099901 to 194100020 and every earlier R7, MECH-2 and CAN-2 seed.
* **Outcome:** survival of the founder at 48 time units after dispatch, in percentage points.

## 4. Registered claims

Let P_k = survival(natural graft) minus survival(forced-active graft) under operation set k, per population. 20,000 seed-cluster bootstrap resamples (one resampling of eligible seeds per topology, shared by all contrasts), RNG seeded from the SHA-256 of `intron-mech-3-v1:<topology>`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over six, two-sided** (three claims in each topology):

| id | quantity | meaning |
|---|---|---|
| M1 | P_D | a residual protection remains once the dangerous three are suppressed (INTRON-MECH-2's P_supp on new seeds) |
| M2 | P_D minus P_DC | the Chrono operations carry part of that residual (necessity) |
| M3 | P_PROPH | prophecy alone gives protection (sufficiency) |

**Secondary, with intervals, untested:** P_DC; survival, meltdown deaths, forecasts placed, forecast failures, failed-prophecy deaths and prophecy operations executed by arm.

## 5. Readings fixed in advance

* **M1, M2 and M3 supported in a topology:** the mechanism found for R6 in the hybrid engine holds on the R7 graft in that topology. In the canonical Numogram this is the first evidence that it is not an artefact of the older engine.
* **M1 supported, M2 supported, M3 not supported:** the Chrono family carries the residual, prophecy alone does not give it (the cost may need another Chrono operation, or the combination).
* **M1 not supported:** no residual protection is measured in that topology at this size. M2 and M3 are then read only as descriptions; a null M1 interval that includes the size of the MECH-2 residual is not evidence of absence.
* **M2 not supported with M1 supported:** the residual is not carried by the Chrono family on the R7 graft; the R6 account does not carry over.
* A claim not supported in one topology and supported in the other is reported as such; the topologies are not pooled.

## 6. Audits

* `regress_mech3.py` (before and after, once per topology): on the first 12 eligible INTRON-MECH-2 seeds, natural_D and active_D reproduce MECH-2's suppressed-branch event-log hashes; in the DC arms the founder executes no Chrono or dangerous operation; in PROPH it executes nothing but prophecy; the forced-active arm differs from the natural arm in at least 8 of 12 and PROPH differs from D in at least 8 of 12.
* `replay_mech3.py`: 24 seeds per topology re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* The founder in these arms runs only the operations its set allows, an artificial organism (as in RESID-2 to 4). The R7 graft is the other design; the R6 stop-codon intervention is not repeated in the canonical Numogram, which has no digit-grammar R6.
* One deadline (48 units), selected populations only (those that produce a graft).
* The nonlethal-failure intervention of INTRON-RESID-5 is not repeated here (it was drafted as a fourth operation set and dropped for running time); whether lethality carries the prophecy effect on the R7 graft is not tested.
* M1's residual may be too small to detect at this size in the canonical topology (+1.9 in INTRON-MECH-2 from 423 populations); a null there would say so and nothing more.
* The development run (DEV_DISCLOSURE.md) showed the direction of the answer before sealing.

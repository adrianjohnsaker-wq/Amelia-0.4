# INTRON-RESID-3: which Chrono operation carries the residual protection?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 18 December 2026, after the development pilot in DEV_DISCLOSURE.md.

## 1. Question

INTRON-RESID-1 and INTRON-RESID-2 (sealed, run) place the residual protection of an intact stop codon in the five Chrono operations as a family: necessary (RESID-1) and sufficient (RESID-2, +3.4 points [2.2, 4.7]). They do not separate the five (freeze, replay, prophecy, delay, recall).
**Within the Chrono family, does removing any one operation reduce the protection? And does any one operation, running alone, produce it?**

## 2. What is frozen

* INTRON-RESID-1's harness imported unchanged (`../cybergothic_introresid/resid_world.py`, which imports the INTRON-MECH-1 trial and the viral-stop engine files) and INTRON-RESID-2's sealed results file (used by the gate). Pinned in the seal.
* Added here: `resid3_world.py` (adds the sets by updating RESID-1's set table at run time), `run_resid3.py`, `regress_resid3.py`, `replay_resid3.py`, `analyse_resid3.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection (unchanged):** as INTRON-MECH-1, RESID-1 and RESID-2; no replacement or top-up.
* **Arms (22):** {intact stop, ruptured stop (09 to 00)} x eleven suppression sets applied to the recipient only for its 24-unit follow-up (no random draw). The dangerous three and every non-Chrono operation are suppressed throughout:
  * **CONLY**: all five Chrono operations run (RESID-2's anchor);
  * **FREEZE, REPLAY, PROPH, DELAY, RECALL**: that one Chrono operation alone runs;
  * **NOFREEZE, NOREPLAY, NOPROPH, NODELAY, NORECALL**: the other four Chrono operations run and that one is suppressed.
* **Seeds:** 2,400 new seeds 199000001 to 199002400 (about 2,000 eligible expected). Excluded: development seeds 199099901 to 199100140 and every earlier R6, BIRTH-1, MECH-1, RESID-1 and RESID-2 seed.
* **Outcome:** survival of the original recipient at 24 time units. P_k = survival(intact, k) minus survival(ruptured, k), in percentage points.

## 4. Registered claims

Holm step-down at 0.05 over five, two-sided; 20,000 seed-cluster bootstrap resamples, one resampling of eligible seeds shared by all arms, RNG seeded from the SHA-256 of `intron-resid-3-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`:

* **L_k = P_CONLY minus P_NOk**, for k in freeze, replay, prophecy, delay and recall: what removing that one operation from the Chrono family does to the protection. L_k > 0 supported means the operation carries part of it.

**Secondary, with intervals, untested:** P_CONLY (replicates RESID-2 on new seeds); P_k for each operation alone (sufficiency) and P_NOk; ruptured-minus-intact births per arm; executed operation counts by arm and operation; meltdown deaths.

## 5. Readings fixed in advance

* **Exactly one L_k supported:** that operation is necessary within the family. Whether it is also sufficient is read from P_k alone, which is expected to be near a ceiling (survival near 100% in single-operation arms) and so can show only a small gap.
* **Several L_k supported:** the protection is spread across those operations.
* **No L_k supported:** this design cannot place the protection in any single operation; it may need a combination, or each operation may carry a part too small to detect at this size. An interval containing both zero and P_CONLY is inconclusive.
* **Single-operation arms at ceiling:** where every recipient survives in both stop conditions the gap is exactly zero with no interval; that is a real null (that operation alone does not kill) and is reported as such.
* The pilot saw the pattern in section 7 of DEV_DISCLOSURE.md (L_prophecy largest); the claim family covers all five operations and the Holm correction is over five, not one.

## 6. Audits

* `regress_resid3.py` (before and after): on the first twelve eligible RESID-2 seeds the CONLY arms reproduce RESID-2's event-log hashes; each single-operation arm executes only its operation; each NO arm executes only the other four Chrono operations; the dangerous three never run; and some NO arm differs from CONLY by event hash in at least 6 of the 12.
* `replay_resid3.py`: 48 seeds (36 eligible, 12 ineligible where available) re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One engine (the older hybrid), one deadline (24 units), selected encounters only; not the canonical Numogram. A recipient running one or four operations only is an artificial organism.
* Operations can interact (one recalls what another froze); leaving one out also changes what the others do. The L_k are therefore effects of removing an operation from this family, not isolated costs of each.
* The test does not separate the cost of an operation from how often a ruptured recipient runs it; INTRON-RESID-4 does that for the family as a whole.

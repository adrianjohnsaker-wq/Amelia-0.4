# INTRON-MECH-2 — through which channel does silence protect? The R7 graft, both topologies (DRAFT, not sealed)

**Status.** Draft. The seal is the git commit adding `SEALED_REGISTRATION_SHA.txt`.

## 1. What this experiment is for

The paper's central finding is that silent code protects: a genome whose payload is withheld (an *intron*) survives better than the same genome made active. It rests on R4, R6 and R7, four sealed replications, in both topologies. INTRON-MECH-2 extends that finding with its mechanism, on the R7 graft design (CAN-2), in the hybrid and canonical-Numogram engines. INTRON-MECH-1 does the same on the R6 / BIRTH-1 natural-infection design. Together they answer the question the finding invites: *what, in the dynamics of a heat-limited ecology, is the silence withholding?* The candidate is the Amphi family's heat-raising operations (overclock, shrapnel, catastrophe), the road to meltdown.

The experiment does not re-test whether silence protects (that is settled by the sealed replications); it re-measures that protection inside a design with an extra factor, so that the factor's contribution is read against the protection in the *same* populations (claims P), and asks how much of it runs through the heat channel (claims X).

## 2. Design

The frozen CAN-2 machinery (`engine/`, a verbatim copy of `engine_r7`; `legacy_engine.py` is byte-identical to SOLAR's). Each eligible population is one where the screen run (to model time 180) produces a graft. The founder is the host carrying the graft and is followed for 48 time units from the dispatch time t0.

Four branches per eligible population, from the same paused pre-graft snapshot:

| branch | graft | founder's dangerous opcodes |
|---|---|---|
| natural_execute | natural (silent) | executed |
| natural_suppress | natural (silent) | skipped |
| active_execute | forced active | executed |
| active_suppress | forced active | skipped |

Suppression is the R4-REP rule: when the founder is about to execute overclock, shrapnel or catastrophe (and the interpreter is not already treating the action as a silent no-op) the operation is skipped. It draws no random numbers. The skip is logged as `danger_suppressed`.

Topology: `hybrid` and `canonical`, selected by `CG_TOPOLOGY` before import. Seeds 193000001–193000600 in each (600 screens per topology; the pilot's eligibility rate of 70–77% gives about 420–460 eligible populations per topology).

**Gate (`regress_mech_r7.py`, once per topology).** For ten eligible seeds from a fixed start: (1) `natural_execute` reproduces the original ecology exactly (event-log hash equals the unbranched world run to t0 + 48); (2) with suppression on, none of the founder's dangerous opcodes executes; (3) the forced-active branch differs from the natural branch in at least 7 of 10. Result: hybrid passed (9/10 differ); canonical passed (9/10 differ; log in `dev/gate_canonical.log`).

## 3. Claims (two-sided, Holm step-down at 0.05 over four; 20,000 bootstrap resamples over populations; RNG seeded from the SHA-256 of `intron-mech-2-v1:<topology>`)

Let survival be the founder's survival to t0 + 48, P_exec = S(natural_execute) − S(active_execute) and P_supp = S(natural_suppress) − S(active_suppress), per population, in percentage points.

| id | quantity | meaning |
|---|---|---|
| P_hybrid, P_canonical | P_exec | the silent-code effect re-measured in this design |
| X_hybrid, X_canonical | P_exec − P_supp | the part of the protection that runs through the heat-raising opcodes |

Reported, not tested: P_supp itself (protection that remains when the heat channel is shut), the effect of suppression within each graft state, the share of P_exec removed by suppression, meltdown deaths per branch, counts of dangerous opcodes executed and suppressed per branch.

How to read the outcomes. P supported: silence protects in this design as in R4–R7. X supported: protection is carried through the heat channel, and P_supp is the remainder. X not supported with P supported: protection does not depend on the heat-raising opcodes. All of these are informative about the *channel*; none re-opens the existence of the effect, which is carried by the sealed replications.

## 4. What the pilot suggests (`DEV_DISCLOSURE.md`)

Closing the heat channel raises survival by 20–29 percentage points in both graft states, and no founder in a suppressed branch dies of meltdown (0 versus 7–11 per branch otherwise). The silent-minus-active difference in survival under execution is positive in both topologies (+6.5 hybrid, +14.3 canonical) but the pilot has 42–46 eligible populations, so its intervals are wide (−9 to +22; 0 to +31). The pilot was not sized to settle P or X; the 600-seed cohort is.

## 5. Frozen files

`engine/` (41 files, verbatim `engine_r7`) · `mech_r7.py` · `run_mech_r7.py` · `analyse_mech_r7.py` · `regress_mech_r7.py` · `replay_mech_r7.py` · `run_cohort.sh` · `../cybergothic_solar/analyse.py` (helpers `rng_for`, `holm`).

Records are public git commits, not RFC 3161 timestamps.

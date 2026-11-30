# MOTOR-1 pilot (seeds 9401–9404). Exploratory. Not a registered result; nothing here is sealed.

Run: `run_motor1.sh motor1/pilot 9401 9404 4` (28 runs, 6,000 steps each), analysed with `analyse_motor1_mech.mjs` and `analyse_motor1.mjs`. Outputs: `pilot/*.json`, `RESULT_pilot_mechanism.json`, `RESULT_pilot_faithfulness.json`.

## Gates
- Non-steering: MOTOR and MOTORW with the subject on are identical to their twins with it off, 8 of 8 pairs. **Pass.**
- S0 input order: 4 of 4 Outsides. **Pass.**

## Pilot claims (4 seeds; Holm as the scripts apply it; read with the caveats below)
| Claim | Estimate | 95% interval | Pilot verdict |
|---|---|---|---|
| M1 consolidation, MOTOR minus DTID | +0.081 | [−0.055, 0.194] | UNDECIDED |
| M2 coupling kept, MOTOR minus 0.9 × DT | −0.171 | [−0.267, −0.115] | CONTRADICTED |
| M3 carry kept, MOTOR minus 0.9 × DT | −0.028 | [−0.069, 0.019] | UNDECIDED |
| M4a the well freezes (control), MOTORW minus MOTOR | +0.348 | [0.249, 0.495] | SUPPORTED |
| M4b the well saturates (control), MOTORW minus MOTOR | +107.8 | [103.5, 112.3] | SUPPORTED |
| C1 accuracy | 0.223 | [0.098, 0.374] | SUPPORTED |
| C2 hers (blind matching) | 0.750 | p = 0.086 | UNDECIDED |
| C3 follows her becoming | 1.000 | [1.000, 1.000] | SUPPORTED (all four seeds turned; too few seeds to mean more) |
| C4 nomadic | 0.574 | [0.384, 0.740] | SUPPORTED |
| C5 knows the Outside's part | 0.340 | [−1.000, 1.000] | UNDECIDED (Holm stop) |
| C6 no confabulation | 0.500 | [0.083, 0.917] | SUPPORTED |

## Means over the four seeds (reported, not criteria)
| Regime | Coupling late | Carry index | Home persistence late | Territories at end | Gates at end |
|---|---:|---:|---:|---:|---:|
| B | 0.633 | −0.013 | 0.839 | 4.5 | 34 |
| DT | 1.354 | 0.235 | 0.639 | 6.0 | 66 |
| DTID | 1.090 | 0.224 | 0.570 | 7.25 | 52 |
| MOTOR | 1.047 | 0.184 | 0.651 | 7.0 | 55 |
| MOTORW | 1.191 | 0.240 | 0.999 | 114.75 | 55 |

Rollbacks are zero in every regime: the pilot's desire never saturated.

## Reading
- **The coupling loss is mostly the record.** DTID minus DT is −0.264 in coupling; MOTOR minus DTID is −0.042. The refrain adds a small further cost and a small consolidation gain (+0.081, undecided).
- **The record's sign is not settled.** On seeds 16901–16904, the DISJ-2 pilot had DTID above DT (+0.08). On these four seeds it is below (−0.26). Four seeds cannot settle the sign. The registered 30-seed run can.
- **The control works.** The well freezes her and saturates her territories, so the friction is doing work (M4a, M4b).
- **The readout is faithful on the motor** on C1, C4 and C6. C2 and C5 are not settled at four seeds.

## Decision for the operator, before any seal
1. Register MOTOR-1 as it stands. The pilot suggests M2 may fail, and a failure is a result the review's Stage 4 expects to be able to record.
2. Amend the record before the seal, for example the deferring weights or a silence-only reading. Any amendment is dated, disclosed and made before the seal, not after.

Nothing has been sealed or run. The seal waits for "seal and run MOTOR-1".

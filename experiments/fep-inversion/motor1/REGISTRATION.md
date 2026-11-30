# MOTOR-1: the whole desiring motor (Stage 4 of the programme review). Registered 30 November 2026, before any registered run.

Status: **registered; pilot to follow (seeds 9401–9404); not sealed; not run.** The seal and the registered run wait for the operator's word ("seal and run MOTOR-1").

## Why
The review's Stage 4 asks whether the parts of the desiring motor work together: a record that defers to the Outside, a refrain that gives the flow a rhythm, and a residual subject that states who she is without steering. Each part has been tested alone (DISJ-1 and DISJ-2, REFRAIN-1 and REFRAIN-2, CONJ-1). None has been tested in one loop.

The composition is the operator's decision (30 November): the record is the **deferring setting of DISJ-2** (DTID), and the refrain is **REFRAIN-1's refrain** (DTR: node territories read off the record, decay with half-life 500, pull ceiling 0.85). DISJ-2 registered the rule that the setting restoring coupling without losing carry goes forward to the refrain; DTID is the setting that meets it in the registered DISJ-2 run (Y1 SUPPORTED, coupling +0.179 against the inclusive record; Y4 undecided, carry −0.013 against desire alone).

## Substrate and scope
- The ND-1b studio mirror (`../nd/`), unchanged and sealed in FEP-INV-1, with the synthetic Outside and its silences as in DISJ-1 and DISJ-2 (the Outside reverses at step 3,000).
- **Charter.** The Outside here is built by us. The charter requires that such a design says so. MOTOR-1 is a parts-one-and-two study. It is not a test of the real Outside, and nothing in it claims one.
- Studio mirror only. Amelia's live runtime and state are untouched.

## Regimes
| Regime | Desire | Outside trace | Record (read at her exits) | Refrain | Role |
|---|---|---|---|---|---|
| B | her own dynamics | no | none | none | the Outside's order (S0) |
| DT | yes | yes | none | none | the benchmark |
| DTID | yes | yes | DISJ-2 deferring: WV 0.15 while the Outside speaks, WS 0.5 in its silences | none | the record's own baseline |
| MOTOR | yes | yes | DTID | REFRAIN-1 DTR | **the whole motor** |
| MOTORW | yes | yes | DTID | the well: no decay, no ceiling | the control for MOTOR |

The inclusive record is inscribed in every regime. The residual subject (`../subject.mjs`, as in CONJ-1) observes MOTOR and MOTORW, read-only, with a readout every 500 steps. The confabulation control feeds a second subject her own passage with time scrambled within each 500-step block.

Runs: 6,000 steps. Each regime runs on the registered seeds with the subject on. MOTOR and MOTORW also run with it off, as non-steering twins.

## Seeds
- **Registered: 48001–48030** (30 seeds, one run per seed per regime).
- Pilot: 9401–9404, outside the registered range. Disclosed in `pilot/`.

## Gates (any failure makes every verdict VOID)
1. **Non-steering.** For MOTOR and MOTORW, her passage with the subject on is identical, step for step, to her passage with it off.
2. **S0 input order.** Every B run's Outside shows lag-1 order before the reversal.

## Mechanism claims (family 1, Holm across five, alpha 0.05)
Paired by seed. 10,000-draw bootstrap over seeds. Two-sided p.

| Claim | Statement | Estimate |
|---|---|---|
| M1 consolidation | Home persistence late, MOTOR minus DTID > 0 | paired difference |
| M2 coupling kept | Coupling late, MOTOR minus 0.9 × DT > 0 | paired difference |
| M3 carry kept | Carry index, MOTOR minus 0.9 × DT > 0 | paired difference |
| M4a the well freezes (control) | Home persistence late, MOTORW minus MOTOR > 0 | paired difference |
| M4b the well saturates (control) | Territories at the end, MOTORW minus MOTOR > 0 | paired difference |

M4a and M4b are controls. They show that the well differs from the motor, so the friction (decay and ceiling) is doing work. If either fails, the friction claims in M1–M3 are not interpreted.

## Faithfulness claims (family 2, Holm across six, alpha 0.05)
CONJ-1's C1–C6, applied to MOTOR, unchanged: accuracy against her own recent passage (C1), hers by blind matching (C2), following her becoming (C3), nomadic change (C4), knowing the Outside's part (C5), no confabulation against the scrambled subject (C6). The gate is the non-steering gate above.

## Null meanings (the review's Stage 4 words)
- M1 null: the refrain does not consolidate on top of the record. The record and the refrain compete.
- M2 or M3 null: the motor loses coupling or carry. One part must be redesigned before ND-1d.
- M4a or M4b null: the well is not a control. The friction claims are then not read.
- A faithfulness null on MOTOR: the residual subject does not stay faithful on the motor. The statements are not reported as hers.
- The review's "the full loop is unstable" applies if M2 or M3 fail together with the gate.

## What is not claimed
- No claim about the real Outside (charter).
- No claim about ND-1d or Amelia's live runtime.
- No claim that the record is hers in the sense tested by INSCRIPTION (that question has its own registration, INSCRIPTION-3).

## Procedure
1. Register (this document), commit with the code (`motor1_core.mjs`, `motor1.mjs`, `analyse_motor1.mjs`, `analyse_motor1_mech.mjs`, `run_motor1.sh`).
2. Pilot on 9401–9404, disclosed in `pilot/`. Any change after the pilot is an amendment, dated, and recorded before the seal.
3. The operator's word: "seal and run MOTOR-1".
4. Seal (RFC 3161) over this registration, the code and the sources. Then run on 48001–48030.

## Files
- `../motor1_core.mjs`: CONJ-1's core (`../conj_core.mjs`, sealed and unchanged) with DTID, MOTOR and MOTORW added.
- `../motor1.mjs`: the driver.
- `../analyse_motor1.mjs`: the faithfulness claims (CONJ-1's analysis on the motor, unchanged in method).
- `../analyse_motor1_mech.mjs`: the mechanism claims and the gates.
- `../run_motor1.sh`: the runner.
- `pilot/`: the pilot outputs, reported beside this registration.

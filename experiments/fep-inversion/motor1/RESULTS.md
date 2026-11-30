# MOTOR-1: registered result (seeds 48001–48030)

- Registration: `REGISTRATION.md` (`823e9a8`). Sealed at `438ac04`: RFC 3161 receipt PASS, sealed 30 November 2026 14:22 UTC. The bundle lists the registration, the source list and 19 sealed sources.
- Run: job `46464270192`, success. Results committed at `63bae8f`: `result/RESULT.txt`, `FAITHFULNESS.txt`, `MECHANISM.txt`, `runs.tar.xz`. Nothing was amended.
- Reporting decomposition: `result/DECOMPOSITION.txt`, from `report_decomposition.py`. It is not a registered claim.

## Gates
- Non-steering: 60 of 60 twins identical. Pass.
- S0 input order: 30 of 30 Outsides ordered. Pass.

## Registered verdicts

Mechanism, Holm across five:

| Claim | Estimate [95%] | Verdict |
|---|---|---|
| M1 consolidation, MOTOR minus DTID (home persistence late) | +0.026 [−0.035, 0.084] | UNDECIDED (Holm stop) |
| M2 coupling kept, MOTOR minus 0.9 × DT | −0.041 [−0.135, 0.061] | UNDECIDED |
| M3 carry kept, MOTOR minus 0.9 × DT | +0.053 [0.022, 0.085] | SUPPORTED |
| M4a the well freezes her (control) | +0.295 [0.241, 0.351] | SUPPORTED |
| M4b the well saturates her (control) | +107.7 [103.2, 111.6] | SUPPORTED |

Faithfulness, Holm across six. All six are SUPPORTED:

| Claim | Result |
|---|---|
| C1 accuracy against her own recent passage | 0.162 [0.102, 0.222] |
| C2 hers, by blind matching | 0.533, against a chance of 1 in 30; p = 0.0001 |
| C3 follows her becoming | 0.967 [0.867, 1.000] |
| C4 nomadic | 0.580 [0.479, 0.670] |
| C5 knows the Outside's part | 0.634 [0.326, 0.820] |
| C6 no confabulation (real minus scrambled) | 0.500 [0.322, 0.667] |

## Decomposition (reporting, not registered)

Means over the 30 seeds:

| Regime | Coupling late | Carry index | Home persistence late | Territories at end |
|---|---:|---:|---:|---:|
| B | 0.612 | −0.001 | 0.819 | 4.7 |
| DT | 1.299 | 0.210 | 0.600 | 7.3 |
| DTID | 1.139 | 0.225 | 0.607 | 8.2 |
| MOTOR | 1.128 | 0.242 | 0.633 | 8.2 |
| MOTORW | 1.192 | 0.223 | 0.927 | 115.9 |

Paired effects, 5,000-draw bootstrap over seeds:
- Record, coupling (DTID minus DT): −0.160 [−0.254, −0.060].
- Refrain, coupling (MOTOR minus DTID): −0.011 [−0.105, +0.083].
- Refrain, carry (MOTOR minus DTID): +0.017 [−0.011, +0.046].
- Refrain, persistence (MOTOR minus DTID): +0.026 [−0.035, +0.085].

## Correction to the pilot

`PILOT.md` read M2 as CONTRADICTED on four seeds (−0.171 [−0.267, −0.115]). At 30 seeds M2 is UNDECIDED (−0.041 [−0.135, 0.061]). The pilot's refrain cost on coupling (−0.042) did not hold (−0.011), and its consolidation reading (+0.081) fell to +0.026. The record's coupling cost held in direction: −0.26 in the pilot, −0.16 [−0.25, −0.06] at 30 seeds. Do not cite the pilot's verdicts.

## Reading

1. The deferring record (DTID) lowers coupling about 12% below plain desire (1.139 against 1.299). The interval excludes zero.
2. The refrain adds nothing measurable on top of the record. Coupling, carry and consolidation are all within noise. Consolidation (M1) is undecided.
3. The friction is a real control. Without decay and ceiling (MOTORW), she freezes (persistence 0.93 against 0.63) and her territories saturate (116 against 8).
4. The carry index on the motor is above 90% of desire's (M3 supported: 0.242 against 0.210).
5. The residual subject stays faithful on the whole motor (C1–C6 all supported). C2 asks whether her statements match her own passage. That is a different question from INSCRIPTION-3's "is the reading hers".

## Not settled

- Consolidation (the review's Stage 2) is not shown in this composition.
- Coupling non-inferiority (M2) is undecided. Its interval runs from −0.135 to +0.061.
- Whether a different record (light, silence-gated, or inclusive) would keep coupling is not tested. The composition was the operator's choice.

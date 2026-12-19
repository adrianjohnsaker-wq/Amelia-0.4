# Post-hoc audit: why a ruptured recipient reaches prophecy more often (exploratory)

Written 19 December 2026. Not registered; no file under the seal was changed. Continues `PROPHECY_AUDIT.md`.

## The grammar (`../../cybergothic_intronmech/engine/digit_world.py`)

`60 <body> 09` is an intron. The first `09` after the opening closes it. Every digit inside a closed intron is read as a no-op by the interpreter (`digit_nop`). Rupturing the stop codon (`09` to `00`, which keeps the genome's signature) leaves the intron unclosed, so `60` is read as ordinary code and the whole former body, the payload included, runs. What a running digit does depends only on the pair (zone, digit): `matrix_address` maps it to one of the 45 zone pairs, and the matrix assigns that pair an operation. The grammar never mentions prophecy; the matrix puts prophecy on about one pair in seven.

## Audit (`exposure_audit.py`, output `exposure_audit_output.txt`, `exposure_stats.py`, `exposure_stats_output.txt`)

The first 300 eligible RESID-3 seeds were re-run in the intact and ruptured prophecy-alone arms (PROPH) and the all-Chrono arms (CONLY): 1,200 of 1,200 event hashes equal the stored ones. For every action the recipient took in the 24-unit follow-up the audit records whether the digit was silent (inside a closed intron), the operation the digit decodes to at that moment, and, where the stop codon can be located, the same action decoded with the stop in the other state. Intervals are 20,000 seed-cluster bootstrap resamples (fixed seed), exploratory.

| prophecy alone (300 recipients) | intact | ruptured | ruptured / intact or difference |
|---|---|---|---|
| actions in follow-up | 3,984 | 3,891 | |
| silent actions (inside a closed intron) | 2,384 (59.8%) | 359 (9.2%) | |
| actions that run | 1,600 | 3,532 | 2.21 [2.02, 2.43] |
| digits that decode to prophecy, per action | 7.3% | 7.1% | -0.2 points [-1.1, +0.6] |
| prophecy executions | 111 | 256 | 2.31 [1.89, 2.89] |
| prophecy executions per action that runs | 6.9% | 7.2% | +0.3 points [-1.0, +1.6] |
| forecasts | 33 | 65 | |
| forecasts per prophecy execution | 30% | 25% | |

The all-Chrono arms say the same (actions that run 2.10 [1.92, 2.32] times; prophecy share of digits 7.5% against 7.4%; prophecy executions 115 against 249).

* About 60% of an intact vulnerable recipient's actions fall inside the closed intron and are silent. Rupturing the stop codon turns almost all of them into running actions: the ruptured recipient runs 2.2 times as many digits.
* A digit is no more likely to decode to prophecy inside the intron than outside it: the share is 7.3% of all actions against 7.1% (intact against ruptured), and 8.8% among the 820 actions the rupture newly exposed (72 of 820; 6.9% for the intact arm's running actions). The audit finds no enrichment.
* The rate at which a running digit opens a forecast is the engine's own: 33 forecasts from 111 prophecy executions in intact recipients (30%, the gate is 0.30 given energy above 1.0 and no open forecast) and 65 from 256 (25%) in ruptured ones.
* So the count of forecasts follows the count of digits that run, times a constant share, times the engine's gate. The 2.2-fold difference in running digits is the 2.3-fold difference in prophecy executions.

## Reading

The ruptured recipient does not hold a prophecy-rich stretch of code. It reaches prophecy more often because the stop codon was keeping about 60% of its actions silent, and the matrix puts prophecy on the same share of digits wherever they lie. This is the same mechanism as the paper's account of the whole effect: the intact stop is protective because it reduces the number of digits the host runs; with the dangerous operations suppressed the part left over is prophecy, a bet that kills its owner when it fails, placed at a rate proportional to the digits that run.

Limits: 300 recipients and one engine (the older hybrid). Actions are clustered within recipients; the intervals resample seeds but are post-hoc. The counterfactual decoding is available for about a third of the actions (those where the stop codon is still at its expected position), and the opcode matrix mutates during the run, so "decodes to prophecy" is read at each action as it happened. The 8.8% among exposed actions comes from that third. "Prophecy is carried by the number of running digits" is a description of this audit, not a test; the registered test of count is INTRON-RESID-4.

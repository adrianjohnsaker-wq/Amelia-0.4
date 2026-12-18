# Post-hoc audit: what prophecy does to the recipient (exploratory, not registered)

Written 18 December 2026, after INTRON-RESID-3 and INTRON-RESID-4 were sealed and run. Nothing here is a registered claim, and no file under the seal was changed.

## What the engine does (`../../cybergothic_intronmech/engine/legacy_engine.py`, `execute`, `broadcast`, `resolve_forecasts`, `expire_forecast`, `kill`)

* When a recipient runs **prophecy**, it makes a forecast with probability 0.30 (one random draw), and only if its energy exceeds 1.0 and it holds no open forecast. The forecast costs 0.4 energy, names a target (the operand mod 9) and expires 2.5 time units later.
* If, at a later action in the forecast's zone and before it expires, the sum of the genome signatures of all agents in that zone, mod 9, equals the target, the forecast **succeeds**: the owner takes up to 30% of each neighbour's energy (at most 1.0 from each).
* If it expires unmet the forecast **fails and the owner dies** (`kill(owner, "failed_prophecy")`).

So prophecy is a bet: win energy from the neighbours or die. Suppressing the operation (as the harness does, before the operation body runs) draws no random number and makes no forecast.

## Audit

The first 300 eligible seeds of the sealed INTRON-RESID-3 results were re-run in four arms (intact and ruptured, prophecy alone running; intact and ruptured, the other four Chrono operations running). All 1,200 re-run event-log hashes equal the stored ones. The event log after the contact was read for the recipient's forecasts and deaths (`prophecy_audit.py`, output in `prophecy_audit_output.txt`).

| arm (300 recipients) | survived | recipients with a forecast | forecasts | succeeded | failed | recipient deaths by failed prophecy | other deaths |
|---|---|---|---|---|---|---|---|
| intact, prophecy alone | 288 | 32 | 33 | 21 | 10 | 10 | 2 |
| ruptured, prophecy alone | 280 | 57 | 65 | 46 | 17 | 17 | 3 |
| intact, prophecy suppressed | 298 | 0 | 0 | 0 | 0 | 0 | 2 |
| ruptured, prophecy suppressed | 298 | 0 | 0 | 0 | 0 | 0 | 2 |

(Two forecasts in each prophecy arm were still open at the 24-unit deadline.)

* Every one of the recipient's deaths that prophecy accounts for is a failed forecast: 10 deaths from 10 failures in intact recipients, 17 from 17 in ruptured ones. With prophecy suppressed the failed-prophecy deaths are zero.
* The ruptured recipient makes about twice as many forecasts (65 against 33) and more recipients make one (57 against 32).
* Per resolved forecast the chance of failure is not clearly different: 10 of 31 (32%) intact against 17 of 63 (27%) ruptured (Fisher exact p = 0.63; unadjusted, post-hoc, small counts).

## Reading

The residual protection of an intact stop codon, once the dangerous opcodes are suppressed, is that an intact recipient places fewer prophecy bets and so dies less often of lost ones. The bet costs about the same per forecast whichever stop codon the recipient has; the ruptured recipient places more of them. This agrees with INTRON-RESID-4 (matching the count removes the gap) and with INTRON-RESID-3 (prophecy is the operation that carries it). It does not say why a ruptured recipient reaches prophecy more often than an intact one; that would need a look at the digit grammar and which digit pairs decode to prophecy.

Limits: 300 recipients, one engine (the older hybrid), hybrid-engine rules only, no interval on the shares, and the reading of "twice as many" is a count ratio from the same re-run.

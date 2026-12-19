# Post-hoc audit: through which route does a silent tail raise the population? (exploratory)

Written 19 December 2026, after INTRON-SEL-1 was sealed and run. Not registered; no file under the seal was changed. Script `buffer_audit.py`, output `buffer_audit_output.txt`, totals `buffer_audit_summary.json`.

The first 200 seeds of the sealed cohort (203000001 to 203000200) were re-run in the silent, active and bare arms with the sealed harness: all 600 re-run event-log hashes equal the stored ones. The logs to 240 units were read for three candidate routes.

| (200 populations, 240 units) | silent | active | bare |
|---|---|---|---|
| actions that are silent no-ops | 31.7% | 17.2% | 9.7% |
| dangerous operations run per 1,000 actions | 131.9 | 146.2 | 167.1 |
| dangerous operations run per 1,000 running actions | 193 | 177 | 185 |
| inserted digits (direct and vector infections) that are silent once inserted | 33.1% | 19.4% | 10.8% |
| insertions landing inside a closed intron's body | 21.4% | 11.2% | 4.6% |
| silent share of living genomes' digits, at 60 / 120 / 240 units | 29.6 / 26.9 / 25.5% | 11.0 / 16.7 / 21.9% | 3.9 / 6.6 / 10.2% |

## Reading

* Both routes are visible. The silent arm makes a larger share of its actions no-ops (31.7% against 17.2% and 9.7%), so dangerous operations run at a lower rate per action (131.9 against 146.2 and 167.1: 10% and 21% lower). Per *running* action the rate is not lower, so the saving comes from actions that are silenced and not from safer actions.
* About a third of what infection inserts is silent in the silent arm against a fifth in the active arm and a tenth in the bare arm, and an insertion is about twice as likely to land inside a closed intron's body (21.4% against 11.2%). The tail is a place where inserted code arrives silent.
* The routes are coupled and this audit cannot separate them: an insertion that lands in an intron body becomes silent actions. A causal separation would need an arm in which insertions are barred from the tail (a change to the engine's infection rule) or one in which the tail is silent but unreachable by insertion.
* In the active and bare arms the silent share of living genomes rises over time (11.0% to 21.9%; 3.9% to 10.2%): introns accumulate there by mutation and insertion, in line with INTRON-CHANCE-1's chance supply. The silent arm's own share falls (29.6% to 25.5%) as its founders' tails are lost or diluted. At 240 units the gap in silent share between silent and active is 3.6 points, much smaller than at 60 (18.6 points), while the population gap is at its largest. So the population effect at 240 units is not simply a matter of how much silence is carried at that moment; it follows earlier differences.

Limits: 200 populations, one engine, no intervals or tests, no causal separation, post-hoc.

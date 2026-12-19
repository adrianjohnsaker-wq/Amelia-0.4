# Post-hoc audit: does the intact stop's advantage persist past the 24-unit deadline? (exploratory)

Written 19 December 2026. Not registered; no file under the seal was changed. Script `longer_followup.py`, output `longer_followup_output.txt`, rows `longer_followup_rows.json`.

The first 400 eligible seeds of the sealed INTRON-RESID-1 results were re-run in the N arms (no operation suppressed: INTRON-MECH-1's natural trial) with the sealed harness imported unchanged. All 800 re-run 24-unit event-log hashes equal the stored ones. Each world was then run on to 48 and 96 units after the contact and the original recipient's survival read at each.

| units after contact | intact stop | ruptured stop | gap, points [95% seed bootstrap] |
|---|---|---|---|
| 24 | 360 / 400 | 318 / 400 | +10.5 [+6.2, +15.0] |
| 48 | 312 / 400 | 254 / 400 | +14.5 [+9.0, +20.2] |
| 96 | 229 / 400 | 176 / 400 | +13.2 [+7.2, +19.2] |

The advantage does not fade at 48 and 96 units; the gap is as large as at 24. The recipient's survival is the survival of the original host, which at 96 units is mostly a question of senescence and ordinary mortality for both stops (the engine's senescence age is 120 actions), so the persistence is read for the host and says nothing about its descendants. The intervals overlap across horizons: the audit shows the gap does not shrink, not that it grows. Exploratory, 400 populations, one engine, selected encounters.

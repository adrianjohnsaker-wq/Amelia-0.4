# WIRE-1 development run (disclosed, not confirmatory)

Written 18 December 2026, before any sealing.

* Seeds 196099901 to 196099924 (24); arms canonical, closed, syz_kept, syz_broken; S 0.8 to 1.6 (864 worlds, about 12 minutes on four workers). Output `dev/dev_196099901.json.xz` (SHA-256 `be9aac493af2f2ae0036cb80eb0067c41cef12d69ae69ee51fb83b06acdde5c8`). These seeds are excluded from the confirmatory cohort.
* S50 by arm: canonical 1.033, closed 1.056, syz_kept 1.078, syz_broken 1.100. Survival by S (0.8 to 1.6), canonical: 0.00 0.17 0.38 0.75 0.92 0.96 1.00 0.96 1.00; closed: 0.00 0.08 0.29 0.67 0.71 0.79 0.96 0.96 1.00; syz_kept: 0.00 0.04 0.21 0.58 0.71 0.92 0.96 0.96 1.00; syz_broken: 0.00 0.08 0.17 0.50 0.67 0.88 0.88 0.96 1.00.
* **The ordering was seen.** Canonical lowest, then closed, syz_kept and syz_broken. A dry run of `analyse_wire.py` on these data (with the plateau cells duplicated from S = 1.6 only to exercise the code) gave W1 +0.022, W2 +0.044 [0.001, 0.122], W3 +0.022, none supported by Holm. The dry-run burden numbers are artefacts and are not reported.
* The gate (`regress_wire.py`) passed after one fix to the gate itself (a cached import left SOLAR-2's graph function active on the second seed); no harness file changed.

## Run note (added after the cohort)

The first launch of the cohort (about 10:59 to 11:04 UTC, 1,900 of 8,448 worlds) was lost when the container's processes were terminated between turns; no results file had been written and its partial log is not part of the record. The identical command (`sh run_cohort.sh`, no file changed since the seal) was restarted at 13:05 UTC and ran to completion. Gate before and after: pass. Replay audit: 48 cells, 0 mismatches. Result file SHA-256 `97a42cfbcf47358d548187b0086c2c0b980e598b4f5da05d9a70c11881d6d215`.

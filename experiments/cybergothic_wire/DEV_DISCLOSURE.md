# WIRE-1 development run (disclosed, not confirmatory)

Written 18 December 2026, before any sealing.

* Seeds 196099901 to 196099924 (24); arms canonical, closed, syz_kept, syz_broken; S 0.8 to 1.6 (864 worlds, about 12 minutes on four workers). Output `dev/dev_196099901.json.xz` (SHA-256 `be9aac493af2f2ae0036cb80eb0067c41cef12d69ae69ee51fb83b06acdde5c8`). These seeds are excluded from the confirmatory cohort.
* S50 by arm: canonical 1.033, closed 1.056, syz_kept 1.078, syz_broken 1.100. Survival by S (0.8 to 1.6), canonical: 0.00 0.17 0.38 0.75 0.92 0.96 1.00 0.96 1.00; closed: 0.00 0.08 0.29 0.67 0.71 0.79 0.96 0.96 1.00; syz_kept: 0.00 0.04 0.21 0.58 0.71 0.92 0.96 0.96 1.00; syz_broken: 0.00 0.08 0.17 0.50 0.67 0.88 0.88 0.96 1.00.
* **The ordering was seen.** Canonical lowest, then closed, syz_kept and syz_broken. A dry run of `analyse_wire.py` on these data (with the plateau cells duplicated from S = 1.6 only to exercise the code) gave W1 +0.022, W2 +0.044 [0.001, 0.122], W3 +0.022, none supported by Holm. The dry-run burden numbers are artefacts and are not reported.
* The gate (`regress_wire.py`) passed after one fix to the gate itself (a cached import left SOLAR-2's graph function active on the second seed); no harness file changed.

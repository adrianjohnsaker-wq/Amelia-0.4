# INTRON-LOOP-1 results (22 December 2026)

Sealed at commit 4533cbf before any confirmatory seed. 1,000 seeds per topology (216000001 to 216001000). Gate passed before and after in each topology; replay 24 of 24 identical; no cap refusals. Claims are Holm-corrected within topology. Margin ln 1.10 = 0.095. All values are log ratios with 95% bootstrap intervals.

| Measure | Hybrid | Canonical |
|---|---|---|
| R_T (ratio at the switch, t=120) | 0.220 [0.193, 0.247] | 0.344 [0.309, 0.379] |
| C1 R_off (ratio at 240, code off) | 0.299 [0.246, 0.353], supported | 0.483 [0.420, 0.548], supported |
| C2 Phi (feedback, halving) | 0.100 [0.070, 0.131], supported | 0.053 [0.022, 0.084], supported |
| C3 K (equal numbers at T, code off) | 0.029 [-0.018, 0.075], not supported | 0.096 [0.045, 0.147], supported |
| C4 R_off - R_T | 0.080 [0.037, 0.122], supported | 0.139 [0.090, 0.189], supported |
| C5 R_keep - R_off | 0.080 [0.037, 0.123], supported | 0.017 [-0.032, 0.065], not supported |
| S (size-linked remainder) | 0.051 [0.012, 0.091] | 0.043 [0.000, 0.087] |

## Readings, by the rules in REGISTRATION.md section 5

* **Outlives the code:** yes, both topologies. The difference is larger at 240 than at the switch (C4).
* **Feedback:** weak positive feedback, both topologies. Neither interval is wholly above the margin. The canonical interval lies wholly within it.
* **Code no longer needed:** canonical only. In hybrid the code still adds after the switch.
* **Inheritance:** canonical only; absent in hybrid.
* **Head start alone:** rejected in both.

## Predictions

C1 and C4 as predicted in both. C2 as predicted in hybrid (canonical: no prediction). C3 (no difference predicted) held in hybrid and failed in canonical. C5 (no difference predicted) held in canonical and failed in hybrid.

## Limits (descriptive readings)

* With the code off, both histories had fewer hosts at 240 than at 120 on average. Silent-history populations shrank less.
* Feedback depends on how many hosts are removed and when it is read. With three quarters removed, Phi_quarter is -0.157 [-0.191, -0.123] in canonical at 240, and at 360 it is -0.15 in hybrid and -0.53 in canonical (first 200 seeds).
* Halving read at 360 (200 seeds): Phi 0.16 [0.05, 0.28] hybrid, -0.01 [-0.11, 0.09] canonical.
* Nothing here measures agency, desire or communication.

## Run record

The first background command reached its two-hour limit with the canonical cohort at 550 of 1,000 seeds (`results/run_canonical_part1.log`). The same sealed script was run again for canonical only; it re-ran the gate, loaded the saved 50-seed blocks and computed the remaining 450. No frozen file changed (hashes re-verified before resuming). No canonical result had been analysed at that point.

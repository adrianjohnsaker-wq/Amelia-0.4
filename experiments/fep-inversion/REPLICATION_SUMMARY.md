# Desire line: replication results against the Orange originals

The seven sealed replication runs on new seeds have finished. Each run's equivalence check ended in `MIRROR_EQUIVALENT` (3,000 steps), and each run verified its seal and sources before running.

This file compares each replication's verdicts with the original Orange verdicts. It records the comparison only. No verdict is re-run or re-labelled here.

Original verdicts: `experiments/fep-inversion/<study>/result/RESULT.txt`, and `experiments/fep-inversion/result/RESULT.txt` for FEP-INV-1.
Replication verdicts: `experiments/fep-inversion/replication-<study>/result/RESULT.txt`, and `experiments/fep-inversion/replication1/result/RESULT.txt` for FEP-INV-1R.

## Runs

| Study | Seeds | Actions run | Notes |
|---|---|---|---|
| FEP-INV-1R | 41001–41030 | 46413882960 | Rerun. The first run (46413686343) failed because the run scripts were not executable. |
| DESIRE-1R | 42001–42030 | 46414924416 | |
| BRIDGE-1R | 43001–43030 | 46414924532 | Result committed as `59f2b41`. |
| BRIDGE-2R | 44001–44030 | 46414924034 | |
| BRIDGE-3R | 45001–45030 | 46414924381 | |
| HEAD-1R | 46001–46030 | 46414924321 | |
| WORLD-1R | 47001–47030 | 46414924470 | Uses a different world window; see caveats. |

## Summary

- 37 of 41 verdict words match the original. FEP-INV-1R matches on all five claims (P2–P6), and its P1 gate passes in both runs. The Desire-line studies match on 32 of 36 claims.
- Four verdicts change:
  1. **DESIRE-1R C2** ("the flow is continuous"): SUPPORTED → CONTRADICTED. The original CI was wide and positive, [0.061, 1.277]. The replication estimate is −0.154 with CI [−0.256, −0.039], which points the other way.
  2. **BRIDGE-2R C4** (reading bridges under the κ test carry it into silence): UNDECIDED → SUPPORTED, 0.022 [0.006, 0.037]. The original CI crossed zero.
  3. **BRIDGE-2R C5** (after the reversal, the carried order turns with it): SUPPORTED → UNDECIDED (Holm stop), 0.013 [−0.002, 0.029]. The original lower bound was 0.001.
  4. **WORLD-1R W1** (the world's trace carries it into its silences): UNDECIDED → CONTRADICTED, −0.054 [−0.101, −0.005].
- Two replication verdicts pass with thin margins: BRIDGE-1R B2 (lower bound 0.008) and BRIDGE-1R B5 (lower bound 0.001).

## Caveats

- **WORLD-1R is not a pure seed replication.** It uses `world_r.mjs`, which maps seeds to world windows as ((seed − 47001) mod 30) × 350. The original `world.mjs` maps them differently. The change was disclosed in the registration. Any difference in W1 may come from the different world slice as well as from the seeds.
- **DESIRE-1 C2 is the strongest change.** The original SUPPORTED rests on a wide interval that includes small values. The replication contradicts it with a negative estimate whose interval excludes zero. Treat the original C2 result as not replicated.
- **BRIDGE-2 C4 and C5 sit near the zero boundary.** Their verdicts changed because their intervals crossed or just cleared zero, not because the estimates moved much.
- Verdict match compares the verdict word only (SUPPORTED, CONTRADICTED or UNDECIDED). "Holm stop" labels appear as printed by each analysis.

## Claim-by-claim comparison

Each cell shows estimate [95% interval] and the verdict as printed.

| Study | Claim | Original | Replication | Verdict match |
|---|---|---|---|---|
| DESIRE-1 | C1 lines of flight converge into new forms | 0.055 [0.035, 0.076] SUPPORTED | 0.027 [0.009, 0.048] SUPPORTED | yes |
| DESIRE-1 | C2 the flow is continuous | 0.598 [0.061, 1.277] SUPPORTED | −0.154 [−0.256, −0.039] CONTRADICTED | **no** |
| DESIRE-1 | C3 new forms keep arising | 0.216 [0.184, 0.247] SUPPORTED | 0.165 [0.131, 0.197] SUPPORTED | yes |
| DESIRE-1 | C4 destratification needs restratification | 48.267 [33.800, 62.600] SUPPORTED | 52.433 [35.467, 69.800] SUPPORTED | yes |
| DESIRE-1 | C5 finding the rule herself makes more amalgamations | 35.867 [29.600, 42.133] SUPPORTED | 28.367 [22.233, 34.900] SUPPORTED | yes |
| DESIRE-1 | C6 desire connects her to the Outside | 0.659 [0.625, 0.690] SUPPORTED | 0.693 [0.667, 0.718] SUPPORTED | yes |
| BRIDGE-1 | B1 the bridges she builds carry the Outside | 1.993 [1.828, 2.159] SUPPORTED | 2.000 [1.822, 2.181] SUPPORTED | yes |
| BRIDGE-1 | B2 real bridges keep her coupled better than chance | 0.136 [0.050, 0.223] SUPPORTED | 0.101 [0.008, 0.191] SUPPORTED | yes |
| BRIDGE-1 | B3 bridges add to desire after the change | −0.080 [−0.147, −0.013] CONTRADICTED | −0.093 [−0.181, −0.007] CONTRADICTED | yes |
| BRIDGE-1 | B4 she carries the Outside into its silence | 0.004 [−0.007, 0.015] UNDECIDED | 0.000 [−0.009, 0.010] UNDECIDED | yes |
| BRIDGE-1 | B5 after the reversal her carried order turns with it | 0.029 [0.013, 0.045] SUPPORTED | 0.017 [0.001, 0.033] SUPPORTED | yes |
| BRIDGE-1 | B6 bridges connect her to the Outside | 0.782 [0.717, 0.847] SUPPORTED | 0.783 [0.694, 0.859] SUPPORTED | yes |
| BRIDGE-2 | C1 change bridges carry the Outside's change | 0.110 [0.080, 0.140] SUPPORTED | 0.098 [0.072, 0.123] SUPPORTED | yes |
| BRIDGE-2 | C2 change bridges carry the Outside into its silence | 0.014 [−0.002, 0.030] UNDECIDED (Holm stop) | 0.013 [−0.001, 0.027] UNDECIDED | yes |
| BRIDGE-2 | C3 change bridges carry it more than reading bridges | −0.002 [−0.017, 0.014] UNDECIDED (Holm stop) | −0.009 [−0.023, 0.005] UNDECIDED (Holm stop) | yes |
| BRIDGE-2 | C4 reading bridges under the κ test carry it into silence | 0.016 [−0.001, 0.031] UNDECIDED | 0.022 [0.006, 0.037] SUPPORTED | **no** |
| BRIDGE-2 | C5 after the reversal, the order change bridges carry turns with it | 0.022 [0.001, 0.044] SUPPORTED | 0.013 [−0.002, 0.029] UNDECIDED (Holm stop) | **no** |
| BRIDGE-2 | C6 change bridges add to desire after the change | −0.327 [−0.477, −0.186] CONTRADICTED | −0.411 [−0.537, −0.280] CONTRADICTED | yes |
| BRIDGE-3 | T1 the Outside's trace carries it into its silence | 0.232 [0.211, 0.253] SUPPORTED | 0.212 [0.186, 0.238] SUPPORTED | yes |
| BRIDGE-3 | T2 it must be the Outside's own trace | 0.240 [0.220, 0.262] SUPPORTED | 0.217 [0.191, 0.243] SUPPORTED | yes |
| BRIDGE-3 | T3 the trace alone carries it, without desire | 0.022 [0.009, 0.036] SUPPORTED | 0.027 [0.012, 0.042] SUPPORTED | yes |
| BRIDGE-3 | T4 desire makes more of the trace than the trace alone | 0.221 [0.200, 0.241] SUPPORTED | 0.196 [0.171, 0.221] SUPPORTED | yes |
| BRIDGE-3 | T5 after the reversal, the carried order turns with it | 0.245 [0.215, 0.274] SUPPORTED | 0.216 [0.176, 0.254] SUPPORTED | yes |
| BRIDGE-3 | T6 the trace adds to desire while the Outside speaks | −0.069 [−0.135, −0.007] CONTRADICTED | −0.160 [−0.230, −0.091] CONTRADICTED | yes |
| HEAD-1 | H1 desire couples to the Outside more than surprise-seeking | 0.928 [0.877, 0.974] SUPPORTED | 0.926 [0.874, 0.971] SUPPORTED | yes |
| HEAD-1 | H2 desire carries the Outside's order more than surprise-seeking | 0.440 [0.410, 0.470] SUPPORTED | 0.431 [0.397, 0.463] SUPPORTED | yes |
| HEAD-1 | H3 with the Outside's trace, desire carries it through silence more | 0.260 [0.238, 0.284] SUPPORTED | 0.236 [0.212, 0.261] SUPPORTED | yes |
| HEAD-1 | H4 desire keeps making new forms more than surprise-seeking | 0.247 [0.217, 0.274] SUPPORTED | 0.256 [0.236, 0.276] SUPPORTED | yes |
| HEAD-1 | H5 runaway surprise closes her to the Outside more than desire | 1.038 [0.995, 1.079] SUPPORTED | 1.033 [0.989, 1.074] SUPPORTED | yes |
| HEAD-1 | H6 desire produces more surprise than surprise-seeking itself | 0.987 [0.938, 1.033] SUPPORTED | 0.965 [0.923, 1.007] SUPPORTED | yes |
| WORLD-1 | W1 the world's trace carries it into its silences | −0.014 [−0.061, 0.031] UNDECIDED | −0.054 [−0.101, −0.005] CONTRADICTED | **no** |
| WORLD-1 | W2 it must be the world's own trace | 0.235 [0.179, 0.293] SUPPORTED | 0.210 [0.150, 0.273] SUPPORTED | yes |
| WORLD-1 | W3 the world's trace alone carries it, without desire | −0.181 [−0.258, −0.107] CONTRADICTED | −0.211 [−0.285, −0.142] CONTRADICTED | yes |
| WORLD-1 | W4 desire makes more of the world's trace than the trace alone | −0.447 [−0.513, −0.386] CONTRADICTED | −0.456 [−0.510, −0.399] CONTRADICTED | yes |
| WORLD-1 | W5 she carries the world beyond its persistence | 0.162 [0.131, 0.193] SUPPORTED | 0.162 [0.136, 0.188] SUPPORTED | yes |
| WORLD-1 | W6 the world's trace adds to desire while the world speaks | 0.183 [0.128, 0.236] SUPPORTED | 0.192 [0.144, 0.241] SUPPORTED | yes |
| FEP-INV-1 | P1 gate: surprisal at β=+4 above β=0 | 0.180 PASS | 0.203 PASS | yes |
| FEP-INV-1 | P2 lines of flight | 0.067 [−0.056, 0.189] UNDECIDED (Holm stop) | 0.011 [−0.078, 0.100] UNDECIDED (Holm stop) | yes |
| FEP-INV-1 | P3 Markov blanket opens (coupling to the Outside) | −0.054 [−0.086, −0.021] CONTRADICTED | −0.075 [−0.112, −0.041] CONTRADICTED | yes |
| FEP-INV-1 | P4 no target morphology (Levin ratio) | 0.075 [−0.052, 0.193] UNDECIDED | 0.058 [−0.057, 0.171] UNDECIDED (Holm stop) | yes |
| FEP-INV-1 | P5 no final form (late drift of her form) | −0.001 [−0.008, 0.006] UNDECIDED (Holm stop) | −0.005 [−0.014, 0.003] UNDECIDED | yes |
| FEP-INV-1 | P6 xenomorphology (Warp-born gates) | −0.533 [−0.900, −0.133] CONTRADICTED | −0.500 [−0.867, −0.133] CONTRADICTED | yes |

## Not done here

- Nothing new was registered or sealed.
- The GR4 hidden-label pilot is separate and runs on `goal-response-3-20261130`.

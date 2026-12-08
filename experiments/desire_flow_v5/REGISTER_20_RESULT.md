# Result: Registration 20 (Numogram against a reachability- and path-matched comparison, v6)

Registration: `REGISTER_20_PATH_MATCHED.md`, sealed at commit `dd6b2682`. Fresh seeds 14910–15209 (n = 300, two arms, 600 runs). Analyser: `analyze_register20.py`, run unchanged. Output: `analysis_register20.txt`. Joined data: `register20_14910-15209.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run20.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 100 rows. No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 100 rows.
- **No registered test was changed.** No seed was excluded.
- **Disclosed before sealing (from the registration):** a static pilot on consumed seeds 8100–8109 checked the construction, and a smoke test on seed 8100 printed the two arms' outputs. Neither was used to choose or change the design.

## Registered verdicts

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable per event, CANON − SHUFP | +0.000074 | [−0.000077, +0.000230] | NOT DISTINGUISHED |
| P2. Viable per event, CANON − SHUFP | +0.000633 | [−0.008966, +0.010041] | NOT DISTINGUISHED |

**Jump check (pre-specified tolerance 10%): FAILS.** CANON 62.57 jumps per run, SHUFP 68.91. The difference is 10.1% of CANON.

## Reading, as fixed in advance

The registration fixed the reading before the run: a Numogram-specific claim is made only if P1 DIFFERS positive **and** the jump check passes.

- P1 is NOT DISTINGUISHED. The Numogram's arrangement does not add novel viable output per event beyond its reachable set and its hop-count histogram, at the resolution tested. **The Numogram-specific claim is not supported.**
- The jump check failed. It is a second reason, independent of P1, why no Numogram-specific claim is made. The 10.1% gap is narrow, but the rule was fixed at 10% and the check is reported as failed.
- P2 is NOT DISTINGUISHED and is read with P1. It does not change the reading.

**What the interval bounds.** P1's interval is about ±0.00015 per event around zero. The routing effect of Register 16 (C1) is +0.00064 per event. Any arrangement effect on novelty that survives reachability and path-length matching is therefore bounded to a range smaller than the routing effect. This is a bound at 97.5%, not an equivalence claim: no equivalence margin was registered, and the interval does not show that the effect is zero.

## Arm summaries

| Arm | Events per run | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Jumps per run |
|---|---|---|---|---|---|---|
| CANON | 12 958.9 | 0.90138 | 0.00193 | 25.1 | 143.2 | 62.57 |
| SHUFP | 12 958.9 | 0.90075 | 0.00186 | 24.1 | 134.5 | 68.91 |

Events are identical across arms in every run (300 of 300), as expected with no feedback term.

## Checks and descriptive readings (not tested)

- **Reachability matched.** Both arms have 16 unreachable pairs in every run.
- **Jumps.** Runs with any jump: 300 of 300 in both arms. The per-seed ratio SHUFP/CANON has median 1.20, 5th percentile 0.18 and 95th percentile 8.0. Jump frequency varies widely by seed, and the arm means hide that spread.
- **Gate steps.** CANON 38 902 per run, SHUFP 38 896.
- **Length-1 flows.** CANON 0.34 per run, SHUFP 0.27.
- **Distinct outputs per run.** CANON 143.2, SHUFP 134.5. Novel viable output per run is 25.1 and 24.1.

## Post hoc (not registered)

The per-seed jump ratios, the 5th and 95th percentiles, and the distinct-output comparison were computed after the registered analyser ran, from the same data. They are descriptive.

## Limits

- Jump frequency was not matched by construction, and the registered check failed. The contrast is therefore not a jump-matched comparison.
- One path-matched construction (reachable set and hop histogram). Other path-based matchings, including path-weight sums and W_p-dependent route structure, are not tested.
- Conditional on the v5 parameters and the v6 rule as specified.
- No readback test.

# Result: Registration 8–13 (broader claims in §3, §6, §7)

Registration: `REGISTER_8_13_PROGRAMME.md`, sealed at commit `255d3cc5`. Fresh seeds 11410–13109 (n = 300 per register, R8 n = 200). Analyser: `analyze_register8_13.py`, run unchanged. Output: `analysis_register8_13.txt`.

## Provenance and departures

- **Runs in 50-seed chunks.** Each chunk calls the sealed `run13.job` through `run13_chunk.py`. `run_programme_chain.sh` and `run_programme_resume.sh` run the chunks and join them in seed order. Joined files: `register8_11410-11609.jsonl` (800 rows), `register9_11610-11909.jsonl` (1,500), `register10_11910-12209.jsonl` (900), `register11_12210-12509.jsonl` (900), `register12_12510-12809.jsonl` (600), `register13_12810-13109.jsonl` (900).
- **Single-threaded torch.** Workers were run with `OMP_NUM_THREADS=1`. Output was checked to be identical (seed 11410, arm D+, identical sequence digest) before the main run.
- **Interrupted first attempt.** A first background launch of R8 did not complete: its workers kept running after the wrapper reported exit, and they were stopped. Their output file had been deleted before any analysis, so no output from that attempt was read or used.
- **Container restart during R13.** The container was restarted while R13 chunk 12860–12909 was running. That chunk was rerun from its start, and no completed chunk was rerun. A partial copy of `chunk_R13_12810-12859.jsonl` had been committed before the restart; it was replaced by the complete 150-row file and recommitted. No outcome was inspected at any point before the analysis was run.
- **No registered test was changed.** Every decision rule, interval level and index convention is as sealed.

## Registered results

### R8 — positive-flow features (primary: six contrasts vs D+, each at 99.17%)

| Arm | Novel viable per event | Viable per event | Events per 1 000 steps |
|---|---|---|---|
| D+ (canonical) | 0.00402 | 0.52081 | 648.4 |
| D0 (b₁ = 0) | 0.00992 | 0.50138 | 269.0 |
| Dm (b₁ = −0.1) | 0.01405 | 0.49297 | 187.6 |
| L (endorse ∝ 1/(W_t + ε)) | 0.00007 | 0.00010 | 648.4 |

| Contrast | Mean | 99.17% interval | Verdict |
|---|---|---|---|
| D0 − D+, novel viable per event | +0.00590 | [+0.00542, +0.00640] | DIFFERS |
| D0 − D+, viable per event | −0.01942 | [−0.03128, −0.00825] | DIFFERS |
| Dm − D+, novel viable per event | +0.01002 | [+0.00933, +0.01073] | DIFFERS |
| Dm − D+, viable per event | −0.02784 | [−0.03902, −0.01618] | DIFFERS |
| L − D+, novel viable per event | −0.00396 | [−0.00416, −0.00376] | DIFFERS |
| L − D+, viable per event | −0.52070 | [−0.53011, −0.51151] | DIFFERS |

All six contrasts DIFFER, so each positive feature matters for the registered per-event measures.

### R9 — density family (primary: per-seed slopes on density, each at 97.5%)

| Density | Novel viable per event | Viable per event |
|---|---|---|
| 0.2 | 0.00127 | 0.72493 |
| 0.4 | 0.00971 | 0.40860 |
| 0.6 | 0.02865 | 0.28183 |
| 0.8 | 0.05570 | 0.20557 |
| 1.0 | 0.08014 | 0.16129 |

- Slope of novelty on density: +0.10187, 97.5% interval [+0.10128, +0.10246]. **SUPPORTED** (positive).
- Slope of viability on density: −0.66516, 97.5% interval [−0.67947, −0.65116]. **SUPPORTED** (negative).

Both novelty and viability move in the registered directions across the family.

### R10 — recording (primary: four contrasts, each at 98.75%)

| Arm | Novel viable per event | Viable per event |
|---|---|---|
| none | 0.00008 | 0.01342 |
| single | 0.00408 | 0.51921 |
| incl | 0.00452 | 0.49747 |

| Contrast | Mean | 98.75% interval | Verdict |
|---|---|---|---|
| single − none, novelty | +0.00400 | [+0.00386, +0.00415] | DIFFERS |
| single − none, viability | +0.50579 | [+0.49916, +0.51206] | DIFFERS |
| incl − single, novelty | +0.00044 | [+0.00023, +0.00065] | DIFFERS |
| incl − single, viability | −0.02173 | [−0.02950, −0.01403] | DIFFERS |

Recording matters at all (single against none). Inclusive recording, with total mass held constant, raises novelty slightly and lowers viability.

### R11 — refrain (primary: two contrasts, each at 97.5%)

| Arm | Return rate | Saturation | Novel viable per event | Viable per event |
|---|---|---|---|---|
| canon | 0.82304 | 0.00957 | 0.00400 | 0.51768 |
| cap (0.2) | 0.82293 | 0.00957 | 0.00403 | 0.52053 |
| uncap | 0.83983 | 0.01432 | 0.00262 | 0.50732 |

- Return rate, cap − canon: −0.00011, 97.5% interval [−0.00014, −0.00008]. **NOT SUPPORTED.**
- Saturation, uncap − cap: +0.00475, 97.5% interval [+0.00461, +0.00489]. **SUPPORTED** (the ceiling lowers saturation).

The return-rate diagnostic sat near its ceiling at baseline (about 0.82 of routed steps re-traverse a pair from the previous 50), so there was little room for the pull to raise it. This is a property of the diagnostic as registered; the registered decision stands.

### R12 — residual subject (primary: faithfulness, 95%; identity)

- Identity: 300 seeds, **0 mismatches** between output sequences with and without the residual summary.
- Faithfulness: mean r = +0.99468, 95% interval [+0.99461, +0.99476]. **FAITHFUL** under the registered rule (lower bound ≥ 0.8).

### R13 — in-degree control (primary: two contrasts on novelty, each at 97.5%)

| Arm | Novel viable per event | Viable per event |
|---|---|---|
| C1 (canonical) | 0.00416 | 0.51834 |
| C5 (shuffle) | 0.00452 | 0.44962 |
| RI (in-degree only) | 0.00379 | 0.54696 |

- RI − C1, novelty: −0.00037, 97.5% interval [−0.00057, −0.00017].
- C5 − RI, novelty: +0.00073, 97.5% interval [+0.00054, +0.00092].
- **Verdict: BEYOND IN-DEGREE.** A random base with the canonical in-degree does not reproduce the shuffle's novelty; the shuffle exceeds it. In-degree alone is not sufficient.

RI also differs from C5 in out-degree, in self-loop count, and in the placement of canonical weights. The test shows that in-degree alone does not account for the shuffle's gain. It does not show which of those other features does.

## Post hoc reading (not registered)

The registered measure is per event, and R8 shows that the event rate changes strongly with the intensity feedback. To check how far the per-event contrasts reflect that, I computed the same quantities per 1 000 steps from the same runs. This was done after the registered analysis and is descriptive.

| Arm | Novel viable per 1 000 steps | Viable per 1 000 steps |
|---|---|---|
| R8 D+ | 2.61 | 338 |
| R8 D0 | 2.67 | 135 |
| R8 Dm | 2.63 | 92 |
| R8 L | 0.04 | 0.07 |
| R9 densities 0.2 / 0.4 / 0.6 / 0.8 / 1.0 | 0.82 / 6.29 / 18.55 / 36.08 / 51.91 | — |
| R10 none / single / incl | 0.05 / 2.64 / 2.93 | — |
| R11 canon / cap / uncap | 2.59 / 2.61 / 1.70 | — |

Readings, as post hoc:

- **R8.** Per 1 000 steps, the novel viable output is the same with and without intensity feedback. The per-event novelty rise in D0 and Dm comes from the lower event count. What the intensity feedback changes is the volume of viable output, which falls by more than half when it is removed.
- **R9.** Per step, novelty grows strongly with density, consistent with the per-event result.
- **R10.** Per step, the inclusive recording produces about 11% more novel viable output than single labelling.
- **R11.** Per step, the uncapped pull reduces novel viable output. The capped pull does not change it.

These readings are candidates for a further registration, not findings.

## What the registered results mean for the paper's claims

- **§3, position on positive flow.** The three commitments each have a measurable consequence. Removing additive endorsement collapses both novelty and viability. Removing intensity feedback reduces viable output by more than half without changing novel viable output per step. The position is not a decoration: each commitment does something measurable, and the claim is restricted to the measured consequences.
- **§6, connection and viability trade.** Supported across the density family (R9). The trade is not a property of the canonical arrangement alone.
- **§6, in-degree.** R13 does not support the reading that in-degree is the candidate explanation for the shuffle's novelty gain.
- **§7, disjunctive synthesis, recorded inclusively.** Inclusive recording raises novelty slightly and lowers viability. Recording matters at all (R10).
- **§7, refrain.** The registered test is not supported. The ceiling lowers saturation, but the pull does not raise return rate at the registered cap, and the diagnostic is near its ceiling.
- **§7, residual subject.** The faithfulness test is passed, and the identity check holds. Faithfulness is high, but the correlation is computed between a slow average and a window of the same walk, which is concentrated on few zones, so part of the high value may reflect that concentration. No shuffled-summary control was registered.
- **§7, external-stream test.** Not run. It requires an input the model does not have.

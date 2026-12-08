# Registration 20: the Numogram against a reachability- and path-matched comparison (v6)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow20.py`, `run20.py` and `analyze_register20.py`. Fresh seeds are 14910–15209 (n = 300). Seeds 1–14909 were used by earlier registers and are not used here. Outcome data for seeds ≥ 14910 had not been generated or viewed at the time of sealing.

Disclosure on consumed seeds: before sealing, the construction was checked statically on consumed seeds 8100–8109 (reachable set and hop histogram; no outcome used for the choice of construction). A smoke test ran the two arms on consumed seed 8100 and printed their outputs, including jump counts (path-matched 29, canonical 108). Those outputs were not used to choose or change anything in this registration. They show that jump frequency is not matched by this construction, and the jump check below is registered with that known risk.

## 0. Question

Register 17 showed that, under v6, the canonical arrangement's advantage over a connected shuffle follows reachability: with reachability matched, the arrangement contrast is not distinguished. Register 17's matched shuffle, however, did not match jump frequency (63.9 against 80.6 jumps per run), and the reachable set alone does not fix how the flow travels through the gates.

This register asks whether the Numogram's arrangement adds novel viable output beyond both its reachable set and its path-length structure (the hop histogram of its shortest gate paths). It also reports whether jump frequency is matched, as a pre-specified check.

## 1. Model and code

- Desire, parameters, intensity, output rule (v6, `SPEC_v6_ROUTING.md`), viability and novelty: as in Register 16. Intensity has no feedback term (v6; the v7 feedback term is not used here).
- Module: `flow20.py`, a copy of `flow16.py` with one new gate option, `gates = "path_matched"`, implemented by `path_matched_edges(seed)`:
  - Start from the canonical non-loop gates, with their weights.
  - Repeat up to 2 000 times: pick two gates (a, b, w₁) and (c, d, w₂) at random; replace them with (a, d, w₁) and (c, b, w₂). Reject the swap if it would create a self-loop or a duplicate gate.
  - Accept the swap only if (i) the reachable ordered pairs equal the canonical set (74 of 90), and (ii) the hop-count histogram of shortest gate paths equals the canonical histogram, (0, 25, 25, 16, 7, 1) for hop counts 0–5.
  - Degrees are preserved. Self-loops are carried unchanged.
  - Deterministic per seed: `random.Random(seed·611953 + 23)`.
- Checks before sealing: the canonical arm of `flow20` equals `flow16` exactly on seed 8100. On seeds 8100 and 8101 the path-matched construction has the canonical reachable set and histogram, and its edges differ from the canonical edges.

## 2. Arms

Common to all arms: desire on; processing v6 on; output tuples of variable length; events identical across arms in every run (events do not depend on routing without feedback).

- **CANON.** Canonical gates (the Numogram as encoded).
- **SHUFP.** Path-matched shuffle, as in §1.

Seeds 14910–15209 (n = 300). Each seed runs both arms. Paired by seed.

## 3. Primary contrasts

Two primaries, each at 97.5% (α = 0.025 two-sided), percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`. Interval indices 125 and 9 874.

- **P1. Novel viable per event, CANON − SHUFP.** Whether the Numogram's arrangement adds novelty beyond its reachable set and path-length structure.
- **P2. Viable per event, CANON − SHUFP.** The same contrast for viability.

Verdict for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise.

## 4. Pre-specified jump check

Jump frequency is reported as a check, not as a primary. Let J̄_C and J̄_S be the mean non-gated jumps per run in CANON and SHUFP over the 300 seeds.

- **Jump check PASSES** if |J̄_C − J̄_S| ≤ 0.10 × J̄_C.
- **Jump check FAILS** otherwise.

## 5. How the result will be read

These readings are fixed in advance.

- **Numogram-specific novelty (the aim).** If P1 DIFFERS positive AND the jump check passes, the Numogram's arrangement adds novel viable output beyond its reachable set, its path-length structure and its jump frequency, at the resolution tested. This is the only reading that supports a Numogram-specific claim.
- **P1 DIFFERS positive, jump check fails.** The arrangement contrast is positive, but jump frequency differs between the arms. The result cannot be attributed to the Numogram's arrangement as such. It is reported as a path-matched contrast with unmatched jumps, and no Numogram-specific claim is made.
- **P1 NOT DISTINGUISHED or DIFFERS negative.** The Numogram's arrangement does not add novelty beyond its reachable set and path-length structure at the resolution tested. The Numogram-specific claim is not supported.
- **P2.** Read with P1. A viability difference alone is not a claim about creative production.

## 6. Descriptive (not tested)

- Events per arm, and whether they are identical in every run.
- Per arm: unreachable pairs; jumps per run; runs with any jump; mean flow length; length-1 flows per run; distinct outputs per run; novel viable output per run.
- Number of seeds where SHUFP's edges equal CANON's (expected: none).
- Per-seed jump ratio SHUFP/CANON (median and spread).

## 7. Limits fixed in advance

- **Jump frequency is not matched by construction.** It is an outcome of the walk, and the construction fixes only the static properties of the gate graph. §4 reports whether it matched.
- **Path-length matching is one construction.** The histogram is matched; the path-weight sums and the W_p-dependent tie-breaks are not.
- **Tie-break by W_p.** Route choice uses W_p, which grows with traversals, so routes depend on run history.
- **Output length.** Outputs have variable length. Length-1 flows are reported.
- **One substrate.** Conditional on the v5 parameters and the v6 rule as specified.
- **No readback test.** This register does not test whether the record or a stream reaches the outputs.

## 8. Run order and seal discipline

1. This file, `flow20.py`, `run20.py` and `analyze_register20.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 14910 14960 15010 15060 15110 15160; do python3 run20.py $s $((s+50)); done`
   Completed chunks are not rerun. An incomplete chunk is rerun from its start. Each chunk is committed only when it has 100 rows.
3. Join the chunks in seed order into `register20_14910-15209.jsonl` (600 rows: 300 seeds × 2 arms).
4. Run `python3 analyze_register20.py > analysis_register20.txt`.
5. The result is written to `REGISTER_20_RESULT.md`. Any departure from this file is reported as a departure.

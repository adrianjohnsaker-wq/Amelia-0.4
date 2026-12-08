# Registration 16: v6 baseline (processing on or off; canonical or shuffled gates)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow16.py`, `SPEC_v6_ROUTING.md`, `run16.py` and `analyze_register16.py`. Fresh seeds are 13710–14009. Seeds 1–13709 were used by Registers 1–15 and are not used here. Outcome data for seeds ≥ 13710 had not been generated or viewed at the time of sealing.

This is the first register under the corrected output rule (v6, output = flow; `SPEC_v6_ROUTING.md`). It re-tests the baseline claims that the manuscript relies on, under the corrected model. Every earlier register used the v5 output rule, in which the desire walk's later choices did not reach the output. Their results are not carried over into this register.

## 0. Questions

- **Q1.** Does processing add novel viable output over the flow alone, under v6? (v5 Q1, §5.1.)
- **Q2.** Does the canonical arrangement give more viable output than a degree-preserving shuffle, and less novelty, under v6? (v5 R1b, R13, §5.2.)

## 1. Model and code

- Desire: as v5. Parameters unchanged: T = 20 000, K = 4, ε = 0.05, b₀ = −1.0, b₁ = 0.1, λ = 0.02, γ = 0.5, κ = 1.0.
- Output rule: v6 (`SPEC_v6_ROUTING.md`). The output is the flow through the gates between desire's targets. Routes are shortest gate paths, with ties broken by the sum of gate weights plus W_p. Where no gate path exists, the step is a non-gated jump, which adds nothing to W_p and is counted separately.
- Module: `flow16.py`. Checked before sealing: the no-processing arm reproduces `flow5.run` on event, viable and novel-viable counts (seed 8100); routes are shortest gate paths (27 000 random routes, no violations); recorded outflow equals the number of gate steps; deterministic across repeats.

## 2. Arms

Common to all arms: desire on; output tuples of variable length; novelty and viability as in §3.4 of the manuscript, applied to the full output.

- **NONE.** Processing off. The output is the raw desire walk (four zones). This is the reference for Q1.
- **CANON.** v6 routing on the canonical 25 non-loop gates, with canonical weights.
- **SHUF.** v6 routing on the degree-preserving shuffle of the canonical gates (`flow5.shuffled_edges(seed)`), with weights carried. In- and out-degree and self-loops are preserved.

Seeds 13710–14009 (n = 300). Each seed runs all three arms. Paired by seed.

## 3. Outcomes per run

Events; viable output; novel viable output; distinct outputs; novel viable per event (nvp); viable per event; gate steps; non-gated jumps; mean flow length; flows of length 1.

## 4. Primary tests

Four contrasts, each on the seed-paired difference, at 98.75% (α = 0.0125 two-sided). The interval is the sorted bootstrap means at indices 62 and 9 937, percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`.

- **C1.** nvp, CANON − NONE. Q1.
- **C2.** viable per event, CANON − NONE. Q1 (the cost side).
- **C3.** nvp, SHUF − CANON. Q2.
- **C4.** viable per event, SHUF − CANON. Q2.

Decision for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise. No equivalence claim is made.

## 5. Descriptive (not tested)

- Events per arm, and whether they are identical across arms (expected: yes, since the event rule depends only on intensity).
- Gate steps, non-gated jumps, and the number of runs with any jump, for CANON and SHUF.
- Mean flow length and flows of length 1 per arm.
- Novel viable output per 1 000 steps and distinct outputs per arm.

## 6. What would count against the baseline

- If C1 is NOT DISTINGUISHED, processing adds no novel viable output under v6, and the v5 Q1 finding does not carry over.
- If C3 DIFFERS negatively, or C4 DIFFERS positively, the shuffle does not show the v5 direction under v6. The v5 claim about the canonical arrangement would then not hold in the corrected model.
- A large jump count in CANON with none in SHUF would mean the Q2 contrast partly measures reachability. This is reported as a limit below and is not a registered outcome.

## 7. Limits fixed in advance

- **Reachability confound in Q2.** The canonical gates leave 16 of 90 ordered zone pairs unreachable (for example, zone 3 cannot reach zone 0), so CANON routes use direct jumps. The shuffled gates connect every pair, so SHUF routes never jump. C3 and C4 therefore compare an arrangement with a graph that is also more connected. The jump counts in §5 show the size of this difference. The registration does not claim that a difference is due to arrangement alone.
- **Tie-break by W_p.** Route choice among equal-length paths is weighted by W_p, which grows by κ per traversal and quickly dominates the canonical weights. The routes therefore depend on the run's history, not only on the arrangement.
- **Variable length.** Outputs have variable length. A flow of length 1 (all four targets equal) is viable vacuously and is counted in §5.
- **One substrate.** Conditional on the v5 parameters, the canonical weights, and the v6 rule as specified.
- **No readback test.** This register does not test whether the record or a stream reaches the outputs. That is the next step after this baseline.

## 8. Run order and seal discipline

1. This file, `flow16.py`, `SPEC_v6_ROUTING.md`, `run16.py` and `analyze_register16.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 13710 13760 13810 13860 13910 13960; do python3 run16.py $s $((s+50)); done`
   Completed chunks are not rerun. An incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register16_13710-14009.jsonl` (900 rows).
4. Run `python3 analyze_register16.py > analysis_register16.txt`.
5. The result is written to `REGISTER_16_RESULT.md`. Any departure from this file is reported as a departure.

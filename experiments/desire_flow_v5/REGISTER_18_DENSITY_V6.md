# Registration 18: density family under the v6 output rule

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow16.py` (with the density arm), `run18.py` and `analyze_register18.py`. Fresh seeds are 14310–14609. Seeds 1–14309 were used by earlier registers and are not used here. Outcome data for seeds ≥ 14310 had not been generated or viewed at the time of sealing.

## 0. Question

Register 9 (v5) found that across a family of topologies, novelty rises with density and viability falls: the connection–viability trade of §6. Register 9 ran under the v5 output rule, in which the desire walk's later choices did not reach the output. Its result is not carried over.

Register 17 found that, under v6, the novelty and viability differences between arrangements follow reachability, not arrangement. Density changes reachability directly: adding gate cells adds reachable pairs and removes jumps. This register asks whether the density trade holds under v6, when outputs are formed by routing through the gates.

## 1. Model and code

- Desire, parameters, output rule (v6, `SPEC_v6_ROUTING.md`), viability and novelty: as in Registers 16 and 17.
- Density graphs: `flow12.density_edges(seed, d)`, with round(100·d) cells on the 10 × 10 grid, uniform weight 1.0, self-loops allowed (not used for routing), every zone with at least one outgoing cell. Routing uses the non-loop cells only.
- Module: `flow16.py`, new arm `density` (`gates = "density"`, `d`). Checked before sealing: the canonical arm is unchanged on seed 8100 (viable 12 284, novel viable 51, distinct 203, gate steps 38 962, jumps 108). At d = 0.2 on seed 8100, 43 pairs are unreachable and routes jump 5 010 times. At d = 1.0, every pair is reachable and there are no jumps.

## 2. Arms

Common to all arms: desire on; processing v6 on; output tuples of variable length.

- **D020, D040, D060, D080, D100.** Density d = 0.2, 0.4, 0.6, 0.8, 1.0.

Seeds 14310–14609 (n = 300). Each seed runs all five arms. Each seed's five densities share one generator seed, so the arms differ in density alone.

## 3. Primary tests

For each seed, an ordinary least squares slope on density (five points) of novel viable output per event (P1) and of viable output per event (P2). Two primaries, each at 97.5% (α = 0.025), percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`, indices 125 and 9 874.

- **P1. Novelty rises with density.** SUPPORTED if the lower bound of the mean slope is above 0.
- **P2. Viability falls with density.** SUPPORTED if the upper bound of the mean slope is below 0.
- **Trade across density.** SUPPORTED only if P1 and P2 are both SUPPORTED. This is the same rule as Register 9.

No equivalence claim is made.

## 4. Descriptive (not tested)

- Events per arm, and whether they are identical across densities (expected: yes, since the event rule depends only on intensity).
- Per arm: unreachable pairs; non-gated jumps per run; mean flow length; length-1 flows per run; distinct outputs per run; novel viable output per run.

## 5. What would count against the trade under v6

- If P1 is NOT SUPPORTED, novelty does not rise with density under v6, and the Register 9 trade does not carry over to the corrected output rule.
- If P2 is NOT SUPPORTED, viability does not fall with density, and the trade in §6 is not supported under v6.
- If P1 and P2 are both supported, the trade holds under v6. Register 17 shows the arrangement effect is reachability-driven, so the density result would then be read as a reachability effect as well: density changes which pairs are accessible through the gates.

## 6. Limits fixed in advance

- **Reachability and density are not separated.** Density changes the reachable pairs and the number of jumps together. This register does not separate them; Register 17 found that jump counts and reachable sets can differ.
- **Uniform weights.** Density arms use uniform weights, so this tests topology, not the canonical weights. Tie-breaks in route choice use W_p, which grows with traversals.
- **Self-loops.** Self-loop cells are present in the density graphs but do not route. Cells that are only self-loops leave their zone with no route out, which is counted as an unreachable pair.
- **Variable length.** Outputs have variable length. Length-1 flows are counted in §4.
- **One substrate.** Conditional on the v5 parameters and the v6 rule as specified.
- **No readback test.**

## 7. Run order and seal discipline

1. This file, `flow16.py`, `run18.py` and `analyze_register18.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 14310 14360 14410 14460 14510 14560; do python3 run18.py $s $((s+50)); done`
   Completed chunks are not rerun. An incomplete chunk is rerun from its start.
3. Join the chunks in seed order into `register18_14310-14609.jsonl` (1 500 rows).
4. Run `python3 analyze_register18.py > analysis_register18.txt`.
5. The result is written to `REGISTER_18_RESULT.md`. Any departure from this file is reported as a departure.

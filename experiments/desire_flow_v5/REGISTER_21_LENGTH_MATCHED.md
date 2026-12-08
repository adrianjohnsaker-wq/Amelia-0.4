# Registration 21: routing against a length-matched unrouted walk (v6)

Status: **sealed before any run on the registered seeds.** The seal is the commit that adds this file together with `flow21.py`, `run21.py` and `analyze_register21.py`. Fresh seeds are 15210–15509 (n = 300). Seeds 1–15209 were used by earlier registers and are not used here. Outcome data for seeds ≥ 15210 had not been generated or viewed at the time of sealing.

Disclosure on consumed seeds, made before sealing:
- The length-matched control was built and checked on consumed seed 8100. The routed arm reproduces `flow16` exactly there.
- A smoke test on seed 8100 printed both arms' outcomes. On that one seed the length-matched control had **higher** novel viable output per event than routing (0.00531 against 0.00393). That observation is not evidence, and it did not change the control's design. The design below was fixed on the principles in §1 before the smoke test was printed.

## 0. Question

Register 16 (C1) found that routing raises novel viable output per event above no routing (+0.00064). The unrouted arm emits four-zone tuples, while routed outputs are longer (mean length about 4.0 against 4.0 for the walk's four zones, but with intermediate zones; see §5). Novelty is counted on full output tuples, and longer tuples are more often novel, so part of Register 16's gain could be a length effect.

This register asks whether routing raises novel viable output per event **at matched output length**.

## 1. The control

For each event in the routed (CANON) arm:

1. The routed output has length L (the number of zones in the flow).
2. A length-matched unrouted output is built from the same starting zone, s₀ = item[0], by L − 1 further walk steps. Each step draws the next zone with probability proportional to W_t[s][j] + ε over j ≠ s, using W_t as it stood at the start of the event. Self-steps are excluded, because routed outputs never repeat a zone consecutively. No gate is used, no route is taken, and nothing is written to W_p.
3. Its viability is computed with the same W_d and θ as the routed output. Its novelty is computed against a separate archive of control tuples.

The control's draws come from a separate generator, `random.Random(seed·15485863 + 31)`. They do not touch desire's random stream, so the routed arm's events, outputs and W_p are unchanged. The routed arm reproduces `flow16.py` exactly (checked on seed 8100).

The control is matched on length **per event**, so the two arms have the same length distribution by construction. The check in §6 confirms it.

## 2. Arms

- **CANON.** Routed output through the canonical gates (v6), as in Register 16.
- **LEN.** Length-matched unrouted walk, computed inside the same CANON run as in §1.

Both arms come from the same runs and seeds 15210–15509, so comparisons are paired by seed and by event.

## 3. Primary contrasts

Two primaries, each at 97.5% (α = 0.025 two-sided), percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`. Interval indices 125 and 9 874.

- **P1. Novel viable per event, CANON − LEN.** Whether routing adds novelty at matched length.
- **P2. Viable per event, CANON − LEN.** The same for viability.

Verdict for each: DIFFERS (positive or negative) if the interval excludes 0; NOT DISTINGUISHED otherwise.

## 4. How the result will be read

- **P1 DIFFERS positive.** Routing adds novel viable output per event at matched output length. The routing half of the aim survives the length control.
- **P1 NOT DISTINGUISHED.** At matched length, routing does not add novelty at the resolution tested. Register 16's C1 is then explained by output length.
- **P1 DIFFERS negative.** At matched length, the unrouted walk has more novel viable output than routing. The routing claim of Register 16 does not hold at matched length.
- **P2** is read with P1. A viability difference alone is not a claim about creative production.

## 5. Descriptive (not tested)

- Events (identical in both arms, since they share a run).
- Mean output length per arm, and the distribution of lengths (share of length 1, 2, 3, 4, 5 and above).
- Distinct outputs per run and novel viable output per run, per arm.
- Gate steps and jumps per run (CANON only).

## 6. Checks

- **Length matched per event.** For every event, the control's length equals the routed length. The analyser reports the number of seeds in which the two arms' mean lengths are identical, which must be 300 of 300 because the match is per event.
- **Routed arm unchanged.** The CANON arm's outputs equal those of `flow16` canonical on the same seeds (the check was run on consumed seed 8100 before sealing).

## 7. Limits fixed in advance

- **One length-matched construction.** The control continues the walk from its starting zone with self-steps excluded. Other unrouted constructions (for example, a walk drawn from the uniform distribution, or from W_d alone) are not tested.
- **The control uses the desire walk's weights.** It is not a random sequence. A control that is uniform in zone choice would be a different null.
- **Matched on length, not on content.** Routed and unrouted outputs differ in which zones they visit, and in how often those zones repeat. The control matches length only.
- **Viability.** Unrouted pairs are endorsed by desire only where the walk happens to choose endorsed pairs. Routed pairs are endorsed by construction more often. The viability contrast (P2) therefore carries a definitional component (§3.4 of the manuscript).
- **Tie-break by W_p.** Route choice uses W_p, so routes depend on run history. The control does not depend on W_p.
- **One substrate.** Conditional on the v5 parameters and the v6 rule as specified.

## 8. Run order and seal discipline

1. This file, `flow21.py`, `run21.py` and `analyze_register21.py` are committed together. That commit is the seal.
2. Run in 50-seed chunks with `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`:
   `for s in 15210 15260 15310 15360 15410 15460; do python3 run21.py $s $((s+50)); done`
   Each run writes two rows per seed (CANON and LEN). Completed chunks are not rerun. An incomplete chunk is rerun from its start. Each chunk is committed only when it has 100 rows.
3. Join the chunks in seed order into `register21_15210-15509.jsonl` (600 rows: 300 seeds × 2 arms).
4. Run `python3 analyze_register21.py > analysis_register21.txt`.
5. The result is written to `REGISTER_21_RESULT.md`. Any departure from this file is reported as a departure.

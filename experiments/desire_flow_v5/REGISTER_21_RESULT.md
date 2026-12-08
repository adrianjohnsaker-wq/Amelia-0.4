# Result: Registration 21 (routing against a length-matched unrouted walk, v6)

Registration: `REGISTER_21_LENGTH_MATCHED.md`, sealed at commit `6388ad3e`. Fresh seeds 15210–15509 (n = 300, two arms paired within each run, 600 rows). Analyser: `analyze_register21.py`, run unchanged. Output: `analysis_register21.txt`. Joined data: `register21_15210-15509.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run21.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 100 rows (50 seeds × two arms). No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 100 rows. The background loop committed the chunks as they completed; the first chunk was committed by the loop before a manual commit was attempted, which found nothing to commit.
- **No registered test was changed.** No seed was excluded.
- **Disclosed before sealing:** the length-matched control was checked on consumed seed 8100, where its novelty per event was higher than routing's (0.00531 against 0.00393). The design was not changed in response. This registered result is in the same direction.

## Registered verdicts

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable per event, CANON − LEN | −0.001184 | [−0.001271, −0.001101] | DIFFERS (negative) |
| P2. Viable per event, CANON − LEN | +0.001834 | [+0.001375, +0.002298] | DIFFERS (positive) |

## Reading, as fixed in advance

The registration fixed this reading before the run: P1 DIFFERS negative means that, at matched output length, the unrouted walk has more novel viable output per event than routing. The routing claim of Register 16 does not hold at matched length.

- **P1 DIFFERS negative. The routing claim does not hold at matched output length.** The gain that Register 16 reported (C1, +0.00064 per event) is a length effect, and at matched length routing reduces novel viable output per event.
- **P2 DIFFERS positive, but tiny.** Routed viability is 0.89966 against 0.89783, a difference of 0.2%. Read with P1, this is not a claim about creative production.

## Arm summaries

| Arm | Events per run | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Mean length |
|---|---|---|---|---|---|---|
| CANON (routed) | 12 969.1 | 0.89966 | 0.00191 | 24.8 | 141.5 | 4.0067 |
| LEN (unrouted, matched length) | 12 969.1 | 0.89783 | 0.00309 | 40.1 | 182.3 | 4.0067 |

Novel viable output per 1 000 steps: CANON 1.238, LEN 2.006.

## Checks

- **Length matched per event.** Mean output length is identical in both arms in every seed (300 of 300). The match is per event, so the length distributions are identical by construction.
- **Events identical.** The two arms share one run, so their event counts are identical in every seed (300 of 300).
- **Routed arm unchanged.** The CANON arm reproduces `flow16` canonical on seed 8100 (checked before sealing).

## Descriptive (not tested)

- CANON gate steps per run 38 932; jumps per run 61.95; length-1 flows per run 0.42.
- Routing reduces the number of distinct outputs per run, from 182 to 142, and the novel viable output per run, from 40 to 25.

## Post hoc (not registered)

The per-1 000-step rates, the length-1 counts and the distinct-output comparison were computed after the registered analyser ran, from the same data. They are descriptive.

## What this changes

Register 16's C1 (routing raises novel viable output per event) is explained by output length. Under the registered length control, routing lowers novel viable output per event and per run, and it leaves viability essentially unchanged. The claim that routing through the Numogram's gates raises creative output is not supported in this substrate, on the measures used.

## Limits

- **One length-matched construction.** The control continues the walk from the same starting zone, with weights from the desire walk and self-steps excluded. A different unrouted null, such as a uniform zone choice, could give a different result.
- **Matched on length, not content.** Routed and unrouted outputs differ in which zones they visit, and in how often those zones repeat.
- **Viability is definitional in part.** Routed pairs are endorsed by construction more often than walk pairs.
- **One substrate.** Conditional on the v5 parameters and the v6 rule as specified.
- **No readback test.**

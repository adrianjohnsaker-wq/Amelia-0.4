# Registrations 29 and 30: the non-gated jump extension (SPEC_v10_JUMP.md)

Status: **sealed before any run on the registered seeds.** Sealed with `SPEC_v10_JUMP.md`, `flow_v9.py` (scope option), `run_v10.py`, `analyze_v10.py`. The extension is labelled throughout: it is not the Numogram substrate, and results from it are not results about the Numogram alone.

## Registrations

- **Register 29 (jump effect).** Seeds 17 810–18 109 (n = 300). Arms NOJUMP (j = 0) and JUMP_WARP (j = 0.1, scope `warp`).
  - P1. Novel viable outputs per event, JUMP_WARP − NOJUMP.
  - P2. Viable outputs per event, JUMP_WARP − NOJUMP.
- **Register 30 (scope control).** Seeds 18 110–18 409 (n = 300). Arms JUMP_WARP (j = 0.1, scope `warp`) and JUMP_ANY (j = 0.1, scope `any`).
  - P1. Novel viable outputs per event, JUMP_WARP − JUMP_ANY.
  - P2. Viable outputs per event, JUMP_WARP − JUMP_ANY.

Common: τ = 0 (greedy), w = 1, leak = 0; seed as the unit, paired by seed; percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`; two-sided 97.5% per primary.

## Disclosures

- **Rate chosen after a sweep.** j = 0.1 with τ = 0 was picked after the exploratory sweep on seeds 17 700–17 705 (`v9_explore/NOTES.md`, section 7), as the middle of the rates tried where Warp was left and viability was highest. The sweep's seeds are not registered seeds.
- **Scope control added after the sweep, before any registered run.** Register 30 was added because the Warp restriction is the thing under test.
- **Smoke test on seeds 17 700–17 701** with the runner, to check it runs and writes rows. Its outcomes were not used for any decision and are not reported.
- **Not part of the registration:** the τ grid and the other j values are descriptive, from the sweep only.

## Run order and seal discipline

1. Seal commit: the files listed above.
2. Register 29: `python3 -u run_v10.py 29 S E out.jsonl` in 50-seed chunks, S from 17 810 to 18 060 in steps of 50. Each chunk writes `v10_chunks/register29_<S>-<E-1>.jsonl`. Expected rows per chunk: 100.
3. Register 30: the same, seeds 18 110 to 18 410 in steps of 50 (`register30_...jsonl`).
4. A chunk is committed only when its row count is complete. Completed chunks are not rerun.
5. Each register: join chunks in seed order and run `analyze_v10.py REG joined.jsonl`. Results to `REGISTER_29_RESULT.md` and `REGISTER_30_RESULT.md`.
6. Any departure is reported as a departure.

## Limits (fixed in advance)

- One extension, one jump rule, one rate for the primaries, one substrate parameter set.
- Viable output is rare, so the primary intervals may be wide. A near-zero interval is reported as it falls.
- Nothing here is a claim about the Numogram's own creative output.

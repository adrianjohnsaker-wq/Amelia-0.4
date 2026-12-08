# Registrations 31 and 32: the Numogram's own contribution to novel viable flow (SPEC_v11_NUMOGRAM_TEST.md)

Status: **sealed before any run on the registered seeds.** Sealed with `SPEC_v11_NUMOGRAM_TEST.md`, `flow_v9.py` (gate-list, transform and per-event hooks), `rewire.py`, `run_v11.py`, `analyze_v11.py`. Every arm runs the jump extension (rate 0.1, scope Warp, greedy choice), so any difference is a difference in Numogram structure.

## Registrations

- **Register 31 (topology).** Seeds 18 410–18 709 (n = 300). CANON (canonical 29 gates) and REWIRE (degree-preserving rewiring of the same 29 gates, seed-specific).
  - P1. Novel viable outputs per event, CANON − REWIRE.
  - P2. Viable outputs per event, CANON − REWIRE.
- **Register 32 (gate transform).** Seeds 18 710–19 009 (n = 300). CANON and NOTRANSFER (gate transform off; zones, memory and governor still run).
  - P1. Novel viable outputs per event, CANON − NOTRANSFER.
  - P2. Viable outputs per event, CANON − NOTRANSFER.

Common: τ = 0, w = 1, leak = 0; seed as the unit, paired by seed; percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`; two-sided 97.5% per primary.

## Disclosures

- **REWIRE removes the Warp trap.** The canonical graph has a closed class {3, 6} (`v9_explore/NOTES.md`, section 1). In all 20 rewired graphs checked (seeds 18 410–18 429), the rewired graph has no closed Warp class. So Register 31 compares the canonical topology, including its trap, with topologies that have no trap. A CANON advantage cannot be attributed to the trap alone, or to the arrangement alone; the register does not separate them.
- **The jump scope is defined by zone labels.** Under REWIRE, the jump still starts from zones 3 and 6, even though the rewired graph does not trap the flow there. This is part of the arm's definition.
- **Smoke test** on seeds 17 700–17 701 (exploratory, not registered) to check the runner writes rows. Its outcomes were not used and are not reported.
- **Descriptive measures** (where novel viable flow lives, by region, gate class and demon class) are reported as described in the spec, not as primaries.

## Run order and seal discipline

1. Seal commit: the files listed above.
2. Register 31: `python3 -u run_v11.py 31 S E out.jsonl` in 50-seed chunks, S from 18 410 to 18 660 in steps of 50. Each writes `v11_chunks/register31_<S>-<E-1>.jsonl`. Expected rows per chunk: 100.
3. Register 32: the same, seeds 18 710 to 19 010 in steps of 50 (`register32_...jsonl`).
4. A chunk is committed only when its row count is complete. Completed chunks are not rerun.
5. Each register: join chunks in seed order and run `analyze_v11.py REG joined.jsonl`. Results to `REGISTER_31_RESULT.md` and `REGISTER_32_RESULT.md`.
6. Any departure is reported as a departure.

## Limits (fixed in advance)

- One substrate, one jump rate, one scope, greedy choice.
- The rewiring is one construction. Other nulls are not tested.
- Viable output is rare; primary intervals may be wide.
- The descriptive measures show where the flow goes. They do not show that the Numogram causes creativity.

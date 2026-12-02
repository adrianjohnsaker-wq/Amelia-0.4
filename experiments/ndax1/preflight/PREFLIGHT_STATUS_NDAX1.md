# NDAX-1 pre-flight status — real substrate

Status: Pre-flight A run and passed. Counter inspection run; it exposes a gap in the encoder. Pre-flight B hashes NOT recorded, because the encoder is not frozen. Seal remains OPEN.

## Pinned sealed source

- Branch: `origin/ccr-9657afc8-pvj8qj`, commit `8debbeb7bb12d3f28e313c0cdc9cfcd2c37af95c`
- Run from a detached worktree of that commit; nothing copied into this branch.
- `experiments/ndax1/ndax1c.py` SHA-256 `7fe3bafa7d71085263729c13277f2973343d4c4107c87a5db820de4f5711a4a1`
- `FullNumogram.py` SHA-256 `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8` (matches the value the amendment records)
- `experiments/ndax1/anchor_exact.py` SHA-256 `43178683c00f9ae81ef9ffd88c1c1ba9e47ac7712bfa4ca7ea4727a1a89027ae` (matches AMENDMENT_2a-A1)

## Pre-flight A — exact reproduction (seeds 3000–3004, both cores, moderate, active α=2, uncapped)

Command: `cd experiments/ndax1 && python3 anchor_exact.py` in the pinned worktree.

Result: **fields compared 360, mismatches 0, exit 0.** This is the rule in AMENDMENT_2a-A1, which defines the pre-flight as bit-exact reproduction of the sealed 1c rows.

## Adapter

`ndax_adapter.py` implements `SubstrateAdapter` on `ndax1c.World` by subclassing. The sealed file is not modified. The subclass records parent ids in `_accept` and counts retirements in `retire`. The adapter's self-test (`NDAX1_SRC=<pinned checkout> python3 ndax_adapter.py`) passes.

Mapping onto the seal's layout (anchor mode):
- Composite id = entry id `e ≥ N_PRIM`; primitives are not composites.
- `alive` = `e ∈ ws`. Dead composites are retained in `efeat`, so the retention policy is **retained**, not pruned. Dead composites are excluded from composition, because sampling uses `ws` only.
- `composite_prune_count` = calls to `retire` (hazard evictions and FIFO cap).
- `shift_count` = 0 (no shift in anchor mode).

## Pre-flight B — on the real adapter, current encoder (NOT a recorded result)

Seed 3000, K = 1000: graded off and on give identical hash and next-100-draws. A graded RNG leak is detected.

**But the encoder has a gap, shown by a leak test.** A graded-path perturbation `U += 1e-9` leaves the hash and draws identical, so it passes. `U` is the controller's utility EMA. It enters `p = sigmoid(α·dpos + β·N + γ·U − θ)`, so it feeds back into acceptance. It is not in the encoder. A `zone` perturbation is caught only indirectly, through draws.

## Counter inspection — 1000 anchor-mode steps, seed 3000, real substrate

Mutated: `U, changes, composite_prune_count, connections_accepted_total, created, creation_attempts_total, events, hits_count, ia_count, n_arch, n_pass_act, n_pass_aff, next_composite_id, novel, substrate_step, sum_N, sum_d, sum_p, syz, viable_novel, zone`.

Unlisted mutated, with classification:

| Counter | Feeds back to creation or state? | Decision |
|---|---|---|
| `zone` | **Yes.** Routing state; sets `N = core.N[zone]`, which enters `p`. | **Must be added to the encoder** (uint64). |
| `U` | **Yes.** Enters `p` through `γ·U`. Float, so it does not fit the uint64 counter format. | **Must be added.** Needs a float encoding, e.g. new tag `0x04` with f64. Requires a spec amendment. |
| `created` | No. Equal to `next_composite_id − N_PRIM`. | Exclude as derived; name it. |
| `n_arch` | Only through the novelty archive, which determines the flag. Equal to `created`. | Exclude as derived; name it. |
| `novel`, `viable_novel`, `ia_count` | No. Logged. | Exclude as logged; name it. |
| `n_pass_act`, `n_pass_aff` | No. Logged. | Exclude as logged; name it. |
| `events`, `changes`, `syz` | No. Derived from routing. | Exclude as derived; name it. |
| `sum_p`, `sum_d`, `sum_N` | No. Accumulators for logged means. | Exclude as derived; name it. |
| `hits_count` | No. Used only in the test phase. | Exclude as logged; name it. |

Also not in the record layout: `flag`, `reuse`, `depth`. They feed only the logged `ia` count, not creation, in anchor mode. Name them as analysis-only in the seal, or add them to the composite record.

## Open decisions for the operator (blocking Pre-flight B recording)

1. Approve adding `zone` (uint64) and `U` (f64, new tag `0x04`) to the encoder. This is an amendment to the frozen layout. The current encoder falsely passes the `U` leak.
2. Confirm the exclusions in the table above, including whether `flag`/`reuse`/`depth` go in the composite record or are declared analysis-only.
3. After the encoder is frozen, re-run the self-tests, the adapter self-test, and Pre-flight B. Record B hashes only then.
4. Seal, then run 5100–5119 (not in this branch's scope, pending the seal).

## Amendment A1 — applied to the encoder (pending operator freeze)

- `zone` added as a uint64 counter (tag `0x03`).
- `U` added as a finite float64 counter (new tag `0x04`, IEEE-754 big-endian). Its type is fixed by name: `REQUIRED_FLOAT_COUNTERS`. Integers and NaN/inf are refused for it.
- `canonical_bytes` now refuses any counter not on the list, so an unlisted counter cannot be included silently.
- Counter name length: uint8, guard raises above 255 bytes (unchanged).

Re-run after A1:
- Encoder tests: 19/19 pass, including U sensitivity at `1e-9` and `nextafter`, zone sensitivity, and type guards.
- Harness self-test: all pass.
- Real adapter, seed 3000, K = 1000: Pre-flight B passes with the amended encoder.
- Leak test: a `U` perturbation on the graded path is now **detected** (was a false pass). A `zone` perturbation is detected.
- Counter inspection, 1000 anchor steps: the remaining unlisted mutated counters are `changes, created, events, hits_count, ia_count, n_arch, n_pass_act, n_pass_aff, novel, sum_N, sum_d, sum_p, syz, viable_novel`. All are classified as derived or logged in the table above, and none feeds back into `p` or into composition. They must be named as excluded in the seal.

Pre-flight B hashes are still NOT recorded. The encoder is amended but not yet frozen. Freezing it, and recording the B hashes against the frozen encoder, awaits operator confirmation.

## Freeze and Pre-flight B (superseded by the A2 record below)

- Encoder frozen at amendment A1. File hashes are in `ENCODER_FROZEN.json`.
- Pre-flight B on the frozen encoder: seed 3000, K = 1000, probe 100. Hashes identical (`2d37c4a1…be302a`), next-100 draws identical. Result in `PREFLIGHT_B_RESULT.json`.
- The B seed (3000, K = 1000) is the harness default. The seal should confirm it.
- Pre-flight A: PASS (360/360, see above).
- Remaining seal items: the retention-policy note (retained, dead composites excluded from composition), the named-exclusion list (already in the spec), the 1c reward line, and the seal itself. Seal not yet run.

## Final pre-seal record (A1+A2, K = 20,000)

- Pre-flight B, seed 3000 (in the anchor window 3000–3004), K = 20,000, probe 100, true core: hash `3e30d5bec9e5284afbc0eac4dd3ef8c9030283ea71a19d7b5642b3e864f4cb85` for both graded off and on; next-100 draws identical; **PASS**. 12,759 composites created, 12,561 retired. Recorded in `PREFLIGHT_B_RESULT_A2_K20000.json`.
- A1-only K=20000 result: same hash (`PREFLIGHT_B_RESULT_A1_K20000.json`). K=1000 result superseded.
- Float invariant recorded from inspection (spec, section "Float invariant"; `ENCODER_FROZEN.json`).
- Pre-flight A: PASS, 360/360.

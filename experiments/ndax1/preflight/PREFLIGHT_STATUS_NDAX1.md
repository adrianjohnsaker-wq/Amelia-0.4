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

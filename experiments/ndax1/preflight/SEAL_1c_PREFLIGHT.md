# Seal — 1c substrate-hash pre-flight (pre-pilot)

Casts the seal for the substrate-state hash and the pre-flights, against the real NDAX-1 substrate.

## Sealed substrate source

- Branch `origin/ccr-9657afc8-pvj8qj`, commit `8debbeb7bb12d3f28e313c0cdc9cfcd2c37af95c`.
- `experiments/ndax1/ndax1c.py` SHA-256 `7fe3bafa7d71085263729c13277f2973343d4c4107c87a5db820de4f5711a4a1`
- `FullNumogram.py` SHA-256 `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8`
- `experiments/ndax1/anchor_exact.py` SHA-256 `43178683c00f9ae81ef9ffd88c1c1ba9e47ac7712bfa4ca7ea4727a1a89027ae`

## Frozen encoder

- Files and hashes: `ENCODER_FROZEN.json` (encoder version A1+A2). Files: `substrate_hash.py`, `test_substrate_hash.py`, `ndax_preflight.py`, `ndax_adapter.py`, `SUBSTRATE_HASH_SPEC.md`.
- A1: `zone` (uint64) and `U` (float64, tag `0x04`) added. Unlisted counters refused.
- A2: non-finite floats raise; -0.0 canonicalised to +0.0. No-op on valid features.

## Field 1 — substrate-hash definition pointer

`experiments/ndax1/preflight/SUBSTRATE_HASH_SPEC.md`, with `substrate_hash.py` as the sole encoder. Record layout, counter list and named exclusions are in that spec.

## Field 2 — retention policy

**Retained.** Dead composites stay in `World.efeat`, `members`, `birth`, `depth` and `flag`. `World.retire` removes an entry only from the working set `ws`. Dead composites are **excluded from composition**, since sampling draws only from `N_PRIM + ws`. They are **included** in the substrate hash, with `alive` as a field.

## Field 3 — float invariant (recorded from inspection)

Composite and target features are computed as sums of positive uniforms reduced by fmod. Under this construction, features are finite and in [0, 1). NaN, ±Inf and -0.0 cannot arise.

- Inspected at `8debbeb7`: `World.__init__` (feats, targets, WL, WR are `random.random()`), and `World._accept` (`feat = fmod(sum(WL·fL + WR·fR), 1.0)`) in `ndax1c.py`.
- Checked on the stored values: 51,140 (true) and 56,220 (shuffled) at K = 20,000, seed 3000. 0 violations in both.
- Scope: the write sites are shared by both cores; only the edge set differs.

## Field 4 — Pre-flight A (anchor reproduction)

Seeds 3000–3004, true and shuffled cores, moderate viability, active α = 2, uncapped. `anchor_exact.py`: **360 / 360 fields, 0 mismatches. PASS.**

## Field 5 — Pre-flight B (two-run invariance, both cores)

Seed **3000**, **K = 20,000**, probe **100** next draws, encoder A1+A2. Script: `run_preflight_b.py`. Record: `PREFLIGHT_B_RESULT.json`.

| Core | Hash, graded off = on | Next-100 draws | Composites created / retired | Result |
|---|---|---|---|---|
| true | `3e30d5bec9e5284afbc0eac4dd3ef8c9030283ea71a19d7b5642b3e864f4cb85` | identical | 12,759 / 12,561 | **PASS** |
| shuffled | `e9721f9d1b57d6f5aac64b48eb85d3b8371bc7ba2646c0be00c25db14fdd3161` | identical | 14,029 / 13,829 | **PASS** |

The superseded K = 1,000 run is not a result. A1-only at K = 20,000 gives the same true-core hash (`PREFLIGHT_B_RESULT_A1_K20000.json`).

## Field 6 — named exclusions (from the 1,000-step anchor-mode inspection)

`changes, created, events, hits_count, ia_count, n_arch, n_pass_act, n_pass_aff, novel, sum_N, sum_d, sum_p, syz, viable_novel`. Each is derived from, or logs, the state above. None feeds back into the acceptance probability or composition.

## Field 7 — 1c reward line (code-pointed)

Stage 1c controller: verified by inspection of `experiments/ndax1/ndax1c.py` at `8debbeb7` — no graded reward term; primary measure is yield. The acceptance probability is `p = sigmoid(alpha·dpos + BETA·N + GAMMA·U − theta)` (line 232), using `dpos`, `N`, `U` and `theta` only. `grep` for `prox|graded|reward|targets_now` in `ndax1c.py` returns no match. The registered 1c primary measure is yield, `ia_count / accepts` (`REGISTRATION_1c.md`).

Anchor mode reproduces this configuration: Pre-flight A, 360/360 on seeds 3000–3004 (Field 4).

## Field 8 — graded-reward computation (adapter) and coverage

The graded reward in Pre-flight B is not in the sealed code. It is `NDAX1Adapter._graded_proximity` in `experiments/ndax1/preflight/ndax_adapter.py`, at commit **`e94ed7d6bbe6733cbbe8c20198e2c6fc26e0ee74`**.

Inspection of that function: it is a **read-only, state-dependent** computation, with no caching and no RNG use. It reads the features of the live composites (the working set `ws`) and the training targets, and writes nothing to substrate state. Its only conditionals are the empty-working-set guard and the running-max update (`if prox_e > best`). It is not a pure function of composite and target features alone, because it depends on which composites are live.

Coverage log (observation only, not a gate), seed 3000, K = 20,000, graded on:

| Core | calls | empty-ws returns | live-composite terms | running-max updates |
|---|---|---|---|---|
| true | 20,000 | 2 | 3,725,850 | 118,011 |
| shuffled | 20,000 | 2 | 4,104,698 | 121,329 |

## Limitations (stated)

Pre-flight B exercises seed 3000 on both cores for K = 20,000. Path coverage is not guaranteed; the claim is that graded reward is read-only on the exercised paths under both cores, plus the inspection result that the graded-reward computation is read-only and state-dependent through the live set (no caching) at `e94ed7d6` in the adapter.

Further limits: seed 3000 is in the anchor-verified window 3000–3004; no formal path-exhaustive testing has been run; a conditional leak on a path not exercised by these runs is not excluded.

## Not in this seal

- The 5100–5119 pilot run. It runs only on the operator's go-ahead, after this seal.

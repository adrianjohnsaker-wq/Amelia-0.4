# Seal — 1c substrate-hash pre-flight (pre-pilot)

Casts the seal for the substrate-state hash and the two pre-flights, against the real NDAX-1 substrate.

## Sealed substrate source

- Branch `origin/ccr-9657afc8-pvj8qj`, commit `8debbeb7bb12d3f28e313c0cdc9cfcd2c37af95c`.
- `experiments/ndax1/ndax1c.py` SHA-256 `7fe3bafa7d71085263729c13277f2973343d4c4107c87a5db820de4f5711a4a1`
- `FullNumogram.py` SHA-256 `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8`
- `experiments/ndax1/anchor_exact.py` SHA-256 `43178683c00f9ae81ef9ffd88c1c1ba9e47ac7712bfa4ca7ea4727a1a89027ae`

## Frozen encoder

- Files and hashes: `ENCODER_FROZEN.json` (encoder version A1+A2).
- Amendment A1: `zone` (uint64) and `U` (float64, tag `0x04`) added. Unlisted counters refused.
- Amendment A2: non-finite floats raise; -0.0 canonicalised to +0.0. No-op on valid features.

## Field 1 — substrate-hash definition pointer

`experiments/ndax1/preflight/SUBSTRATE_HASH_SPEC.md` with `substrate_hash.py` (the sole encoder). Record layout, counter list, and named exclusions are in that spec.

## Field 2 — retention policy

**Retained.** Dead composites are kept in `World.efeat`, `members`, `birth`, `depth` and `flag`; `World.retire` only removes an entry from the working set `ws`. Dead composites are **excluded from composition**, because sampling draws only from `N_PRIM + ws`. They are **included** in the substrate hash (all composites present, `alive` as a field).

## Field 3 — float invariant (recorded from inspection)

Composite and target features are computed as sums of positive uniforms reduced by fmod. Under this construction, features are finite and in [0, 1). NaN, ±Inf and -0.0 cannot arise.

- Inspected: `World.__init__` (feats, targets, WL, WR are `random.random()`), and `World._accept` (`feat = fmod(sum(WL·fL + WR·fR), 1.0)`) in `ndax1c.py` at `8debbeb7`.
- Checked on 51,140 stored values at K = 20,000, seed 3000, true core: 0 violations, min 4.58e-06, max 0.99999248.
- Scope: true core verified; shuffled core uses the same write sites.

## Field 4 — Pre-flight A (anchor reproduction)

Seeds 3000–3004, true and shuffled cores, moderate viability, active α = 2, uncapped. `anchor_exact.py`: **360 / 360 fields, 0 mismatches. PASS.**

## Field 5 — Pre-flight B (two-run invariance)

Seed **3000**, **K = 20,000**, probe **100** next draws, true core, encoder A1+A2.

- Hash, graded off = hash, graded on: `3e30d5bec9e5284afbc0eac4dd3ef8c9030283ea71a19d7b5642b3e864f4cb85`
- Next-100 draws identical across the two runs.
- 12,759 composites created, 12,561 retired.
- **PASS.** Record: `PREFLIGHT_B_RESULT_A2_K20000.json`.
- A1-only at K = 20,000 gives the same hash (`PREFLIGHT_B_RESULT_A1_K20000.json`).
- The K = 1,000 run is superseded: it ends below W_warm = 2,000.

## Field 6 — named exclusions (from the 1,000-step anchor-mode inspection)

`changes, created, events, hits_count, ia_count, n_arch, n_pass_act, n_pass_aff, novel, sum_N, sum_d, sum_p, syz, viable_novel`. Each is derived from, or logs, the state above. None feeds back into the acceptance probability or composition.

## Field 7 — 1c reward line

The 1c controller reads no graded reward. Its acceptance probability is `sigmoid(α·dpos + β·N + γ·U − θ)`, which uses dpos, N, U and θ only. The registered 1c primary measure is yield, `ia_count / accepts` (`REGISTRATION_1c.md`).

Note: the "option 2" wording named in the pre-flight brief was not present in this repository. This line is the wording verified by inspection of the sealed code.

## Limitations stated

- Pre-flight B covers the true core only, seed 3000 only.
- Seed 3000 is in the anchor-verified window 3000–3004.
- Conditional leaks that fire only on a path not exercised by the true-core, seed-3000, 20,000-step run would not be caught by this B run.

## Not in this seal

- The 5100–5119 pilot run. It runs only on the operator's go-ahead, after this seal.

# Registration: Numogram-specific topology test (H2), v5 processing

Registered before any run. Commit of this file is the seal. Scope: whether the Numogram's specific topology adds novel viable amalgamations to desire's flow beyond a shuffled topology of the same 29 gates. Everything else in v5 (desire model, processing, viability criterion, novelty definition) is unchanged from `REGISTRATION.md` and `AMENDMENT_2.md`.

## Question

Does the Numogram's topology add novel viable amalgamations per event over a shuffled topology?

## Contrast and measure

- **Contrast (H2):** C1 − C5, paired by seed.
- **Measure:** novel viable amalgamations per event (`novel_viable / events` per seed).
- C1 = desire on, Numogram (orange) processing with live learning. C5 = desire on, degree-preserving rewire of the same 29 gates.

## Sizing (fixed here, from the sealed confirmatory run, seeds 8200–8249)

- Per-seed SD of C1 − C5 per event: **0.00154** (n = 50, computed from `confirmatory_8200-8249.jsonl`; the confirmatory run is already consumed and is used for sizing only).
- Full-processing rate per event: 0.00400.
- **Smallest effect of interest (SESOI):** ±0.0004 per event, i.e. 10% of the Full rate.
- **Target:** 95% CI half-width ≤ 0.0004. Required n = ⌈(1.96 · 0.00154 / 0.0004)²⌉ = 57. **Fixed n = 60**, rounded up to absorb SD uncertainty from 50 seeds.

## Seeds

**8330–8389** (60 contiguous seeds). Outside every consumed v5 range: 8100–8139 (v4), 8140–8161 (smoke and pilot), 8200–8249 (confirmatory), 8250–8269 (reserve), 8270–8329 (topology pilot). The 8162–8199 gap is not used.

## Run

- Runner: `run5.py` (all seven cells C1–C6, D1, per seed, as in the confirmatory run). Seeds 8330–8389 only.
- Output: `topology_test_8330-8389.jsonl`.
- No seed is reused. No change to any condition.

## Analysis (fixed)

- Paired per-seed differences C1 − C5 in novel viable per event; mean; bootstrap 95% CI over seeds (10 000 resamples, seed 12345).
- **Decision rules, fixed before the run:**
  1. **Supported (Numogram-specific advantage):** CI excludes 0 and lies above 0.
  2. **Reversed:** CI excludes 0 and lies below 0 (shuffled topology does better). Reported as reversed.
  3. **Equivalent at SESOI:** CI lies entirely within (−0.0004, +0.0004). The topology does not produce a Numogram-specific effect of size ≥ SESOI at this precision. Reported as equivalence, not as a null of zero effect.
  4. **Inconclusive:** otherwise. Reported as not resolved at this size.
- Descriptive only: C1, C2, C5, C6 per-event means and CIs for the processing effect (C1 − C2) and random processing (C1 − C6), which replicate the confirmatory run.

## Limits (stated before the run)

- The viability criterion favours flow alone (`REGISTRATION.md`). A null or equivalence on topology is conservative against the Numogram, not for it.
- The shuffled topology is degree-preserving, not an arbitrary rewire. A Numogram advantage would need to depend on the specific gate pattern, not only on degree.
- Equivalence within ±0.0004 is not a claim of exact equality.

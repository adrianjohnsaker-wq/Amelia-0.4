# NDAX-1 Stage 1c — Registration (viability × core, depth 1)

## Question
Does the true Numogram core have a viability payoff? Stage 1b showed per-connection yield flat at ~0.10 across all conditions with a viability filter at its moderate level. Stage 1c tests whether that flatness is a substrate property or a threshold artefact, by varying viability and comparing true and shuffled cores at each level.

## Fixed (unchanged from Stage 1b)
- Substrate: ordered-parent composition, depth 1, per-world W matrices, `frac`. `R_HIT = 0.07`, sliding novelty window (500, threshold 0.15), eviction hazard 1/300, persistence ≥ 100, reuse ≥ 2.
- Controller: active α = 2, β = γ = 1, θ = 1. Acceptance is unchanged across viability arms and therefore comparable across all Stage 1c cells and to Stage 1b.
- Cores: true and shuffled (degree-preserving rewire, seed·1000+19). Ablated is not run.
- Viability is applied only to the amalgamation flag, after composition. It does not change acceptance, routing or the novelty archive.
- Code: `ndax1c.py`. Parameterised version of `ndax1.py` (Stage 1b). Drift check: at moderate viability, all 32 compared fields match the sealed Stage 1b row for seed 2000 exactly (the only difference is the `cell` label, which now includes `|moderate`).

## Viability arms (literal values; extended once under the calibration rule)

| Arm | AFF cutoff | ACT cutoff |
|---|---|---|
| moderate | 0.50 | 0.35 |
| act_strict | 0.50 | 0.70 |
| act_lax | 0.50 | 0.0875 |
| aff_strict | 0.95 | 0.35 |
| aff_lax | 0.125 | 0.35 |

A composite is viable if `aff ≥ AFF cutoff` and `activation ≥ ACT cutoff`. `aff` is the parent affordance and activation is the composite's mean feature, as in Stage 1b.

**Calibration** (`stage1c/CALIBRATION_RULE.md`, committed before the pilot; pilot `stage1c/pilot_3900-3903.jsonl`, seeds 3900–3903). Pilot yields on the true core: moderate 0.112; act_strict 0.059 (1.88×, does not bite); act_lax 0.131 (1.17×, does not bite); aff_strict 0.103 (1.08×, does not bite); aff_lax 0.112 (1.00×, does not bite). Both axes failed the ≥2× bite rule, so each was extended once as in the table above. The pilot was used only for this rule. The extended arms are not re-calibrated.

**Known non-informative arm.** At AFF = 0.25, every pair already passes (pass rate 1.0), so aff_lax is predicted to be identical to moderate. It is kept as an internal check that the lax filter is a no-op on affordance.

## Cells and seeds
- 10 cells: {true, shuffled} × 5 viability arms, active α = 2, θ = 1.
- **Confirmatory seeds 3000–3049** (50 per cell, 500 runs). This range is never reused. Pilot seeds 3900–3903 are excluded.

## Primary contrast and key test

Per seed s and arm L, the log yield ratio is `C_{L,s} = log(yield_true,L,s / yield_shuf,L,s)`, where `yield = ia_count / accepts` for that run.

**Key interaction contrast** for each non-moderate arm L: `I_L = C_L − C_moderate` (paired by seed, bootstrap over seeds with 10 000 resamples, sign-flip permutation test with 10 000 permutations). Four contrasts (act_strict, act_lax, aff_strict, aff_lax), Holm-adjusted.

**Registered prediction (relocated-numogram reading):**
- At **moderate** and **lax** arms, true ≈ shuffled (bootstrap CI for the true/shuffled ratio includes 1).
- At **strict** arms, true > shuffled on viable amalgamations per accepted connection. Registered direction: `I_act_strict > 0` and `I_aff_strict > 0`.

**Verdicts**
- **Key test PASS:** both strict interactions have Holm-adjusted p < 0.05 **in the predicted direction**.
- **Key test FAIL:** either strict interaction is null or reversed. Reported as: the numogram has no viability payoff in this substrate, and the alliance claim is scoped to "selects which attempts happen, with no viability payoff here."
- Lax and moderate predictions: reported as confirmed if their bootstrap CIs include 1, otherwise as departures.
- aff_lax internal check: expected to be identical to moderate. Any difference is a bug.

**Secondary (descriptive):** per-arm yields with bootstrap CIs for each core, pass rates per axis (`frac_pass_act`, `frac_pass_aff`), and the true/shuffled accepted-connection ratio (expected to be the Stage 1b value, ~1.10, since acceptance is unchanged by viability).

## Not in 1c
Depth 2 and 3 (Stage 2), ecologies (Stage 2), transfer (H5, secondary, deferred to Stage 2b).

## Sealing
This file is committed before the confirmatory run. Its SHA-256 goes to `SEALED_REGISTRATION_1c_SHA.txt`. Output: `results/stage1c/runs.jsonl`.

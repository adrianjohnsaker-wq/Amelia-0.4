# Desire as positive flow, processed by the Numogram tensor system — Registration v4 (SEALED)

Status: **sealed** on operator instruction ("go ahead and seal it"). Deviations 1–3 and the gate are **recorded as implemented and are not resolved by this seal**; they stand as written below. The seal records what was run, not what was originally specified.

## Test (as the operator stated it)

Does Numogramic processing of desire's positive flow produce more novel, viable amalgamations than the same flow without that processing? Desire is a productive force with no target and no reference to the Numogram. The Numogram processes what desire produces, and it creates couplings through its learned tensors.

## Substrate and sources (pinned, byte-identical to `60bc57df`)

- `Numogram.py` — SHA-256 `2e341b4a…df83`. `TensorBasedNumogramSystem`: learned `transition_tensor` and `zone_magnetism`, topology-masked by the 29-gate Orange topology, updated on every transition.
- `FullNumogram.py` — SHA-256 `b6edbe76…bfb8`.
- Hashes of the new code are in `HASHES.txt`.

## What is implemented (`flow4.py`)

- **Desire (additive, not substrate-native).** Intensity `I`; event probability `σ(b0 + b1·I)`. On an event: a raw amalgamation from a K-walk over `W_d + W_p`; desire endorses one pair; `I ← (1−λ)I + γ`. Parameters: `T = 20 000`, `K = 4`, `ε = 0.05`, `b0 = −1`, `b1 = 0.1`, `λ = 0.02`, `γ = 0.5`, `κ = 1`, `lr = 0.01`.
- **Processing (substrate-native).** `TensorBasedNumogramSystem.transition(cur)` gives the next zone; the system updates its own tensors. Each routed edge `a → b` is written as a coupling, `W_p[a][b] += κ`.
- **Conditions.** C1 Full: desire on, `orange`. C2 Flow alone: desire on, no processing. C3 Numogram alone: desire off, `orange`. C4 Both off: desire off, no processing. C5 Flow + shuffled: desire on, degree-preserving rewire of the 29 gates. C6 Flow + random: desire on, 29 random gates with random weights. D1 (diagnostic only): desire on, `orange` with learning frozen.
- **Viability.** Every adjacent pair is endorsed by desire (`W_d > 0`). **Novelty.** The tuple has not occurred earlier in the run. **Output.** Novel viable amalgamations per 10⁵ steps.

## Deviations from the six operator decisions (need confirmation)

**Deviation 1 — desire ablation (decision 1).** §4.1 says the ablation removes the desire module affinity from the controller. At `60bc57df` that affinity is a constant in `numogram_engine_compact_core.py` (`profile()`) and in `response_orchestrator.py`. It enters no productive dynamics, so removing it changes nothing. The implemented ablation switches off desire's event process (C3, C4). Confirm this, or choose another ablation, before sealing.

**Deviation 2 — generator (decision 2).** No `ndax3_coupling_generator.py` was written. Generation is in `flow4.py`, and the Numogram-side transitions come from the pinned `Numogram.py`. Confirm that this satisfies the additive-module requirement, or request a separate module.

**Deviation 3 — novelty encoder ψ (decision 3).** Decision 3 specifies a substrate-native latent projection. None exists at `60bc57df`: `Numogram.py`, `FullNumogram.py` and `DynamicNumogram.py` define no projection, and the P315/P316 "latent morphospace" is an assay label. Novelty is therefore exact-tuple identity on zone 4-grams. This is a different measure from ψ. Confirm the change, or name a projection that is actually present in the repository.

## Gate (decision 5, as stated)

**Pilot gate: C1 > C4 at the point estimate on novel viable amalgamations per 10⁵ steps.** Flagged, not changed: C4 is zero by construction (desire off, so there are no events and no outputs). The gate therefore passes whenever C1 is nonzero, and it cannot detect a weak processing effect. Confirm the gate as stated, or change it.

## Observed in debugging (not inference)

- Debug runs used seeds 8100–8103, which are inside the pilot range. Seed 8100 was also used in an earlier smoke test. The pilot should be treated as exposed on those seeds.
- The standalone Numogram walk (no desire) used only 7 of 29 gates in 20 000 transitions. Learning concentrates the walk onto a small cycle. With desire driving the walk, all 29 gates were used.
- Viability saturates under processing: desire endorses almost every routed edge, so C1 is about 99% viable. Flow-internal viability does not discriminate processing outputs.
- Novel viable output is capped by the 29-gate topology: about 290 distinct outputs per run under processing, against about 640 under flow alone.
- Preliminary, four seeds: C1 1,101 vs C2 431 per 10⁵ steps. C5 (shuffled) 1,051 and C6 (random) 851. Processing raises novel viable output over flow alone. Whether the Numogram's topology matters, beyond random or shuffled routing, is not yet determined.

## Seeds (operator decision 6)

- Pilot: 8100–8119 (with the debug exposure above).
- Confirmatory: 8200–8249.
- Reserve: 8250–8269, for one licensed extension.

## Seal

Sealed at the commit that adds `SEAL.txt`. The pilot on 8100–8119 is the first licensed run and is recorded in `REPORT.md`. Hashes of this file and of the code are in `SEAL.txt`.

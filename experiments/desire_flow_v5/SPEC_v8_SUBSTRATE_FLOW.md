# SPEC v8: desire flow through the substrate Numogram

Status: **written before any registered run.** Decisions taken from the user's answers: D1 routing by the substrate runtime; D2 the 45 Pandemonium pairs taken from the CCRU Matrix; D3 no input zone. Sealed with `REGISTER_27_28_SUBSTRATE.md` in the seal commit.

This replaces the v6 routing rule for the study's new registrations. v6 (`SPEC_v6_ROUTING.md`) and the v7 feedback variant remain as the record of earlier tests. Under v6, information did not change at gates, and the stream arms bypassed the gates. This spec does neither.

## 1. Sources (fixed)

- **Zones and gates.** `FullNumogram.py` (identical copy in this directory): 10 zones, 29 directed gates, each with flux, permeability, resistance and `isOpen`. Four of the gates are dwells (0→0, 1→1, 3→3, 9→9).
- **Substrate dynamics.** `experiments/p316/DynamicNumogram.py`, a port of `ameliaNumogramSubstrateRuntime.ts`. Its docstring lists the frozen source blobs. Functions used: `evolve_trait_step`, `IntegratedMemorySystem` (`append`, `read_memory_bias`), `CognitiveGovernor` (`audit`, `telemetry`), `DynamicNumogramProcess.step`.
- **Pandemonium.** `pandemonium_roster.py`: the 45 CCRU demons, one per unordered zone pair (net-span a::b). Source: the CCRU Matrix, `ccru.net/digithype/pandemonium.htm`, as transcribed at `basedatlantis.neocities.org/demon-names`. Checked against the ccru.net text: 41 spans confirmed, 4 not in the text window checked, 0 contradicted. Class counts: 24 amphidemons, 15 chronodemons (12 cyclic, 3 syzygetic), 6 xenodemons.

## 2. State

At the start of each run: the zones and gates as `deep_zones()` and `deep_gates(FULL_NUMOGRAM_GATES)` give them; an empty `IntegratedMemorySystem`; `CognitiveGovernor(0.88, 0.72)`; the current zone `cur = 0`; `W_d = 0` (10 × 10); intensity `I = 0`.

## 3. Desire (unchanged from v6, except where marked)

- Ticks: T = 20 000. Each tick: `p = σ(b0 + b1·I)`, event if a uniform draw < p, then `I ← I·(1−λ)`; on an event, `I ← I + γ`. Parameters from `flow5.PARAMS` (b0 −1.0, b1 0.1, λ 0.02, γ 0.5, ε 0.05).
- Desire generator: `random.Random(seed·7919 + 1)`. It is drawn only for events and endorsements.
- **Endorsement** (unchanged rule, weights `W_d` only): cell (a,b) drawn with weight `W_d[a][b] + ε` over all 100 cells; `W_d[a][b] += 1`.
- **Viability threshold** θ, before endorsement: the lower median of the positive entries of `W_d` (as v6).
- **Changed:** there is no desire walk. The next zone is chosen by the Numogram (§4), and no W_p record exists.

## 4. Per-event flow (new)

An event runs K = 4 substrate steps from the current zone. The current zone persists across events, as in the runtime (`currentZone`). The output item is `[s₀, t₁, t₂, t₃, t₄]`, length 5 for every event.

Each step, in the runtime's order:

1. **Evolve.** `bias = IntegratedMemorySystem.read_memory_bias().bias_vector`. Call `evolve_trait_step(zones, gates, damping, advisory, bias, False)`, with damping and advisory from the governor telemetry before the step.
2. **Audit.** `governor.audit(zones, hysteresis_tension, False)`.
3. **Choose a gate.** Options: the open gates whose source is the current zone (including dwells). For each option to target t:

       score(t) = f_g·(1 − r_g) + 0.4·b_t + 0.2·a_t + 0.1·cos φ_t

   `b_t = W_d[s][t] / Σ_j W_d[s][j]` (0 if the row sum is 0). **This is the one change to the runtime's score.** The runtime uses its memory bias here. The desire bias replaces it, as D1 requires. It is normalised within the current zone's row, so it is a share in [0, 1] of desire leaving s. Normalising by the global maximum (version tried first, pilot below) let the heaviest cell dominate every zone. The input-zone term is 0 (D3). Choose the argmax; ties go to the earlier option in gate-list order (strict `>`). If there are no options, the step is a dwell at s.
4. **Traverse.** With s the current zone and t the target: `flux_delta = clip(0.12·|a_t − a_s| + 0.025, 0.005, 0.18)` and `phase_coherence = clip((1 + cos(φ_t − φ_s))/2, 0.05, 1)`. Append to memory with `targetZone = t`, `fluxDelta`, `phaseCoherence`, `strainRelaxation = 0.025`. Set `cur = t` and append t to the item.
5. **Pandemonium reading (interpretation).** If t ≠ s, the step is read as the demon with net-span (max(s,t), min(s,t)). If t = s, it is read as a dwell. The reading is recorded per step. It does not change any dynamics, because no source gives the demon classes a dynamical role. The primaries do not use it.

After K steps: `viable` if every consecutive zone pair (x, y) in the item has `W_d[x][y] ≥ θ`. `novel` if the item tuple is new in the run. Then endorsement (§3), then `I += γ`.

## 5. Control arms (all inside the Numogram)

Every arm passes every step through gates. No arm bypasses the gates. The arms differ only as stated.

- **CANON.** §4 as written.
- **NOTRANSFER.** The gate transform is off. `evolve_trait_step` is called with an empty gate list, so gate permeability does not move and no activation transfers along gates. Zones still evolve, and the governor and memory still run. Selection (§4 step 3) is unchanged.
- **UNIFORM.** The gate is chosen uniformly among the open gates from the current zone, with generator `random.Random(seed·982451653 + 5)`. The evolve, audit and memory steps are unchanged, and the score is not used.

## 6. Removed from v6 (stated, not hidden)

- The desire random walk and the v6 shortest-path routing. The Numogram chooses each step (§4).
- W_p (the record) and the stream arms. The memory of the runtime is the record now.
- The length-matched controls of Registers 21–24. Every output has length 5 by construction, so length matching is automatic.
- Reach-matched and shuffled topologies: not part of this registration. They can be run later on the same substrate.

## 7. Registrations (each on fresh seeds, each with two primaries)

Both use the seed as the unit, paired by seed, percentile bootstrap over seeds, B = 10 000, `random.Random(12345)`, two-sided 97.5% (indices 125 and 9 874).

- **Register 27 (transfer).** Seeds 17 010–17 309. Arms CANON, NOTRANSFER.
  - P1. Novel viable outputs per event, CANON − NOTRANSFER.
  - P2. Viable outputs per event, CANON − NOTRANSFER.
- **Register 28 (gate choice).** Seeds 17 310–17 609. Arms CANON, UNIFORM.
  - P1. Novel viable outputs per event, CANON − UNIFORM.
  - P2. Viable outputs per event, CANON − UNIFORM.

Reading, fixed in advance, for each primary: DIFFERS positive means CANON is higher under that control. DIFFERS negative means it is lower. NOT DISTINGUISHED means no difference at the 97.5% level. The verdicts are reported as they fall.

Descriptive, not tested, for each arm: events per run; distinct outputs per run; distinct demon sequences per run; step shares of amphidemon, chronodemon, xenodemon, dwell and no-option steps; mean permeability drift of gates; anti-lock steps; maximum W_d.

## 8. Checks before sealing

- The port matches `DynamicNumogramProcess.step` exactly when the score uses the runtime's memory bias instead of W_d (test on seed 0, which is not a registered seed). Zone sequence, gate permeabilities and activations must agree step by step.
- No registered seed has been run or viewed.

## 9. Limits

- One substrate: the runtime's constants, K = 4, the desire constants of v5.
- No no-Numogram arm: under D1 and the rule that all information flows through gates, the study has no non-gated comparison. It compares Numogram configurations only. The aim statement "the Numogram increases creative production" can be tested only against these arms.
- The W_d normalisation (§4 step 3) is a choice made here, stated in advance.
- The Pandemonium reading is descriptive. The 4 spans not seen in the text window checked are taken from the transcription, which agrees with the rest of the roster.
- The UNIFORM arm changes only the choice; it keeps the substrate's dynamics.

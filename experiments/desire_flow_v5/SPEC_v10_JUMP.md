# SPEC v10: the non-gated jump extension (Extension C), registered

Status: written before any registered run. Sealed with `REGISTER_29_30_JUMP.md` in the seal commit.

## 0. What this is, and what it is not

- The Numogram substrate (`flow_v8`, `DynamicNumogram.py`) is unchanged. Every step still runs the runtime's
  evolution, audit and memory, and every gate traversal still applies the gate transform.
- **Extension C is not the Numogram.** It adds non-gated jumps. That breaks the rule that information passes
  through gates. Every result is therefore reported as a result of "substrate plus jump extension", never as a
  property of the Numogram alone.
- Motivation: the gate graph has a closed class {3, 6} (Warp). Under the substrate's gates, a walk that enters
  Warp cannot leave it (`v9_explore/NOTES.md`, section 1). The extension is the user's chosen way to allow exit.

## 1. The jump rule (fixed)

Code: `flow_v9.py`, `FreeSubstrate.step`, with `run9(..., jump, jump_scope)`.

- At each substrate step, before gate selection, with probability `j` a jump occurs, if the current zone is in
  scope. The probability draw uses `jump_rng = random.Random(seed·65537 + 101)`. The draw is made only when
  `j > 0` and the zone is in scope, so the baseline stream is unchanged.
- **Scope `warp`:** in scope when the current zone is 3 or 6. The target is uniform over the eight zones outside
  {3, 6}, drawn with `jump_rng.choice`.
- **Scope `any`:** in scope always. The target is uniform over the nine other zones.
- A jump uses one of the K = 4 steps of its event. The runtime's evolution and audit still run that step. Gate
  selection is skipped. The jump adds nothing to flux, permeability or the memory record. It changes position only.
- The step is logged with kind `jump`, so jump steps are visible in every measure.

Settings: τ = 0 (greedy gate choice, the v8 rule), desire weight w = 1, leak = 0.

## 2. Registrations

Common to both: seed is the unit; comparisons paired by seed; percentile bootstrap over seeds, B = 10 000,
`random.Random(12345)`; two-sided 97.5% per primary (indices 125 and 9 874). Each run has a fixed T = 20 000 ticks.

- **Register 29 (jump effect).** Seeds 17 810–18 109 (n = 300). Arms:
  - NOJUMP: j = 0.
  - JUMP_WARP: j = 0.1, scope `warp`.
  - Primaries: **P1** novel viable outputs per event, JUMP_WARP − NOJUMP. **P2** viable outputs per event, JUMP_WARP − NOJUMP.
- **Register 30 (scope control).** Seeds 18 110–18 409 (n = 300). Arms:
  - JUMP_WARP: j = 0.1, scope `warp`.
  - JUMP_ANY: j = 0.1, scope `any`.
  - Primaries: **P1** novel viable outputs per event, JUMP_WARP − JUMP_ANY. **P2** viable outputs per event, JUMP_WARP − JUMP_ANY.

## 3. Reading rules (fixed in advance, per primary)

- DIFFERS positive: the first arm is higher under the 97.5% interval.
- DIFFERS negative: the first arm is lower.
- NOT DISTINGUISHED: the interval contains 0.

Register 29, P1 DIFFERS positive means the jump raises novel viable output per event. Register 30, P1 DIFFERS
positive means the Warp restriction matters beyond generic random jumps. Any other verdict is reported as it falls.

## 4. Measures (per run)

- **Creative:** novel viable outputs per event (primary); viable outputs per event (primary); distinct outputs per run;
  distinct demon sequences per run (the Pandemonium reading of each four-step event, as a tuple of demon names or
  dwell or jump).
- **Flow:** share of steps in Warp {3, 6}; zone-visit entropy (nats); share of steps by kind (cross, dwell, jump, no_option).
- **Pandemonium classes:** share of steps by class (chronodemon, amphidemon, xenodemon, dwell, jump).
- **Desire:** events per run; maximum share of any W_d row (concentration).

Creative and flow measures are descriptive unless stated as primary.

## 5. Descriptive grid (not registered)

The sweep in `v9_explore/NOTES.md` section 7 covered τ ∈ {0, 0.5} and j ∈ {0, 0.02, 0.1, 0.3}. Any further grid
is exploratory and reported as such. It does not feed a primary.

## 6. Disclosures

- The rate j = 0.1 with τ = 0 was chosen after the exploratory sweep (seeds 17700–17705). It is the middle of the swept
  rates, where Warp was left and viability was highest among rates that left Warp. The sweep is disclosed.
- Seeds 17 700–17 705 were used for the sweep and are not used here. Registered seeds start at 17 810.
- The scope control (Register 30) was added to this spec after the sweep, because the Warp restriction is what is
  being tested. It is part of the registration before any run.

## 7. Limits

- One extension, one jump rule, one rate for the primaries, one substrate parameter set.
- Viability is a binding constraint: novel viable output per event is very small (sweep: ≤ 0.0002). The primaries
  may have wide intervals relative to their means. A near-zero interval is a result, not a registration error.
- The extension is not the Numogram. No claim about the Numogram's own creative output follows from these results.

# Desire/Numogram v4 — pre-seal inspection (blocked)

Status: **BLOCKED. Not sealed.** The six decisions below are recorded as stated by the operator. They are not registered: the draft they refer to (§4–§10, conditions C1–C6, `ndax3_coupling_generator.py`) is not in this repository, and the components they depend on do not exist at the pinned commit.

Inspected: `60bc57df` (the commit named by the operator) and `HEAD`.

## The six decisions (as stated)

| # | Decision | Status |
|---|---|---|
| 1 | Desire on in C1, C2, C5, C6; ablated in C3, C4 | Recorded. The ablation has no clean switch (see finding A). |
| 2 | Generation interface: additive code, frozen at seal | Recorded. No generator exists at `60bc57df` (finding C). |
| 3 | Novelty encoder ψ: substrate-native latent projection | Recorded. No such projection exists at `60bc57df` (finding B). |
| 4 | 20 000 steps per run, all conditions | Recorded. |
| 5 | Pilot gate: C1 > C4 at point estimate | Recorded. C1–C6 are not defined in the repository. |
| 6 | Seeds: pilot 8100–8119, confirmatory 8200–8249, reserve 8250–8269 | Recorded. None of these seeds appears in any run file. 8200–8299 was reserved for v2, which was never run. |

## Findings

**A. Desire has no clean off-switch, and no positive flow.** At `60bc57df`, "desire" appears only as:
- `numogram_engine_compact_core.py`, `profile()`: `"desire": 0.4 + 0.05·zone`, a returned value, not a term in any dynamics;
- `response_orchestrator.py` lines 216 and 225: `"module_affinity": {"desire": 0.4, ...}`, constants;
- `module_affinity_orchestrator.py`: `NAME_TAG_HEURISTICS["desire"] = ["ignite", "spark"]`, a text-tag heuristic.

None of these is a productive flow. None generates connections or amalgamations. Removing any of them is a file edit with side effects on other affinities, not a parameter. So the desire ablation cannot be a recording task. It would be additive code, and desire-as-flow itself would also have to be additive code.

**B. No substrate-native novelty encoder.** `Numogram.py` (torch, tensor system) defines `transition_tensor`, `zone_magnetism`, and fork branches that ablate those two learned quantities. It defines no latent projection. `FullNumogram.py` defines gates and transition matrices, not a projection. `DynamicNumogram.py` defines a dynamic process and invariant checks, not a projection. The "latent morphospace" in P315/P316 is an assay label, not a function. "Substrate-native" is therefore not supported at `60bc57df`. ψ would be additive code.

**C. No coupling generator.** `Numogram.py` has no pair generator and no coupling or amalgamation code. The generator would be new code, and its interface exists only in the draft.

**D. Conditions and gate.** C1–C6 and the C1 > C4 gate are not defined in any file in the repository. They must be defined in the registration text, which I do not have.

## What would make the seal castable

1. The draft text (§4–§10 and the C1–C6 definitions), committed to this repository, or an explicit decision to define the registration here.
2. A decision on whether v4 is built on `Numogram.py`'s torch tensor system (learned `transition_tensor` and `zone_magnetism`, with its existing fork ablations), or on the lighter `numogram_engine_compact_core.py` kernel used in v1–v3.
3. Only then: the additive desire-flow module, the generator, and ψ, each written, self-tested, and hashed. The self-test in item 4 of the operator's list is then runnable.

Until (1) and (2) are settled, no module is written and no run is licensed.

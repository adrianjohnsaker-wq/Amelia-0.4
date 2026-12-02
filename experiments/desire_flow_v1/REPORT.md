# Desire as creative flow, enhanced by Numogram processing — Report v1

Registration: `REGISTRATION.md` (sealed before the pilot; commit `c4912f7a`). Code: `flow.py`, `run.py`, `analyze.py`, pinned `numogram_engine_compact_core.py` (byte-identical to `60bc57df`).
Pilot seeds 9000–9019: all five instrument gates passed (`analysis_pilot.txt`). Confirmatory seeds 8000–8099 (600 runs, `confirm.jsonl`, `analysis_confirm.txt`).

## Registered verdicts

| ID | Contrast | Mean | 95% CI | Holm p | Verdict |
|---|---|---|---|---|---|
| A | aim: (desire on, Numogram) − (neither) — creative rate | +26.4 | [25.9, 26.9] | 0.0006 | **supported** |
| B | desire given Numogram — creative rate | +30.6 | [30.3, 30.8] | 0.0006 | **supported** |
| C | Numogram given desire — creative rate | −18.0 | [−18.4, −17.6] | 0.0006 | **reversed** (not supported) |
| D | Numogram given desire — originality yield, first 4 000 emissions | +0.053 | [0.051, 0.056] | 0.0006 | **supported** (window-dependent; see below) |
| E | structure specificity — engine vs shuffled, creative rate | +48.2 | [46.3, 50.0] | 0.0006 | **supported** |
| F | interaction: Numogram effect when desire on − when off | −13.9 | [−14.2, −13.6] | 0.0006 | **supported**, negative |

Creative rate is creative concepts per 1 000 steps. Yield is creative concepts per emission.

## Cell means (confirmatory)

| Desire | Kernel | Creative / 1k steps | Matched yield (first 4 000) | Emissions / 1k |
|---|---|---|---|---|
| off | engine | 154.6 | 0.469 | 500 |
| off | uniform | 158.8 | 0.415 | 500 |
| off | shuffled | 109.2 | 0.301 | 500 |
| on | engine | 185.2 | 0.468 | 795 |
| on | uniform | 203.2 | 0.415 | 833 |
| on | shuffled | 137.0 | 0.301 | 768 |

## What the registered results say

1. **Desire works as a creative flow.** Turning desire on raises creative output with every kernel (B), and desire on versus neither is clearly positive (A). The flow feedback behaves as designed.
2. **The Numogram's structure matters.** The engine beats its shuffled control on both output and originality (E, D). Structure is not incidental.
3. **The Numogram does not improve the combined output rate beyond desire alone.** With desire on, the structureless uniform kernel produces more creative concepts per 1 000 steps than the engine (C reversed). The Numogram also lowers the benefit of desire: its contribution is worse when desire is on (F).
4. **The aim as stated is only partly supported.** Desire plus Numogram beats neither (A). It does not beat desire alone with a structureless process on output rate (C). Its originality advantage (D) is real in the registered window but does not hold over the whole run (below).

## Post-hoc diagnostics (not registered; reported for interpretation)

**Whole-run originality.** Creative concepts per emission over the full run:

| Desire | Kernel | Whole-run yield | First-4 000 yield |
|---|---|---|---|
| off | engine | 0.309 | 0.469 |
| off | uniform | 0.317 | 0.415 |
| on | engine | 0.233 | 0.468 |
| on | uniform | 0.244 | 0.415 |

Over the whole run, the uniform kernel is marginally higher. The engine's advantage in D is therefore an early-phase effect. The engine concentrates on a smaller set of coherent concepts, so it produces more originality early and exhausts its coherent pool sooner. This is a trade-off, not a free gain. The registered window (E = 4 000) was my choice, and it determined D's verdict. Registered as stated, D is supported. Whole-run yield would have reversed it. I did not register the whole-run measure, so I report it as a diagnostic.

**The rate gap is not zone affinity.** The engine's stationary zone distribution has the same mean desire affinity as uniform (0.626 vs 0.625). So the emission difference in C does not come from the kernel visiting low-desire zones. The likely mechanism is the flow feedback: the uniform kernel produces more creative concepts in total, which raises the flow F and therefore emission. This is consistent with the data (uniform emits 833 vs engine 795 per 1 000 steps with desire on) but was not tested directly.

## Limits

1. **Circular coherence.** Coherence is defined against the Numogram's own kernel, so engine output is coherent by construction. D and E partly reflect that. External coherence was not tested.
2. **The output is a zone trajectory,** not a semantic product. No external validity is claimed.
3. **Desire-as-flow is a model.** The repository does not define it. The mapping is registered as a design choice, not a validated mechanism.
4. **The matched window (E = 4 000) is a registration choice that changes D's verdict.** Future work should register the whole-run measure alongside the matched one.
5. **One parameter set,** fixed in the registration. Sensitivity was not tested.
6. **The uniform control is the only structureless comparison.** A structured non-Numogram control was not included.

## Bottom line

The redesigned experiment supports a version of the aim: desire, as a feedback flow, produces creative output, and the Numogram's structure matters. The stronger claim, that the Numogram adds creative output to desire, is not supported: its advantage is confined to the early originality of its concepts, and over the whole run it is offset by a lower creative rate. The Numogram trades volume for early originality. That is a result about this model. It is not a negative about the concept, and it is not a confirmation of the aim beyond what is listed above.

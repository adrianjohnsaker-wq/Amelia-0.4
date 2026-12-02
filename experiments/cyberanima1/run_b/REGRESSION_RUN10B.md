# Run 10b: regression of the driver on run 10's seeds (development check, not a result)

**Purpose.** SPEC_RUN10B §6. Before the seal, the registered driver `runb10b_engine.py` is run on run 10's own seeds (68001 + 2r and 68002 + 2r, r = 0 to 63; 64 replicates). Its results must reproduce run 10's `run10_b.json`. This record does not enter run 10b's result.

**What was run.** A scratch copy of `runb10b_engine.py` in which only two constants were changed to run 10's values: `N = 64` and the seeds (68001 and 68002 for the replicates and for the determinism check). Every other line of the driver is identical to the registered file (checked with `diff`). The modules it imports (`runb_engine.py`, `runb_lib.py`, `runb_control.py`, `runb4_lib.py`) are byte-identical to the registered copies. The engine is `experiments/cybergothic/engine_r7`, identical to the copy run 10 used. Python 3.13.18 and numpy 2.5.3, the environment the Actions workflow uses for run 10b.

**Gates.** V1 (the patch matches once): pass. V2 (the variant live run of replicate 0 repeats): pass. G0 (the variant changes the trajectories): pass. V3 (bookkeeping, acts and ranges): pass, with the zone and focus range checks that run 10 did not make.

**Result.** Every quantity that run 10 reports is reproduced exactly, to all digits printed:

| Quantity | Run 10 (`run10_b.json`) | Regression | Difference |
|---|---|---|---|
| Primary DiD, mean | 0.000528195404 | 0.000528195404 | 0 |
| Primary DiD, sd | 0.003896228138 | 0.003896228138 | 0 |
| Primary DiD, t | 1.0845266454 | 1.0845266454 | 0 |
| Positive replicates | 36 of 64 | 36 of 64 | 0 |
| Base, live minus uncued (mean) | −0.000254293620 | −0.000254293620 | 0 |
| Variant, live minus uncued (mean) | 0.000273901784 | 0.000273901784 | 0 |
| Variant, live minus shuffled (mean) | 0.000364969782 | 0.000364969782 | 0 |
| Corrected zone means (five conditions) | as in run 10 | as in run 10 | 0 |
| Patch hashes (original, patched) | 2472c39f…, 00c5668d… | 2472c39f…, 00c5668d… | equal |

**The one difference: the p-value.** Run 10 used a normal approximation, which gives p = 0.1391. The registered driver uses the exact Student t with 63 degrees of freedom, which gives p = 0.1411. The difference at this size is 0.002. In the registered run (350 replicates) it is about 0.0004 at t = 1.08, as SPEC_RUN10B §2 states. The decision is the same under both methods: the primary does not pass at 64 replicates, as run 10 found.

**Conclusion.** The registered driver reproduces run 10 on every quantity run 10 reports. The only difference is the documented p-value method. The driver is accepted for the seal of run 10b.

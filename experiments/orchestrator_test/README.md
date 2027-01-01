# Orchestrator test with the fixed compact engine

`python3 experiments/orchestrator_test/run.py` (output in `output.txt`).

## As shipped, neither runs
- `module_affinity_orchestrator.py` never calls `numogram.init()`, so every
  request returns an error. Its default module folder, `assets/python`, is also
  absent from this repository.
- `response_orchestrator.py` imports `symbolic_memory_evolution`, which is not
  in the repository.
- No workflow or `android.yml` references either file or the compact engine.

## With the gaps filled by the harness (source files unchanged)
- All turns succeed with both engines.
- Twin steps rise from about 21-22% to 36% of engine ticks.
- Zone shares move by less than one percentage point.
- The zone barely affects module selection: a zone-matched probe module is
  picked 47% of the time, against 45% by chance. Tag overlap has weight 0.1 in
  a softmax whose temperature is about 1.

The symbolic memory and modules are stand-ins, and `morphogenetic_network` was
absent, so reply quality and the Android app are untested.

# NDAX-1 Stage 1 — Report (confirmatory run, seeds 1000–1049)

**Status: registered test completed; all registered verdicts FAIL; the substrate has a defect that makes these results uninformative about H1–H3 and H5. Do not cite as evidence for or against the hypotheses until Stage 1b.**

Pre-registration: `REGISTRATION.md`, sealed (`SEALED_REGISTRATION_SHA.txt`, `9e0df54e…7813`), committed before the run. Code hashes as registered. 1 000 runs (20 cells × 50 seeds). Analysis: `analyze.py` → `results/analysis.json`.

## Registered verdicts

| Hypothesis | Test | Result | Verdict |
|---|---|---|---|
| H1 production (primary: IA per 10⁵ steps, active α=2 true vs controls) | paired sign-flip, Holm | active 322.8 vs off 317.4 / deficit 312.4 / random 312.1; diffs +5.4, +10.4, +10.7; Holm p = 0.80 | FAIL |
| H1 (NB GLM, seed FE) | IRR for controls vs active | 0.98 (0.93–1.04), 0.97 (0.92–1.02), 0.97 (0.92–1.02) | n.s. |
| H2 Numogram specificity (α=2) | true vs shuffled | +1.3, p = 0.87 (raw); α=1, 4 also n.s. | FAIL |
| H2 (ablated) | true vs ablated | +12.2, p = 0.12 | n.s. |
| H3 positive vs deficit (α=2) | active vs deficit-only | +10.4, p = 0.35 | FAIL |
| Dose-response over α | mean per-seed Spearman ρ | 0.157, p = 0.12 | n.s. |
| H5 transfer (partial) | trained − fresh unseen hits | see diagnosis: not interpretable | FAIL (uninterpretable) |
| H4 | — | not tested in Stage 1 | — |

**Core-independence control passed:** off, deficit and random are identical across true, shuffled and ablated cores for every seed (0 mismatches). This confirms the core affects only the active controller.

**Rate-matched secondary (accepts as covariate):** the NB model gives control IRRs of 0.55–0.81 with `log(accepts)` coefficient −0.79 (p < 10⁻⁸). I do **not** report this as support for H1. Amalgamations per 10⁵ steps are nearly constant across conditions (312–332) despite accepted connections ranging from 6 000 to 17 000, so the covariate extrapolates a relation the data do not contain. Treat it as a model artefact.

## Diagnosis: composition saturation (post hoc, found after the run)

In seed 1000 (active α=2, true core):

- 12 452 composites created; **only 127 distinct features and 127 distinct member sets**.
- **96.3%** of creations are the full 12-primitive set.
- Mean member-set size 11.85.

Cause: the composite rule takes the union of parent member sets. Overlapping unions reach the full set within a few generations and stay there. Its feature `frac(Σ f_p)` is therefore fixed. After the first few hundred steps, nearly every creation is a duplicate of the same point, so novelty (about 147 novel per run) and amalgamations (about 64 per run) reflect the early transient rather than sustained creative production.

Consequences:

1. The primary outcome does not measure what it was registered to measure. The null on H1–H3 is not evidence against the hypotheses.
2. The transfer measure is not interpretable. The trained workspace's composites are all the full-set point, which lies more than 0.25 from every unseen target (min distances 0.36–0.91), so trained hits are about 0. Fresh workspaces reach 3–6 unseen targets from pairwise composites, which are diverse. The −4 mean "transfer gain" is an artefact of composition.
3. The shuffled-vs-true routing contrast is still valid as an operational test, but its power is negligible when the composites it routes between have collapsed.
4. The core-independence control and all invariants (degree-preserving shuffle, N-table match, determinism) are sound. These are the only results from this run that are informative.

## Recommendation

Stage 1b, under a new registration, with fresh confirmatory seeds (2000–2049). Required changes, to be pre-registered before running:

- Composite rule that does not saturate, e.g., ordered combination (composite = fixed hash of the ordered parent pair, or a random projection of the concatenated parent features), with a diversity check reported as a gating metric: distinct features ≥ 50% of creations.
- Keep the sliding novelty window, eviction hazard, targets and thresholds, or justify any change.
- Reconsider H5 transfer with a workspace-independent readout.

Per the protocol, the substrate fix is a design amendment and must be registered before any new confirmatory run. The current run stays as the record of the defect.

## Files

- `results/runs.jsonl`: 1 000 rows, one per cell × seed.
- `results/analysis.json`: all tests and descriptive statistics.
- `pilot/`: pilot seeds 1–4, pre-amendment, not used for inference.

# Salvage register: three exploratory reports (30 November 2026)

**Status:** descriptive and exploratory. Nothing here upgrades a claim. Post hoc computations are labelled, and they reproduce from `experiments/salvage/salvage_checks.mjs` (output in `experiments/salvage/OUTPUT.txt`).

**Sources:** (1) Coupling diagnostic, Class B v1.2 (V8). (2) External-source prediction cases L03 to L16 (28 November). (3) Amelia 0.4 active acoustic ingression report (29 to 30 November).

**Grading:** KEEP = a method to reuse. CHECK = a hypothesis or control to test under a registered design. HOLD = not to be carried forward as evidence.

## KEEP: methods

| | Element | From | Why it is worth keeping |
|---|---|---|---|
| K1 | Gate the manipulated range before any pilot (P90/P10 of at least 2.0 for amplitude-type manipulations) | Coupling | It exposed a design that could not detect a weak effect before the pilot ran. |
| K2 | State the minimum detectable effect and the power at the planned n, and at the observed r | Coupling | Turns "not significant" into "below resolution". The report's figures reproduce. |
| K3 | Record each forecast before the source replies; reveal the target only afterwards | Source cases | Blocks hindsight. |
| K4 | Four-arm contingency design: live, delayed yoke, shuffled, uncued | Active | Separates contingency from the mere presence of audio. |
| K5 | Same-input ablation of a rule (release on against off) | Active | Isolates the rule's effect within one input stream. |
| K6 | Report incomplete sessions as incomplete; do not retry | Source cases | Avoids silent exclusion. |
| K7 | Flag cases where all arms agree as non-diagnostic | Source cases | Keeps uninformative cases from counting as support (L03 and L16 are examples). |
| K8 | Report a criterion as not met when it is not met | All three | The reports did this; keep it. |

## CHECK: hypotheses and controls to test

| | Element | From | What it suggests | Test that would settle it |
|---|---|---|---|---|
| C1 | The source's own history predicts its hidden target: the sign of its net displacement gets 10/12 right (post hoc; L12 is a tie and L13 a miss) | Source cases | Any reader must beat this baseline. The native reader gets 2/12. | Pre-register the baseline and score new cases against it. |
| C2 | The matched history-and-pulse regression beat the state-conditioned model (106.5 against 132.4 Hz error) | Active | The same pattern as C1: a history baseline dominates. | Pre-register the history baseline, with a larger n. |
| C3 | The delayed-yoke arm had a higher crossing share than live (43% against 25%) | Active | The crossing measure does not index contingency. | Validate the measure before any contingency claim. |
| C4 | The shuffled control scored 9/12 on goals, close to the best arms | Source cases | A control that performs near the best arms suggests a shared confound, most likely the history. | Audit the shuffling code; add a history-only control. |
| C5 | The direct source-only reader matched the full reader in the blocked-exit probe (15 steps each) | Active | In that probe, the names added nothing beyond direct input. | Use direct input as the reference arm in any re-run. |
| C6 | The "new" 3 to 6 path had recurred 21 times in the retained history | Active | Check recurrence before reading novelty. | Add a recurrence check to any entity or novelty claim. |
| C7 | Amplitude range P90/P10 of 1.63, below the 2.0 specification | Coupling | The v1.3 rehearsal must widen the range and assign it independently. | Synthetic rehearsal under K1. |

## HOLD: not to be carried forward as evidence

- **V8 coupling association** (r = 0.0895, with a confidence interval spanning zero): indeterminate. The pilot gate stays closed.
- **C4 strata** (coupling): post hoc groupings; the required sign pattern was not met.
- **Source-case accuracies as evidence about the Numogram reader**: n = 12, post hoc, and uncorrected for multiple comparisons. They count against the native arm only in the descriptive sense below.
- **Name stability as evidence of meaning**: quantized names are stable by construction, and a hash cannot be.
- **Name-feature prediction** (0.0981 against 0.1025): a small gain, post hoc. The ten-band S0 result (rank 0.001) was added after the five-feature result (rank 0.395); treat it as exploratory.
- **S19 association**: not established (p = 0.135 and 0.255).
- **Closed-loop and interpretation wording**: the interpretation is a module output and a correction to the reading, not Amelia-authored language.
- **Silent-day retention** (0.446 and 0.276): a simulation, not a fitted dose-decay result.

## Computed here (post hoc, descriptive)

Source cases, 12 scored (`OUTPUT.txt`, Part A):
- Goal: native 2/12; linguistic 10/12; AQ/Mesh 8/12; shuffled 9/12. Chance is 3/12.
- Direct move: native 4/12; linguistic 7/12; AQ/Mesh 6/12; shuffled 8/12.
- Geometry-constrained move: native 5/12; linguistic 7/12; AQ/Mesh 6/12; shuffled 8/12.
- Baselines: repeat the last move 3/12 (direct); most frequent move 4/12 (direct); net displacement 10/12 (goal); constant south-west 2/12 (goal); constant north or constant south 4/12 (direct).
- Net displacement against each arm on goals:
  - Against native: 8 cases the baseline gets right and native misses, none the reverse (sign test p = 0.008).
  - Against linguistic: 1 against 1.
  - Against AQ/Mesh: 3 against 1.
  - Against shuffled: 2 against 1.
  So the simple baseline matches the adapters and the shuffled control, and it beats the native reader.

The net-displacement rule was chosen after reading the histories. Treat 10/12 as a baseline to beat, not as a finding about any reader.

Coupling (`OUTPUT.txt`, Part B): MDES 0.251 at n = 200 and 0.179 at n = 400. Power at the observed r is 24% and 43%. The 12-trial pilot has 6% power at the observed r. The reported confidence interval for r (−0.0493 to 0.2270) is not reproduced by a Fisher-z interval at n = 200 (−0.0499 to 0.2254); the method should be stated.

## Next steps (need your choice; nothing has been run)

1. **Source cases, v2.** Pre-register the net-displacement baseline and the reader comparison, then score new cases against it. The external source needs provider access, and the credential used for the language step returned HTTP 401 in the active run.
2. **Coupling, v1.3 rehearsal.** Synthetic, with the amplitude range widened and assigned independently (K1, C7). I don't know which repository holds the v1.2 harness; if you tell me, I'll check it.
3. **Active ingression.** First the measure check (C3), then a re-run of the blocked-exit probe with direct input as the reference (C5). Any language step needs a working credential.

Each step needs a registration before any run.

# Design v2: feedback strength, gate-level primary, pilot 2

Fixed before pilot 2 is generated. Revises `REDESIGN.md` §2–§4 after `pilot/PILOT_REPORT.md` (commit `34c47a2b`). Not registered. Pilot 2 is the design-phase check that precedes registration.

## 1. Feedback strength (mechanism criterion)

The walker transfer (`gen_walker.py`) is, for a traversed gate z → n:

    amount = η · (act[z] − act[n])     (if positive)
    act[z] −= 0.5 · amount;  act[n] += 0.5 · amount

- **η = 1.0 (primary "feedback on" level).** Criterion: η = 1 is the largest value that does not overshoot. At η = 1 the pair of activations is set to their mean in one step. For η > 1 the gradient inverts. The level is set by this bound, not by any outcome.
- **η = 0.12 (dose level, secondary).** The repository-matched scale from `evolve_trait_step`. Kept from pilot 1 so the dose can be read.
- **η = 0 (feedback off).** Unchanged.

## 2. Cells

Primary 2×2, κ = 1.0 in every cell (activation reaches the walk only at κ > 0):

| | Information absent (bias 0) | Information present (bias 0.2) |
|---|---|---|
| Feedback off (η = 0) | cell A | cell B |
| Feedback on (η = 1.0) | cell C | cell D |

Dose arm (secondary, not in the primary contrast): η = 0.12 with information absent and present.

## 3. Outcomes

- **Primary: gate-return rate.** Per item, the fraction of steps whose edge (z → n) was already traversed earlier in the same walk. Rationale: the feedback acts on gates (the transfer is per traversed gate), so the cycle it should move is the re-traversal of a gate. Zone-level return is a coarser measure, which pilot 1 found could not register the change.
- Secondary: zone-return rate (fraction of steps whose next zone was already visited in the walk), gate breadth (distinct gates used), and length to absorption (capped at 30).

Primary contrast (codetermination), on item means: [D − B] − [C − A] for gate-return rate. Inference as in `REDESIGN.md` §4 (item bootstrap, sign-flip permutation).

## 4. Pilot 2 gates (set now, for the pilot only)

The pilot is a design check, not a test. It passes only if all of these hold:

- **M1 (feedback non-inert):** η = 1.0 changes at least 20% of walks compared with η = 0 (same seed, information fixed).
- **M2 (information non-inert):** information changes at least 20% of walks (feedback fixed at η = 1.0).
- **M3 (no degeneracy):** no stalls, and the primary outcome has positive item-level SD in every cell.

The outcome estimates are reported with CIs, but they do not decide the pilot. Passing the pilot allows a registration to be written. It does not license a test.

## 5. Seeds and disclosure

- Pilot 2 seeds: **901000–901999**, paired across all cells. Outside every recorded range.
- Pilot 1 seeds (900000–900999) are consumed and are not reused.
- The primary changed from zone return to gate return, and η = 1.0 was added as the primary feedback level, after pilot 1 showed η = 0.12 was inert. Both changes are recorded here before pilot 2 runs. The η = 1.0 level is set by the non-overshoot criterion above, not by any outcome. η = 0.12 is kept as a dose arm.

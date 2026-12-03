# Design v3: coupling κ as a registered factor

Fixed before pilot 3 is generated. Revises `DESIGN_V2.md` after `pilot/PILOT2_REPORT.md` (commit `0d711bbd`). Not registered. Pilot 3 is the design-phase check that precedes registration.

## 1. Coupling strength κ (mechanism criterion)

The walk's weights are w = score · (1 + κ · flow), where flow = max(0, act[z] − act[n]). κ is the strength with which activation acts on the walk. At κ = 1 the mean κ·flow is about 7% of the mean score (pilot 2 diagnostic), which is why feedback could not reach the walk.

- **Criterion:** κ* = mean(score) / mean(flow) on live edges, measured at κ = 1 on the pilot-2 diagnostic. Value: 1.0288 / 0.0755 ≈ 13.6. At κ*, the mean activation term equals the mean score.
- **Source and disclosure:** the criterion uses the diagnostic on seeds 901000–901200. These seeds are consumed by pilot 2 and are not reused for any test. The criterion is a mechanism ratio, not an outcome.
- **κ = 13.6** (rounded from κ*). **κ = 1.0** is kept as a dose level, with feedback on.

## 2. Feedback

Unchanged from DESIGN_V2: η = 1.0 (feedback on, the non-overshoot limit) and η = 0 (feedback off).

## 3. Cells

Primary 2×2 at κ = 13.6:

| | Information absent | Information present |
|---|---|---|
| Feedback off (η = 0) | f0_i0 | f0_i1 |
| Feedback on (η = 1.0) | f1_i0 | f1_i1 |

Dose (secondary, not in the primary contrast): κ = 1.0, feedback on (η = 1.0), information absent (`fk1_i0`).

## 4. Outcomes

Unchanged from DESIGN_V2. Primary: gate-return rate. Secondary: zone-return, gate breadth, length to absorption.

## 5. Pilot 3 gates (set now)

The same as DESIGN_V2 §4:

- **M1:** feedback on (η = 1.0 vs 0) changes at least 20% of walks, for both information levels, at κ = 13.6.
- **M2:** information changes at least 20% of walks, for both feedback levels, at κ = 13.6.
- **M3:** no stalls, and the primary has positive item-level SD in every cell.

Outcomes are reported as context only. Passing the pilot allows a registration to be written. It does not license a test.

## 6. Seeds

Pilot 3: **902000–902999**, paired across all cells. Outside every recorded range. Pilot 1 (900000–900999) and pilot 2 (901000–901999) are consumed and not reused.

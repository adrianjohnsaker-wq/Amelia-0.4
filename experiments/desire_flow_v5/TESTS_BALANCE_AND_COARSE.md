# Registration: (1) intermediate balance, (2) coarser novelty definition

Registered before any run. The commit of this file is the seal. Both tests use one run on seeds 8450–8569 (n = 120), with four cells, all from `flow7.py` / `run7.py`. Everything else in v5 is unchanged.

## Topologies (ladder, fixed order)

Second-order relations are composed in the fixed order: syz∘syz, syz∘cur, syz∘gate, cur∘syz, cur∘cur, cur∘gate, gate∘syz, gate∘cur, gate∘gate (each z → b(a(z))). Each composition's new edges (not already in orange) are added cumulatively, at weight 0.0.

| Level | Added edges | Total edges | Cell |
|---|---|---|---|
| Orange | 0 | 29 | C1 |
| Intermediate A (first 3 compositions) | 10 | 39 | L10 |
| Intermediate B (first 6 compositions) | 19 | 48 | L19 |
| Open (all 9) | 21 | 50 | C7 |

**Intermediate A is the primary balance level.** It is the level whose added edges are closest to half of 21 (10.5). Intermediate B is descriptive.

Disclosure: the order of compositions is fixed by how they are listed (by first argument, then second). The ladder therefore depends on that order. Another order would give other intermediate levels; this is a stated limit.

## Test 1: intermediate balance

- **Primary contrast A1:** L10 − C1 (orange), novel viable per event, exact-tuple novelty, paired by seed.
- **Secondary contrast A2:** L10 − C7 (open), same measure. Asks whether the intermediate level beats the open extreme.
- **Decision rules (both contrasts), fixed:** bootstrap 95% CI over seeds (10 000 resamples, seed 12345).
  1. Supported: CI lies above 0.
  2. Reversed: CI lies below 0.
  3. Equivalent at SESOI: CI lies within (−0.0004, +0.0004).
  4. Inconclusive: otherwise.
- **Hypothesis (from the operator's note):** a balanced intermediate level gives more novelty than orange. A2 is predicted to be reversed if the open extreme is above balance.

## Test 2: coarser novelty definition

Computed in the same runs, for each cell, as well as exact novelty:

- **Zone-set novelty (primary):** a viable amalgamation is novel if the set of zones it visits has not occurred before in the run. Merges orderings and repeats.
- **Gate-set novelty (secondary):** novel if the set of directed gates it traverses has not occurred before in the run. Merges orderings of the same gates.
- Both are coarser than exact tuple novelty; the counts are checked to be no larger than exact novelty.

- **Primary contrast B1:** C7 − C1, zone-set novel viable per event, paired by seed.
- **Secondary contrast B2:** C7 − C1, gate-set novel viable per event.
- **Decision rules (fixed), using the SESOI ±0.0004 per event:**
  1. Robust: lower CI bound > +0.0004.
  2. Attenuated: lower CI bound in (0, +0.0004] and mean > 0.
  3. Gone: CI includes 0.
  4. Reversed: upper CI bound < 0.
- **Hypothesis:** the gain from opening the gates is largely combinatorial (new orderings of the same zones) and attenuates under coarsening.

## Sizing (fixed)

- Per-seed SD of the paired open − orange difference in exact novel viable per event: **0.00222**, from the open-topology test (seeds 8390–8449). Used as the proxy SD for all contrasts. The coarse and intermediate SDs are not known; the proxy is disclosed.
- Target: 95% CI half-width ≤ 0.0004. n = ⌈(1.96 · 0.00222 / 0.0004)²⌉ = 119. **Fixed n = 120.**

## Seeds

**8450–8569** (120 contiguous). Outside every consumed range (through 8449).

## Descriptive (not tested)

Per cell: viable per event, exact novel viable per event, zone-set and gate-set novel viable per event, distinct outputs, and gates used. Conditional entropy of routing (as in `routing_entropy_conditional.py`) for each level.

## Limits

- Two levels plus a ladder order do not establish a balance optimum. The ladder shows a direction under one fixed order.
- Coarsening changes what counts as novel. A robust result shows the gain is not only ordering; it does not establish that the outputs are creatively interesting.

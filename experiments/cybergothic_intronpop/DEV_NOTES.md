# INTRON-POP: development notes (21 December 2026; not registered, nothing sealed, no confirmatory cohort run)

Question: what produces the population advantage of the closed tail in INTRON-SEL-1 (+30.4 living hosts at 240 units) and SEL-2 (+34.1 with insertions barred)? Candidates: spillover to agents that do not hold the tail, positive feedback, heat or density.

## Post-hoc audits (cybergothic_intronsel/post_hoc/CHANNEL_AUDIT.md)
200 SEL-1 populations re-run with an event hook (400 of 400 hashes equal the stored ones). The silent arm has fewer tail carriers (20.8 against 28.1) and more of every other class (other closed introns +17.5, plain agents +15.4). Deaths per 1,000 actions: tail carriers 9.2 against 13.3, other-intron agents 8.2 against 11.0, plain agents 15.4 against 15.8. Per-action birth rate equal (17.9 against 18.0). Deaths per action fall steeply with zone occupancy in both arms.

## Mosaic pilot (this directory; dev seeds 213099901 to 213100060, 160 populations; `pop_world.py`, `dev/`)
Every founder carries the tail; a fixed number per zone (0 to 4 of 4) has it closed, the rest ruptured. Lineage labels are inherited, so each living agent belongs to a silent-founder or active-founder lineage inside one population.

| silent founders | total living at 240 | active-lineage descendants per active founder | silent-lineage descendants per silent founder |
|---|---|---|---|
| 0/36 | 65.3 [58.3, 72.0] | 1.81 [1.62, 2.01] | |
| 9/36 | 74.3 [66.9, 81.4] | 2.04 [1.82, 2.25] | 2.14 [1.91, 2.37] |
| 18/36 | 79.2 [72.3, 86.0] | 2.24 [2.01, 2.47] | 2.16 [1.96, 2.37] |
| 27/36 | 91.4 [84.7, 98.3] | 3.04 [2.70, 3.40] | 2.37 [2.20, 2.55] |
| 36/36 | 96.7 [90.4, 102.7] | | 2.69 [2.51, 2.85] |

* Total population rises with the share of silent founders, roughly linearly: convexity (half minus the mean of none and all) −1.8 [−8.8, +5.1]. No sign of a threshold or of superadditive feedback.
* **Spillover onto active lineages**: an active founder leaves +1.22 [+0.85, +1.62] more descendants alive when 27 of 36 founders are silent than when none is (+0.42 at 18 of 36; +0.22 [−0.03, +0.49] at 9 of 36). At 27 of 36 an active founder out-yields a silent one by +0.66 [+0.36, +0.97] (free-riding).
* The spillover is not carried by silent code: active-lineage agents' mix of tail-like, other-intron and plain agents is nearly unchanged (tail-like 17.6%, other intron 29.8%, plain 52.5% at 27 of 36; 18.4%, 28.0%, 53.6% with no silent founder), so the active lineage has not acquired silence.

## Reading
At population scale the tail's advantage is, on these pilots, a shared one: lineages that do not hold it gain from neighbours that do, in a dose-dependent way, without taking up the silence themselves. The per-action hazard of plain agents is unchanged, so the benefit reaches them through numbers (births, density) and not through a lower hazard per action. Density-dependent hazard (deaths per action fall by half or more from sparse to crowded zones) is the candidate pathway; the pilot does not separate it from other shared-environment effects.

## Proposed registered study (not drafted as a registration; needs a go-ahead before drafting is sealed)
INTRON-POP-1: the mosaic design on fresh seeds, canonical and hybrid topology as in the other studies, with claims on (S1) spillover onto active lineages, (S2) free-riding, (S3) linearity of the population in the silent share; then an intervention arm set at 27/36 silent to locate the channel: (D) matched density (congestion term removed), (F) births of active-lineage agents from active parents only, (X) no infection from silent-lineage to active-lineage agents.

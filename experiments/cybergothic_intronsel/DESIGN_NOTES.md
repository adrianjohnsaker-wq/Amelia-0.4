# INTRON-SEL-1 (design notes, not a registration): does silent code pay at population scale?

Written 19 December 2026. Nothing here is sealed or run.

## The gap

R4, R6 and R7 show that a recipient with a closed intron survives a contact better (24 or 48 units). BIRTH-1 found silence also costs births (joint p = 0.048, hybrid only). INTRON-CHANCE-1 found that silent introns are formed at the chance rate and are not retained in more hosts than introns the interpreter ignores over 120 units. So the paper can say that silence protects an individual and cannot yet say whether it helps, hurts or does nothing to a population over longer time, when protection and the cost in births act together.

## Proposed design (to be piloted)

* **Engine:** the hybrid digit ecology (`create_world`, 36 founders, native infection, native mutation).
* **Intervention at time 0, applied to every founder:** insert one 7-digit segment `60 111 09` at a fixed position (after the sixth digit) in each 12-digit founder genome. The segment's digit sum is 18, so every founder's signature is unchanged. Three arms from the same seed:
  * `silent`: segment as written (`60 111 09`, a closed intron).
  * `active`: stop codon ruptured (`60 111 00`, digit sum 9, signature unchanged), so the same digits run.
  * `bare`: no insertion (the unmodified ecology; a reference, not a comparison for the claims).
  No random draw is added; the three arms differ only in genomes.
* **Outcomes (per seed, at 120 and 240 time units):** living agents; extinction (zero living); births to date; the number of living hosts that carry a closed intron (retention); founder-lineage survival (any descendant of a founder alive).
* **Primary contrasts (silent minus active):** living agents at 240; extinction by 240.
* **Reading:** silent > active in living agents means protection compounds despite the cost in births; silent < active means the birth cost dominates at population scale; no difference means the individual-scale protection does not reach the population (and the paper's "silent code protects" is a statement about a recipient's first encounters).

## Open decisions before a pilot is worth running

1. Whether extinction or crowding at the population cap (180) saturates the outcome (pilot: dynamics of 20 seeds per arm to 240 units).
2. Whether `60 111 09` is a fair intron body (a body of the founder's own digits, or random digits drawn from a fixed side RNG, is the alternative; body digits change which operations the active arm runs).
3. Horizon (the engine's native action limit, 3,000 actions, may end the run before 240 units).
4. Whether the closed intron survives long enough in the silent arm to matter (retention at 120 units is itself an outcome).

If the pilot shows the population outcome is saturated or the intron is gone by 60 units, the design should change before any registration is written; that is a finding about the engine, not a failure of the design.

# BASE-4: intensity or sum? How the heat's energy arrives

**Status: DRAFT (26 December 2026). Sealed only when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists. Sealing and running need the author's explicit go-ahead, which has not been given.** The record is a public GitHub commit, not an RFC 3161 timestamp.

## 1. Question
BASE-3 found that the effect of the heat's energy scales with how much arrives and that giving it to one host did as well as sharing it among all. The paper reads that dose-response as an intensive magnitude (interpretation): in Deleuze intensity is what drives difference, and extension is derivative. That reading goes beyond the data, because BASE-3 varied how much energy arrived and to how many hosts, but not how it arrived in time or how it stood against the differences of energy between hosts. **Does the engine respond to the intensity and distribution of what arrives, or only to its sum?**

## 2. Operationalisation (an interpretation, marked as one)
"Intensity" is read two ways, both stated before running: (i) **lumpiness**, the size of each delivery, in space (all hosts against one) and in time (continuous against a lump delivered every 20 units); (ii) **the differences of energy between hosts**: giving the energy to the poorest host flattens them, giving it to the richest steepens them. "Sum" is the energy delivered over the run. The engine's own thresholds (fission at energy 4, the prophecy stake, meltdown) are the mechanisms by which a lump could matter; they are not modelled further here.

## 3. What is frozen
`../cybergothic_cycle/cy_world.py` and `../cybergothic_basemat/bm_world.py` (imported), `../cybergothic_intronsel/sel_world.py`, `../cybergothic_intronpop/pop_world.py`, both engines, `../cybergothic_solar/analyse.py`; added here: `lm_world.py`, `run_lm.py`, `regress_lm.py`, `replay_lm.py`, `analyse_lm.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `dev/`.

## 4. Design
BASE-1's ecology (INTRON-SEL-1 without a tail, 36 founders, cap 180), both topologies, evaluated separately and not pooled; 1,000 new seeds 218000001 to 218001000 (checked against ranges 203 to 217); development seeds 218099901 to 218099940 excluded. Eight arms on the same seeds; in every arm but natural and heatnone a melting host gives up 35% of its energy, and:
* **natural** (vault route), **heatnone** (no return).
* **smooth**: shared equally among all other living agents at once. **rand1**: to one random other living agent.
* **poor1**: to the other living agent with the least energy. **rich1**: to the one with the most.
* **burst_all**: accumulated, then delivered as one lump equally to all living agents at the first meltdown after each 20-unit boundary. **burst_one**: the same lump to one random living agent.
Random choices use a separate generator. **Outcomes** at 60, 120, 180, 240 units: living hosts, lineages, founder-lineage entropy, births, meltdown deaths, energy and heat held, the standard deviation and maximum of energy across hosts, and the energy flows.

## 5. Registered claims
20,000 seed-cluster bootstrap resamples; RNG from the SHA-256 of `base-4-v1-hybrid` and `base-4-v1-canonical`; p = `min(1, 2*(min(#<=0,#>=0)+1)/(n+1))`. **Holm step-down at 0.05 over twelve, two-sided, within each topology, at 240 units**, on founder-lineage entropy and living hosts, for six pairs: **A** smooth minus rand1 (spatial lumpiness); **B** burst_all minus smooth and **C** burst_one minus rand1 (temporal lumpiness); **D** poor1 minus rand1 (flattening differences of energy); **E** rich1 minus rand1 (steepening them); **F** poor1 minus rich1. **Interval claims (not Holm-tested):** "the engine responds to the sum and not the intensity" for A, B and C if the 95% intervals lie inside ±5 hosts and ±0.15 nats. **Secondary, untested:** each arm minus heatnone, energy delivered, the spread of energy across hosts, hosts gained per 100 energy units delivered.

## 6. Readings fixed in advance
* **Sum only:** A, B and C inside the margins and D, E and F not supported: the engine adds the energy up. The reading of the dose-response as an intensive magnitude is not supported, and the paper says the response is to a quantity, whatever its philosophical name.
* **Lumpiness matters:** B or C supported (a lump differs from the same total delivered continuously): the engine responds to how intensely energy arrives in time. Direction is reported as found.
* **Distribution of intensity matters:** D, E or F supported: the engine responds to the differences of energy between hosts. F positive (flattening above steepening) is a rescue of the poor; F negative (steepening above flattening) is a difference of intensity that drives (the Deleuzian reading), and is read that way only if rich1 also exceeds rand1 (E positive).
* A mixture is reported as one. Topologies are reported separately and not pooled.

## 7. Limits (stated before running)
Delivered totals differ across arms at the same share (the realised total depends on who is alive to melt down: in the gate, burst_all delivered about 0.7 and rich1 about 0.8 of smooth's in hybrid), so contrasts read the share with the realised totals in view, and hosts gained per 100 units delivered is reported as a secondary; burst delivery is tied to meltdowns after each boundary, so it is not clock-regular and the last pending lump is not delivered; one engine family; the direction of some contrasts was seen in a 40-seed development run (DEV_DISCLOSURE.md), which is noisy at this size.

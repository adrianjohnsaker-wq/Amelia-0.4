# BASE-1: is the return of the dead to the living a force?

**Status: DRAFT (23 December 2026). Sealed only when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists. Sealing and running need the author's explicit go-ahead, which has not been given.** The record is a public GitHub commit, not an RFC 3161 timestamp.

## 1. Question

Section 6 of the paper reads the ecology through Virulent Base Materialism (this paper's reading of Land 1992 beside Bataille 1985): collapse is the lowering of form, and the dead and the heat are the base matter it releases and sends back into the living. The paper says the model supports part of that reading and the rest is interpretation. This study makes one part of it a test. In the engine the dead do not just vanish: a corpse is kept, drifts to the Plex (zone 0), takes one necrotic point mutation, and its first four digits are spliced into a random Time-Circuit host (and living agents may scavenge corpses). That return of the dead's code to the living is the engine's base matter in circulation.
**If the return of the dead is cut, do populations and their lineage diversity change by more than chance? And does the return need the corpse to be mutated (virulence), or only to come back (matter)?**

## 2. Operationalisation (an interpretation, marked as one)
"Force" is operationalised as a registered effect of the return of the dead on living hosts, lineage diversity and extinction at 240 units; "virulent" as the necrotic point mutation. Neither word is claimed to be measured beyond that. The test does not touch heat (the other base matter in section 6), which is left to a later study.

## 3. What is frozen
* `../cybergothic_intronsel/sel_world.py` (imported unchanged, bare arm: no tail), `../cybergothic_intronpop/pop_world.py` (its topology switch, imported unchanged), both engines (`../cybergothic_intronmech/engine/`, `../cybergothic_intronmech_r7/engine/`) and `../cybergothic_solar/analyse.py`.
* Added here: `bm_world.py`, `run_bm.py`, `regress_bm.py`, `replay_bm.py`, `analyse_bm.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `dev/`.

## 4. Design
* **Ecology:** INTRON-SEL-1's, without a tail: 36 founders, cap 180, native rules. **Topologies:** hybrid and canonical (`CG_TOPOLOGY`), evaluated separately and not pooled.
* **Arms (same seed, founders and random stream until the intervention bites):** `natural`; `cut` (corpses are made and kept to the engine's cap but never fermented, mutated, spliced or scavenged: `cfg.recycling` off); `inert` (the dead return, spliced as in `natural`, but the necrotic point mutation is skipped).
* **Seeds:** 1,000 new seeds 215000001 to 215001000 in each topology; development seeds 215099901 to 215099940 excluded. (Ranges 203 to 214 of the other studies were checked for overlap before writing this line.)
* **Outcomes at 60, 120, 180, 240 units:** living hosts; distinct founder lineages alive; founder-lineage Shannon entropy (nats); distinct living genomes; births; meltdown and failed-forecast deaths; reinjections; corpses held.

## 5. Registered claims
20,000 seed-cluster bootstrap resamples, RNG seeded from the SHA-256 of `base-1-v1-hybrid` and `base-1-v1-canonical`, p = `min(1, 2*(min(#<=0,#>=0)+1)/(n+1))`. **Holm step-down at 0.05 over five, two-sided, within each topology, at 240 units:**
* **F1** cut minus natural, living hosts. **F2** cut minus natural, founder-lineage entropy. **F3** cut minus natural, share of populations extinct.
* **F4** inert minus natural, living hosts. **F5** inert minus natural, founder-lineage entropy.
**Interval claims (not Holm-tested):** matter without virulence is "equivalent" if the 95% interval of F4 lies inside ±5 hosts and that of F5 inside ±0.15 nats. **Secondary, untested:** lineages, genomes, births, deaths, reinjections, and F1 and F2 at 120.

## 6. Readings fixed in advance
* **F1 to F3 supported (cut lowers living hosts, entropy; raises extinction):** the return of the dead is a force on these populations: it sustains numbers and spreads the living over more lineages. **Not supported:** the paper's reading of the dead as a resource that circulates has no support in the ecology, and section 6 would be revised to say so.
* **F4 and F5 equivalent:** the force is the return of matter, not its virulence; the mutation is not what matters. **F4 or F5 supported with the inert arm worse:** the mutation of the dead carries part of the effect (virulence in the registered sense). **Supported with the inert arm better:** the mutation costs the living.
* **Topologies:** claims are reported per topology; a disagreement is reported as one.
* None of this tests heat, the other base matter of section 6, and none of it says anything about Bataille or Land beyond the marked operationalisation.

## 7. Limits (stated before running)
One engine family, 36 founders, no tail, 240 units; `cut` removes every use of the dead, including scavenging, so it cannot separate splicing from scavenging; the intervention changes the random stream after its first bite; the direction and size of F1 to F3 were seen in a 40-seed development run (DEV_DISCLOSURE.md).

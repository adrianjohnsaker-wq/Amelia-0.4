# INTRON-POP-1: does a silent lineage help its neighbours, and by which route?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 22 December 2026 ("Seal and run. Added canonical topology."), after the development runs in DEV_DISCLOSURE.md.

## 1. Question

INTRON-SEL-1 found that founders carrying a closed intron leave about 30 more living hosts at 240 units than founders carrying the same digits run; SEL-2 found the effect does not need the insertion route. A post-hoc audit of 200 SEL-1 populations (`../cybergothic_intronsel/post_hoc/CHANNEL_AUDIT.md`) found that the advantage sits in agents that do not carry the founders' tail, that plain agents' hazard per action is unchanged, and that deaths per action fall steeply with zone occupancy. A development pilot of mosaic populations (`DEV_NOTES.md`; 160 populations) found that an active-founder lineage leaves more descendants when many of its neighbours' founders are silent, without taking up the silence itself.
**Does a silent lineage raise the population of active lineages that share its ecology (spillover)? If so, does the benefit travel through peer-directed actions (infection, shrapnel), through prophecy capture, or through density (the clock's congestion term)?**

## 2. What is frozen

* `../cybergothic_intronsel/sel_world.py` (imported unchanged), `pop_world.py` (the mosaic founders, imported unchanged by `pop1_world.py`), the viral-stop engine files (`../cybergothic_intronmech/engine/`, used in the hybrid topology), the CAN-2/R7 engine files (`../cybergothic_intronmech_r7/engine/`, used in the canonical topology) and `../cybergothic_solar/analyse.py`. This seal pins each of them.
* Added here: `pop1_world.py`, `run_pop1.py`, `regress_pop1.py`, `replay_pop1.py`, `analyse_pop1.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `DEV_NOTES.md`, `dev/`.

## 3. Design

* **Topologies:** two, run on the same seeds: **hybrid** (the viral-stop engine exactly as in SEL-1) and **canonical** (the CAN-2/R7 engine with the CCRU Numogram sets: furnace = Warp {3, 6}, time-circuit recycling zones {1, 2, 4, 5, 7, 8}; `CG_TOPOLOGY=canonical`). The fixed congestion value is four zone-mates in both (the founding occupancy of zones 1 to 9). Every claim is evaluated separately in each topology.
* **Ecology and tails:** as SEL-1 (36 founders, cap 180, native rules). Every founder carries the 7-digit tail, closed `6011109` (silent) or ruptured `6011100` (active); the digits and every founder signature are the same in all arms. The first k founders (by ident) of each of the nine zones are silent, k = 0 to 4 of 4. Each living agent belongs to the lineage of one founder (the label is inherited at fission), so it is a silent-lineage or an active-lineage agent whether or not it still carries its tail.
* **Arms (same seed, founders and random stream until an intervention bites; thirteen arms):**
  `s0 s1 s2 s3 s4` natural, 0, 9, 18, 27, 36 silent founders of 36;
  `peer3` s3 with peer-directed actions confined to the actor's own lineage type (the list of zone-mates a random choice is drawn from is filtered);
  `cap3` s3 with prophecy capture confined to donors of the owner's lineage type (the forecast's aggregate is still read over the whole zone);
  `capA3` s3 with active owners taking nothing from silent donors; `capS3` s3 with silent owners taking nothing from active donors;
  `part3` s3 with `peer3` and `cap3` together;
  `d0`, `d3` s0 and s3 with the congestion term of the clock rate fixed at its founding value (four zone-mates) instead of the zone's current occupancy;
  `partd3` s3 with both confinements and fixed congestion.
  A confinement in an all-active population has nothing to confine (the gate checks `peer0` and `cap0` equal `s0`).
* **Seeds:** 1,000 new seeds 214000001 to 214001000 in each topology. Excluded: development seeds 214099901 to 214099940 and every earlier range.
* **Outcomes at 60, 120, 180, 240 units:** living agents; living agents of silent-founder and of active-founder lineages; births; meltdown and failed-forecast deaths; actions.

## 4. Registered claims

All at 240 units. A_k(arm) is the number of living active-lineage agents divided by the number of active founders (36 - 9k); Sil_k(arm) the same for silent lineages. Spillover S(arm3, arm0) = A_3(arm3) - A_0(arm0), in descendants per active founder. 20,000 seed-cluster bootstrap resamples (one resampling of seeds shared by all contrasts), RNG seeded from the SHA-256 of `intron-pop-1-v1-hybrid` and `intron-pop-1-v1-canonical` (one analysis per topology), p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over ten, two-sided, within each topology:**

* **P1 spillover** A_3(s3) - A_0(s0). Does an active founder leave more descendants among silent neighbours than among active ones?
* **P2 dose** A_3(s3) - A_1(s1). Is the benefit larger at 27 silent founders than at 9?
* **P3 free-riding** A_3(s3) - Sil_3(s3). Do active founders out-yield silent ones in the same population?
* **P4 peer-directed actions** A_3(s3) - A_3(peer3). **P5 prophecy capture** A_3(s3) - A_3(cap3). **P6 both** A_3(s3) - A_3(part3).
* **P7 density** S(s3, s0) - S(d3, d0). **P8 all three** S(s3, s0) - S(partd3, d0).
* **P9 active owners' capture** A_3(s3) - A_3(capA3). **P10 silent owners' capture** A_3(s3) - A_3(capS3).

**Interval claims (not Holm-tested):** I1 linearity: L(s2) - (L(s0) + L(s4))/2 inside +-5 living hosts. I2 closure: S(partd3, d0) inside +-0.25 descendants per active founder; the same interval reported for S(peer3, s0), S(cap3, s0), S(part3, s0), S(d3, d0). **Secondary, untested:** the same contrasts at 60 and 120; living, births, meltdown and failed-forecast deaths by arm; extinctions.

## 5. Readings fixed in advance

* **P1 supported:** a silent lineage raises the yield of active lineages that share its ecology: the population advantage is shared, not held only by the lineage that carries the silence. P1 not supported: the pilot's spillover was noise at its size and the SEL-1 advantage is carried by the silent lineage alone.
* **P5 or P6 supported and the remaining spillover inside +-0.25:** the benefit travels through prophecy capture (the 30% levy a successful forecast takes from every zone-mate). P9 and P10 then give the direction: P9 positive means active owners' capture from silent donors supplies the active lineage's advantage; P10 negative means silent owners' capture from active donors costs it; the spillover is the net of the two flows. **(interpretation)** a lineage whose forecasts are silenced is a cheaper neighbour for the lineages that still run theirs.
* **P4 supported:** peer-directed actions carry part of it; **P4 not supported:** they do not.
* **P7 or P8 supported (either sign):** the congestion term shapes the spillover (a positive contrast says density supplies it; a negative one says density damps it). Neither supported with S(partd3, d0) outside +-0.25: the benefit runs through a channel none of the interventions removed (the shared resource pools, births, or an interaction of the interventions).
* **I1 met:** the population is linear in the silent share, so there is no threshold or superadditive feedback at this size; not met: a nonlinearity is reported in its own right.
* **Topologies:** a claim is reported as supported in a topology only where it passes that topology's Holm test; the two topologies are not pooled. If P1 is not supported in a topology, the spillover is absent there, the channel contrasts P4 to P8 are read as descriptive (there is nothing to carry), and P9 and P10 are read as the effect of each direction of capture on the active lineage. A topology in which the silent lineage out-yields the active (P3 negative) is reported as such.
* None of these is a claim about prophecy capture or density in the wild; each confinement is one way of removing one route, and a confinement that changes the list a draw is made from also changes the random stream from that point.

## 6. Limits (stated before running)

Two topologies of one engine family, 36 founders, one tail and one body; lineage labels follow descent, not genome, so a silent lineage can lose its tail and an active lineage can acquire one; the spillover contrast is per founder and mixes births and deaths; per-action and per-unit-time hazards differ in a crowded zone; the confinements are artificial organisms-world interventions, and the capture confinements change total energy flows for both lineages; the engine is the same in both topologies, but nothing is claimed beyond the two Numogram wirings; the direction of several contrasts was seen in the development run (DEV_DISCLOSURE.md).

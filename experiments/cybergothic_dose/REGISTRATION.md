# BASE-3: dispersal or dose? What does the work in BASE-2's heat-wide arm

**Status: DRAFT (25 December 2026). Sealed only when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists. Sealing and running need the author's explicit go-ahead, which has not been given.** The record is a public GitHub commit, not an RFC 3161 timestamp.

## 1. Question
BASE-2 found that sharing the energy of meltdowns at once among every living host (heat wide) raised living hosts by +14.7 (hybrid) and +10.7 (canonical) over the engine's vault route and by about +15 and +12 over no return. It also handed hosts about twice the energy the vault route releases (about 89 to 100 units a world against 47). **So was it the dispersal over the plane that did the work, or only the larger dose?** A third alternative is that the route (immediate and direct, against stored and released into the Plex pool) is what matters.

## 2. Operationalisation (an interpretation, marked as one)
Spread is the number of recipients: one host, the melting host's own zone, or every other living host. Dose is the share of the melting host's energy given up (17.5%, 35%, 70%); the dose realised in a world also depends on how much energy hosts hold, so it is reported. "Plane of immanence" is read only as the set of all living hosts. Nothing here traces a unit of energy from a death to its recipient.

## 3. What is frozen
`../cybergothic_cycle/cy_world.py` and `../cybergothic_basemat/bm_world.py` (imported), `../cybergothic_intronsel/sel_world.py`, `../cybergothic_intronpop/pop_world.py`, both engines, `../cybergothic_solar/analyse.py`; added here: `ds_world.py`, `run_ds.py`, `regress_ds.py`, `replay_ds.py`, `analyse_ds.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `dev/`.

## 4. Design
BASE-1's ecology (INTRON-SEL-1 without a tail, 36 founders, cap 180), both topologies, evaluated separately and not pooled; 1,000 new seeds 217000001 to 217001000 (checked against ranges 203 to 216); development seeds 217099901 to 217099940 excluded. Seven arms on the same seeds:
* **natural**: the engine's vault route. **heatnone**: no return of the heat's energy.
* **wide50 / wide100 / wide200**: 17.5% / 35% / 70% of a melting host's energy shared equally among all other living agents in every zone, no vault. (wide100 is BASE-2's heat wide.)
* **local100**: 35% shared among the melting host's zone-mates (to one random other agent if it has none). **one100**: 35% to one random other living agent. (Same share as wide100, no plane.)
The random choice in local100 and one100 uses a separate generator, so the engine's stream is not touched by the choice. **Outcomes** at 60, 120, 180, 240 units as BASE-2, with the energy flows (realised doses) and energy and heat held.

## 5. Registered claims
20,000 seed-cluster bootstrap resamples; RNG from the SHA-256 of `base-3-v1-hybrid` and `base-3-v1-canonical`; p = `min(1, 2*(min(#<=0,#>=0)+1)/(n+1))`. **Holm step-down at 0.05 over twelve, two-sided, within each topology, at 240 units**, on founder-lineage entropy and living hosts, for six pairs: **A** wide100 minus one100 and **B** wide100 minus local100 (spread at the same share); **C** wide100 minus wide50 and **D** wide200 minus wide100 (dose at the same spread); **E** wide50 minus natural (plane against vault at near-matched dose); **F** one100 minus natural. **Interval claims (not Holm-tested):** spread is "not a carrier" if the 95% intervals of A and B for living hosts lie inside ±5 and for entropy inside ±0.15 nats. **Secondary, untested:** each arm minus heatnone, realised doses, energy and heat held, lineages, extinct share.

## 6. Readings fixed in advance
* **Dose is the carrier** if C and D are positive and supported and A and B are inside the margins: the energy, not its spread, does the work, and "dispersal over a plane" is not supported by this channel.
* **Dispersal is a carrier** if A and B are positive and supported (wide100 above one100 and local100 at the same share): spread adds to dose.
* **Route is a carrier** if E is supported (plane against vault at about the same dose) and the dose contrasts are small.
* A mixture is reported as one. Topologies are reported separately and not pooled.
* Realised doses differ across arms at the same share (hosts hold different energy), so "same dose" means the same share and the contrast is read with the realised doses in view; no per-unit adjustment is registered.

## 7. Limits (stated before running)
Doses are nominally and not exactly matched (in the development and gate runs one100 realised about 0.7 of wide100's dose in hybrid, and wide200 about 2.5 times wide100's in canonical); energy given to a single host may be partly wasted if hosts are energy-capped (the engine has no per-agent cap that we know of); heat wide and its relatives change who is alive to melt down, which changes later doses; one engine family; the direction of the contrasts was seen in a 40-seed development run (DEV_DISCLOSURE.md), which also differed from the BASE-2 cohort for wide100 against natural (about 0 against +14.7 in hybrid), a sign of the noise at that size.

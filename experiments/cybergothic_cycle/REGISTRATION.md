# BASE-2: the cycle of the dead (where, when and how widely the dead return)

**Status: DRAFT (25 December 2026). Sealed only when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists. Sealing and running need the author's explicit go-ahead, which has not been given.** The record is a public GitHub commit, not an RFC 3161 timestamp.

## 1. Question
BASE-1 found that the return of the dead is a force on persistence and diversity, and that the dead's mutation is not needed. The author's reading (25 December 2026) puts that return inside a longer cycle: disintegration, then heat, then energy dispersing and becoming formless, spreading over a larger space, dispersed over a plane of immanence before it is pulled into an actuality. BASE-2 asks which parts of that cycle, as the engine has them, carry the force: **does it matter where the dead go (dispersal), when they go (the dwell in the formless), and to whom (return of the same against return to the other)?**

## 2. Operationalisation (an interpretation, marked as one)
The engine's own path of a corpse: it is made at death (disintegration; meltdown deaths carry the heat), is moved to the Plex (zone 0) and waits there, anonymous (the formless; BASE-1 showed that its mutation is not what matters), is spliced into one host drawn at random over the Time-Circuit zones (dispersal over a plane), and becomes part of that host's code (actualisation). BASE-2 changes one stage per arm: **dispersal** (to whom or where), **dwell** (how long in the Plex). "Plane of immanence" is read only as the set of living hosts across which the dead are spread, and "actuality" only as the splice. Neither is measured beyond that, and the dead's passage from heat to payload is not tracked as energy. Heat enters only through BASE-1's salvage channel, which is not varied here.

## 3. What is frozen
`../cybergothic_basemat/bm_world.py` (imported, natural arm), `../cybergothic_intronsel/sel_world.py`, `../cybergothic_intronpop/pop_world.py`, both engines, `../cybergothic_solar/analyse.py`; added here: `cy_world.py`, `run_cy.py`, `regress_cy.py`, `replay_cy.py`, `analyse_cy.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `dev/`.

## 4. Design
INTRON-SEL-1's ecology without a tail (36 founders, cap 180), hybrid and canonical, evaluated separately and not pooled. Six arms on the same seeds and founders:
* **natural**: the engine as it is.
* **homed** (return of the same): the payload may go only to a living Time-Circuit host of the dead agent's own lineage; otherwise the corpse waits (the engine's own waiting rule).
* **pooled** (no dispersal): the payload always goes to one host, the lowest ident among Time-Circuit hosts.
* **wide** (a wider plane): the host is drawn uniformly from every living agent in every zone.
* **fast**: the dwell is 5% of the engine's. **slow**: 400% of the engine's.
The necrotic mutation is applied as in the engine in all arms. **Seeds** 216000001 to 216001000 in each topology (new; checked against ranges 203 to 215); development seeds 216099901 to 216099940 excluded. **Outcomes at 60, 120, 180, 240 units:** living hosts, lineages, founder-lineage entropy, births, meltdown deaths, reinjections; dispersal descriptors (distinct hosts and zones per 100 reinjections, median dwell).

## 5. Registered claims
20,000 seed-cluster bootstrap resamples; RNG from the SHA-256 of `base-2-v1-hybrid` and `base-2-v1-canonical`; p = `min(1, 2*(min(#<=0,#>=0)+1)/(n+1))`. **Holm step-down at 0.05 over twelve, two-sided, within each topology, at 240 units:** each of homed, pooled, wide, fast and slow minus natural on founder-lineage entropy and on living hosts (ten); wide minus pooled on entropy and on living hosts (two). **Interval claims (not Holm-tested):** fast and slow are "equivalent" to natural if the 95% interval for living hosts lies inside ±5 and for entropy inside ±0.15 nats. **Secondary, untested:** lineages, extinct share, births, deaths, reinjections, dispersal descriptors.

## 6. Readings fixed in advance
* **Dispersal matters** if pooled is lower than natural, or wide is higher than natural, or wide minus pooled is positive, on entropy (and living hosts): spreading the dead over more hosts and zones is part of the force. **Dispersal does not matter** if all of these are inside the registered margins: the force is that the dead return, not where.
* **Return of the same against the other:** homed higher than natural means the dead help their own line (heredity); lower means they help by going elsewhere (diffusion across lines). Equivalent means neither.
* **Dwell:** fast or slow differing from natural means the time in the formless is part of the cycle; both equivalent means the stage is not a carrier (in this engine).
* None of this measures energy, heat or the plane of immanence, and none of it supports a claim about Deleuze, Bataille or Land beyond the marked operationalisation.

## 7. Limits (stated before running)
One engine family; the dwell arms change the event times and so the random stream after the first bite; homed makes some corpses wait for a same-lineage host, which changes how many are returned (reported as reinjections); pooled puts all returns on one host at a time, so it confounds dispersal with concentration of code on one agent; the dispersal descriptors are counts of recipients, not of energy; the direction and rough size of the contrasts were seen in a 40-seed development run (DEV_DISCLOSURE.md).

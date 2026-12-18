# WIRE-1: is the Numogram's advantage in the full ecology carried by its syzygy edges?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 18 December 2026, after the development pilot described in section 7.

## 1. Question

SOLAR-2 (sealed, run; 96 seeds) found that on the full Reactor ecology the canonical Numogram wiring needed *less* solar supply to persist than a degree-matched random closed wiring: S50 1.021 against 1.107, canonical minus closed −0.085 [−0.121, −0.052]. (SOLAR-1 on the bare engine found the opposite sign; the full ecology is the paper's own.) The random closed wiring is one edge-swap chain per seed that keeps degrees and self loops and shuts the Warp, so it also breaks the Numogram's ten syzygy edges (z, 9 − z), which the canonical graph contains in full. A random closed graph keeps on average 5.2 of them (range 2 to 9 in 256 draws).
**Does the canonical advantage come from the syzygy edges? If the ten edges are held fixed and everything else is rewired, does the ecology recover the canonical threshold; if they are broken as far as degrees allow, does it get worse?** This extends SOLAR-2's surprise into a structural question; it does not revisit its claims.

## 2. What is frozen

* SOLAR-2's harness unchanged: `../cybergothic_solar2/` (`full_solar_world.py`, `confirm2.py`, `engine/`) and SOLAR-1's graph code `../cybergothic_solar/graph_control.py`. Their own seals pin them; this seal also pins the hash of each imported file.
* Added here: `wire_graph.py` (generators), `run_wire.py`, `regress_wire.py`, `replay_wire.py`, `analyse_wire.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Arms (four, paired by seed):** `canonical` (the engine's own graph, passed as an explicit adjacency); `closed` (SOLAR-1's chain, imported); `syz_kept` (an 8,192-attempt degree-preserving swap chain on the nineteen non-syzygy edges only; all ten syzygy edges fixed; in 256 draws 252 distinct graphs, 7.2 canonical edges replaced on average); `syz_broken` (from the `closed` graph, a 16,384-attempt chain that accepts only swaps that do not increase the syzygy-edge count; reaches 2 in all 256 draws, which appears to be the floor the degrees and self loops allow; 13.4 canonical edges replaced on average). Every graph keeps in- and out-degrees and the self loops and has no Warp exit. The chains are finite and do not claim uniform sampling of all such graphs.
* **Measures and grid:** as SOLAR-2: S in {0.8, 0.9, ..., 1.6, 2.0, 3.0}, g = 0.15, native feedback gain, population cap 1,500, 300 time units, extinction absorbing. Seeds 197000001 to 197000192 (192, shared across arms and S: paired). 8,448 worlds, about 3 s each, about 1.8 h on four workers. Excluded: development seeds 196099901 to 196099924 and every SOLAR-2 seed.
* **Statistic:** S50 is the isotonic (PAVA) crossing of 0.5 by survival over S 0.8 to 1.6 (SOLAR-1's `pava` and `crossing`). Seed-cluster bootstrap, 20,000 resamples, one resampling of seeds shared by all arms, RNG seeded from the SHA-256 of `wire-1-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(B+1))`; 95% percentile intervals.

## 4. Registered claims

Holm step-down at 0.05 over three, two-sided:

* **W1 = S50(syz_broken) minus S50(syz_kept).** Breaking the syzygy edges versus keeping them.
* **W2 = S50(syz_kept) minus S50(canonical).** Whether anything of the canonical advantage remains once the ten syzygy edges are kept and the rest is rewired.
* **W3 = S50(closed) minus S50(canonical).** SOLAR-2's SC2 on new seeds (sign flipped; positive means the canonical wiring needs less supply). Included so that the structural contrasts are read against a replication of the effect they are meant to explain.

Secondary, with intervals, untested: S50 for every pair of arms; meltdowns, flights, catastrophes, deaths and births in window at S in {2, 3} per arm and pair; survival by S per arm; syzygy-edge counts of the graphs.

## 5. Readings fixed in advance

* **W3 not supported:** SOLAR-2's canonical advantage did not replicate, and W1 and W2 are read as descriptions of wiring variation, not as an explanation of it.
* **W3 supported, W1 supported (syz_broken worse than syz_kept) and W2 not supported:** the canonical advantage is carried by the syzygy edges. The five antagonistic pairs of the Numogram are doing structural work in the ecology, as pairs of zones that can be crossed directly.
* **W3 supported, W1 not supported and W2 supported:** the advantage is not the syzygy edges; something else in the canonical wiring (for instance the particular matrix of the other nineteen edges, the way they connect the circuit zones to the furnace) carries it. Not identified here.
* **W3 supported, W1 and W2 both supported:** the syzygy edges matter and do not account for all of it.
* **W1 and W2 both not supported:** this design cannot separate the syzygy edges from the rest. An interval containing both zero and an effect the size of W3 is inconclusive, not evidence of absence.
* The pilot (section 7) saw the sign of the W2 point estimate and not that of W1; no reading here depends on it.

## 6. Audits

* `regress_wire.py` (before and after): forty seeds of every generated graph validate (degrees, self loops, no Warp exit); `syz_kept` keeps all ten syzygy edges; `syz_broken` has no more than `closed`; the explicit canonical adjacency reproduces SOLAR-2's `graph=None` canonical record exactly on three seeds; `syz_broken` differs from canonical on all three.
* `replay_wire.py`: 48 cells re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Development run (disclosed)

24 seeds 196099901 to 196099924, four arms, S 0.8 to 1.6 (864 worlds, about 12 minutes; `dev/dev_196099901.json.xz`). S50 by arm: canonical 1.033, closed 1.056, syz_kept 1.078, syz_broken 1.100. Those numbers are not monotone in syzygy-edge count (syz_kept has ten and sits above closed), and at n = 24 the arms cannot be separated; the pilot does not tell us which of the readings in section 5 to expect. Meltdowns at S = 1.2: 107, 109, 106 and 87 mean per world; flights 220, 203, 273, 218. The cohort size (192) was set to be twice SOLAR-2's because the contrasts of interest are expected to be smaller than SC2.

## 8. Limits, stated now

* The syzygy edges are fixed here as the engine's pairing (z, 9 − z), but the engine's own twin-resource transfer uses `9 − z` by index and does not depend on the graph. Only movement between zones follows the graph. So this tests the syzygy edges as paths, not the antagonism of the pairing as such.
* `syz_broken` reaches a floor of two syzygy edges (apparently the degree constraints), so it is "as broken as the degrees allow", not zero.
* One engine (the full Reactor ecology), one cap, one clock gain. The finite swap chains do not sample all graphs uniformly. The comparison varies wiring per seed, so wiring variance is part of the seed variance for the three random arms; one fixed graph per arm would be a different, smaller study.
* Reconstitution from the archive is off, as in SOLAR-2.

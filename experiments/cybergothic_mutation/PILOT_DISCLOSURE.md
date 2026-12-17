# CyberGothic mutation wing: surplus-driven mutation (disclosed pilot, unsealed)

**Status: exploratory pilot. Nothing here is registered or sealed.** Written 17 December 2026. This is the deferred arm of SOLAR-1: a rule by which
surplus energy raises mutation and opcode rewriting. It is a model change, so it lives apart from the frozen SOLAR-1 harness, which it imports unchanged.

## The rule

`mut_world.py` subclasses `SolarWorld` (frozen at `ccd1b965`) and changes only the mutation lines of `act`. After each action both the genome-mutation probability
(native 0.12 in the furnace, 0.035 elsewhere) and the opcode-matrix mutation probability (native 0.025) are multiplied by

    f = base + K * s,   s = max(0, energy - 4) / 4   (energy above the fission gate, in units of the gate)

* `base = 1, K = 0` is the native engine. The regression (`regress_mut.py`, `pilot_results/regress_mut.txt`) shows it identical to `SolarWorld` on six seed-and-S pairs, with the same random draws, and that K = 10 differs.
* `base = 1, K > 0` adds surplus-driven mutation on top of the native rate.
* `base = 0` makes **all** mutation surplus-driven. `K = 0` then means no genome-background or opcode mutation at all.
* S is the SOLAR-1 solar influx. g is fixed at the native 0.15.

## What was run (all pilot seeds, to be excluded from any later cohort)

| File | Seeds | Content |
|---|---|---|
| `pilot_mut1` | 9000 to 9011 | base 1; canonical and open; S 1.0 to 3.0; K 0, 1, 3, 10, 30; cap 1,500 |
| `pilot_mut2` | 9100 to 9107 | base 1; S 1.2 to 3.0; K 0, 100, 300, 1000 |
| `pilot_mut3_endogenous` | 9200 to 9207 | base 0; S 1.2 to 3.0; K 0, 3, 10, 30, 100 |
| `pilot_mut4_lowK` | 9300 to 9307 | base 0; S 1.5, 2.0, 3.0; K 0, 0.1, 0.3, 1, 3 |

`mut_pilot.py` runs them; `summarise_mut.py` prints every cell (`pilot_results/*.summary.txt`); `mut_tables.py` regenerates the tables below. The measures are SOLAR-1's (survival; persisting innovations per birth in the window 100 to 250).
Seeds were not matched across pilots, and the pilots were designed in sequence after seeing the earlier ones.

## Results

### Table M1. Surplus-driven mutation added to the native rate (canonical graph, S = 2.0, population cap 1,500; K = 0 pools both pilots, K = 1 to 30 from the first pilot (12 seeds), K = 100 to 1000 from the second (8 seeds))

| K | survived | births per world | genome mutations | opcode-matrix rewrites | meltdowns | persisting per birth |
|---|---|---|---|---|---|---|
| 0 | 20/20 | 881 | 3802 | 517 | 137 | 0.15 |
| 1 | 12/12 | 950 | 5142 | 1137 | 82 | 0.27 |
| 3 | 12/12 | 920 | 6470 | 1991 | 122 | 0.13 |
| 10 | 12/12 | 913 | 7600 | 3218 | 101 | 0.16 |
| 30 | 12/12 | 885 | 8577 | 4587 | 104 | 0.15 |
| 100 | 8/8 | 884 | 9723 | 5974 | 128 | 0.13 |
| 300 | 8/8 | 916 | 10130 | 6595 | 107 | 0.18 |
| 1000 | 8/8 | 898 | 10425 | 7000 | 100 | 0.14 |

### Table M2. All mutation surplus-driven, none native (canonical graph, S = 2.0; K = 0 means no mutation at all; 8 seeds per K, 16 where two pilots overlap)

| K | survived | births per world | genome mutations | opcode-matrix rewrites | meltdowns | persisting per birth |
|---|---|---|---|---|---|---|
| 0 | 14/16 | 211 | 569 | 0 | 0 | 0.00 |
| 0.1 | 8/8 | 380 | 1403 | 91 | 61 | 0.16 |
| 0.3 | 7/8 | 851 | 1636 | 157 | 36 | 0.59 |
| 1 | 8/8 | 907 | 3326 | 538 | 109 | 0.23 |
| 3 | 16/16 | 934 | 4477 | 1237 | 129 | 0.29 |
| 10 | 8/8 | 916 | 6083 | 2872 | 126 | 0.21 |
| 30 | 8/8 | 912 | 7023 | 4149 | 107 | 0.27 |
| 100 | 8/8 | 896 | 8253 | 5622 | 124 | 0.23 |

### Table M3. The same on the random graph with one Warp exit (S = 2.0)

| K | survived | births per world | genome mutations | opcode-matrix rewrites | meltdowns | persisting per birth |
|---|---|---|---|---|---|---|
| 0 | 16/16 | 472 | 2651 | 0 | 0 | 0.60 |
| 0.1 | 8/8 | 555 | 2108 | 38 | 32 | 0.48 |
| 0.3 | 8/8 | 790 | 2541 | 103 | 14 | 0.51 |
| 1 | 8/8 | 877 | 2265 | 341 | 16 | 0.47 |
| 3 | 16/16 | 853 | 3033 | 835 | 21 | 0.64 |
| 10 | 8/8 | 824 | 4430 | 2048 | 20 | 0.56 |
| 30 | 8/8 | 840 | 5440 | 3151 | 16 | 0.67 |
| 100 | 8/8 | 836 | 6268 | 4323 | 20 | 0.59 |


## What the pilot shows

1. **Adding surplus-driven mutation to the native rate is a null lever.** It raises genome mutations about 1.7 to 3 times and opcode-matrix rewrites about 13 times (517 to 6,000 and more at S = 2.0), and survival, births (881 to 950 per world),
   meltdowns and persisting innovations per birth do not move beyond noise at any K up to 1,000 (Table M1). No error catastrophe appears. The probability saturates: from K of about 100 the volume stops rising.
   The likely reason is that the native opcode rate has no headroom. At 0.025 per action a world rewrites its 45-entry matrix about 500 times, about 11 per entry, so the matrix is already thoroughly shuffled.
2. **Mutation is necessary for the ecology's capacity, and the dose-response is sharp at the low end.** With no mutation at all (base 0, K = 0) the canonical world is nearly sterile and cool: 211 births per world against about 900, and zero meltdowns (Table M2).
   Births rise from 211 to 380 at K = 0.1, then to 851 at K = 0.3, and plateau at 900 to 935 from K = 1. Meltdowns appear with the first opcode rewrites, from 0 to 61 at K = 0.1.
   On the open graph the same ramp is milder (472 to 877 births; meltdowns 0 at K = 0 and 32 at K = 0.1).
   So in this model heat deaths, and the capacity they come with, are mutation-born: the opcode matrix at its initial state does not make hot, productive hosts.
3. **Persisting novelty per birth shows no peak in K.** It is noisy at 8 seeds per cell (0.16 to 0.59 in the canonical arm for K between 0.1 and 100) and shows no pattern beyond the K = 0 floor; the open arm sits at 0.5 to 0.7 for every K including 0.
   The canonical K = 0 value is 0.00 but its births are also low, and the open K = 0 value is already 0.60, so the measure does not separate "no mutation" from "mutation" there. This measure counts any new genome string, so it is dominated by the persistence of survivors and not by mutation.
4. **Not seen:** an error catastrophe, a band of K where novelty or survival peaks, or any effect of the surplus coupling as such. Surplus-coupled and constant mutation of the same volume were not compared (this needs a volume-matched design).

## Limits

* Eight to twelve seeds per cell, pilots run in sequence and designed after seeing each other. These tables show where to look; they are not tests.
* The surplus s is small for most agents (few hold more than the fission gate), so K needs to be large before the coupling bites in the multiplicative form, and a small K with base 0 still turns mutation on for any agent above the gate.
* The novelty measure counts any new string. It cannot see whether a rewrite of the opcode matrix is adaptive.
* K is a coupling constant in a rule I added; it is not an empirical quantity.

## Proposed registration (MUT-1) for discussion; not sealed

* **Primary manipulation:** base 0 (all mutation surplus-driven) and K, because adding to the native rate is saturated and a null lever. Grid K in {0, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 3, 10}, a few S values (for example 1.5, 2.0, 3.0), arms canonical and open, a new seed block, cap 1,500, horizon 300.
* **Q1 (threshold):** is there a sharp K at which births per world cross half of their plateau, and does it differ between arms?
* **Q2 (virulence is mutation-born):** meltdown deaths per world and as a share of deaths against K.
* **Q3 (novelty):** a measure that can see mutation is needed before this is registered. Candidates: new distinct *executed opcode trigrams* per window, or the distribution of the opcode matrix over time. Persisting new genome strings would stay as a secondary.
* **Volume-matched control:** a constant-rate arm whose total mutation volume equals the surplus-driven arm's, to ask whether coupling to surplus matters at all and not only whether mutation does.

## Decisions needed

1. Is base 0 (all mutation surplus-driven) the right primary manipulation, given that adding to the native rate is saturated?
2. Which functional novelty measure should replace "persisting new genome strings" for Q3?
3. Which S values, and whether to include the volume-matched control in the first registration.

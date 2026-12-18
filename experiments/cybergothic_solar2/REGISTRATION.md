# SOLAR-2 — the solar economy on the full ecology (DRAFT, not sealed)

**Status.** Draft. Nothing in this directory has been run for confirmation. The seal is the git commit that adds `SEALED_REGISTRATION_SHA.txt`, pinning the SHA-256 of every frozen file listed at the end.

## 1. Why SOLAR-2

SOLAR-1 ran Land's solar economy on the *bare* base engine (`legacy_engine.World`). That engine has ten opcodes, a line of flight that defaults to off, and no catastrophe. The paper's ecology (§2) is the Reactor layer: fifteen opcodes in three families, the transient line of flight (θ = 12 actions), the catastrophe opcode, and meltdown ("heat death") as a first-class event. SOLAR-2 repeats the solar experiment on that ecology. SOLAR-1 stays as the base-engine result; SOLAR-2 is the paper's own world.

## 2. Instrument

`full_solar_world.FullSolarWorld(Reactor)`; `engine/` holds the frozen base engine, topology module and Reactor layer (hashes below).

* **S (solar intake)** scales the intake cap (0.34), the renewal cap (0.30) and the reactor pulse renewal (0.18). S = 1 is the native ecology. SOLAR-1 scaled the first two only; the pulse is scaled here because the Reactor layer has one.
* **g (clock gain)** multiplies the clock rate. Native g = 0.15. It is fixed at 0.15 in Block A.
* **feedback_gain** is the Reactor's catastrophe multiplier (native 1.35: `heat ← min(12, 1.35·heat + 0.8)`, energy −0.12). Fixed at native in Block A, varied in Block B.
* **Reconstitution off.** The Reactor layer can re-seed an extinct population; here extinction is absorbing, as in SOLAR-1 (survival is the outcome).
* **Line of flight on** (transient, θ = 12), so the Warp-closed arm is closed in *topology*, not absolutely: a flight can still cross a closed edge, exactly as in the paper's CLOSED-1.
* Topology: `canonical` is the native graph; `closed`, `open` are SOLAR-1's graph controls (imported unchanged from `../cybergothic_solar/graph_control.py`); `placebo_outside` and `placebo_entrance` are PLACEBO-1's rewirings (imported unchanged from `../cybergothic_placebo/placebo_graph.py`).
* Measures are SOLAR-1's (`confirm2.run_cell`): T = 300, burn-in 100, novelty window (100, 250], population cap 1,500; plus meltdowns, flights, catastrophes (the `ampy_feedback` count), deaths.

**Gate (`regress2.py`, passed on seeds 1–4).** `FullSolarWorld(S = 1, g = 0.15)` reproduces the archived `Reactor` world exactly (event counts, actions, model time, every living agent's genome/energy/heat/zone, the opcode matrix); S = 2 and g = 0 differ; flight and catastrophe events occur (245–449 per seed).

## 3. Design (Block A, primary)

Arms: canonical, closed, open, placebo_outside, placebo_entrance. S ∈ {0.8, 0.9, …, 1.6, 2.0, 3.0} (eleven values). Seeds 194000001–194000096 (96, shared across arms and S: paired). 5,280 worlds, about 3 s each, about 1.2 h on four workers.

The S grid 0.8–1.6 is where survival crosses 0.5 in the pilot; S = 2.0 and 3.0 are the plateau where every arm survives and the burden measures are read.

## 4. Claims (Holm step-down at 0.05 over five p-values; 20,000 seed-cluster bootstrap resamples, seeds resampled jointly across arms)

| id | contrast | test |
|---|---|---|
| SC1 | S50(closed) − S50(open), isotonic (PAVA) S50 over S 0.8–1.6 | two-sided |
| SC2 | S50(canonical) − S50(closed) | two-sided |
| SC3 | **Heat death**: meltdowns per world, open − closed, averaged over S ∈ {2.0, 3.0} | two-sided |
| SC4 | **Line of flight**: flights per world, open − closed, averaged over S ∈ {2.0, 3.0} | two-sided |
| SC5 | **Specificity**: meltdowns, placebo_outside − open > 0 and placebo_entrance − open > 0 | intersection–union: p = max of the two one-sided p |

p = min(1, 2·(min(#≤0, #≥0)+1)/(B+1)) for two-sided; one-sided p = (#≤0+1)/(B+1). RNG seeded from the SHA-256 of the label `solar-2-v1`.

**Exploratory (no claims):** catastrophes, deaths, births, persisting innovations per birth, per-S curves for every measure, placebo S50 and meltdowns relative to closed.

## 5. Block B (exploratory, no claims)

Closed and open at feedback gain 1.0, 1.8, 2.5 and at clock gain g = 0, 0.5, 1.5, 4 (native feedback gain), S ∈ {1.0, 1.4, 2.0, 3.0}, 48 seeds (194100001–194100048): 2,688 worlds. Reported as the open-minus-closed contrast in meltdowns, flights and survival per setting, with seed-cluster 95% CIs. No Holm family: Block B maps how the Block-A contrasts move with the two gains and is read as a response surface, not tested.

## 6. What the pilot suggests (disclosed in `DEV_DISCLOSURE.md`)

Survival saturates early in the full ecology (every arm survives from S ≈ 1.4), so S50 contrasts are expected to be small (SC1, SC2 are genuinely open). The heat-death and line-of-flight contrasts are large in the pilot: opening the Warp roughly halves meltdowns and removes about 97% of flights. SC3–SC5 are therefore the claims that carry this experiment, and SC1–SC2 tell us whether the open Warp also moves the survival threshold on this ecology (it did, strongly, on the bare engine).

## 7. Disclosed choices

* S scales the pulse (new relative to SOLAR-1).
* Reconstitution off; line of flight on; native catastrophe multiplier 1.35 in Block A (the Reactor's default; an earlier pilot world elsewhere used 1.8 and Block B covers it).
* The primary survival outcome now has a narrow threshold range because the full ecology is more survivable at low S than the bare engine; the grid starts at 0.8, where all arms are extinct in the pilot.
* Records are public git commits, not RFC 3161 timestamps.

## 8. Run order

`sh run_cohort.sh` (gate → Block A → replay audit → analysis → Block B → gate). Only after the seal commit.

## 9. Frozen files (SHA-256 recorded in the seal)

`engine/legacy_engine.py` 2472c39f… · `engine/topology.py` 979a844e… · `engine/reactor.py` 2502ee6c… · `full_solar_world.py` · `confirm2.py` · `regress2.py` · `replay2.py` · `analyse2.py` · `run_cohort.sh` · `../cybergothic_solar/{graph_control,analyse}.py` · `../cybergothic_placebo/placebo_graph.py`.

# MUT-1 development runs (disclosed, unsealed, excluded from the cohort)

Everything here was run to build and test the harness, to choose the novelty window, and to calibrate the volume-matched control.
**None of these seeds is in the confirmatory cohort, and the direction of several answers was visible in them. The registration is not blind to them.**

Development seeds: `186199901` to `186199996` (all runs below use a prefix of this range). Mutation-wing pilot seeds `9000` to `9011`, `9100` to `9107`, `9200` to `9207` and `9300` to `9307`
(see `../cybergothic_mutation/PILOT_DISCLOSURE.md`) and the SOLAR-1 pilot, development and cohort seeds are also excluded.

## What was run (`dev/`)

| File | Worlds | Purpose |
|---|---|---|
| `dev1.json.xz` | 72 | Timing and trigram saturation (canonical S = 1.2 and 2.0, open S = 1.0; K = 0 to 3; 4 seeds). Showed the world counts every founder as a birth, so the registered window is indexed by post-founding births. |
| `dev2.json.xz` | 288 | Choice of the novelty window: 12 seeds, S = 1.2 and 1.6 (canonical) and 1.0 and 1.3 (open). |
| `cal.json.xz` | 768 | Calibration of the constant rate: base = 0 at K = 0.3, 1, 3 and the native reference at the two S50 points, 96 seeds. |
| `val.json.xz` | 576 | Check of the chosen constants (base = c, K = 0) against the base = 0 arms, 96 seeds. |
| `dev3.json.xz` | 1,296 | The full registered grid on 12 seeds, to test the runner and the analysis script end to end (`dev3_analysis.json`). The replay audit of 48 of these worlds gave 0 mismatches. |

## What the development runs showed

* **Speed.** About 8 worlds per second on 4 cores, so the registered cohort (13,824 worlds) takes about half an hour.
* **Founders count as births.** The engine's own `birth` counter includes the 36 founders, which is why the pilot's "births" read about 900. MUT-1 indexes windows by *post-founding* births, and the founders are excluded.
* **Trigram vocabulary.** The 10 opcodes give 10^3 = 1,000 possible trigrams. By post-founding birth 50 the mean observed fraction is 0.24 to 0.52 in every cell; by birth 100 it is 0.33 to 0.83, and by birth 200 up to 0.97. The registered window (25, 50] therefore has headroom and the guard (mean fraction above 0.9 is censored) does not bind there.
  The early windows are insensitive to mutation, because the founders' repertoire dominates until about birth 25; the dose effect appears after birth 25.
* **Reach.** At the canonical S50 point the sterile baseline (base = 0, K = 0) reached 50 post-founding births in 3 of 12 worlds, so novelty at K = 0 is estimated only from the worlds that reach the window; this is conservative for the dose claim, and the reach fraction is reported.
* **Calibration.** Gated mutation events per action (background or furnace genome mutations plus opcode rewrites; shrapnel mutations are not f-gated and are excluded), relative to the native engine, in the base = 0 arms at 96 seeds:

| Point | K = 0.3 | K = 1 | K = 3 |
|---|---|---|---|
| Canonical, S = 1.2 | 0.237 | 0.494 | 0.850 |
| Random open, S = 1.0 | 0.069 | 0.195 | 0.455 |

  At K up to 3 the surplus-driven volume is **below** the native rate at both points, so the volume-matched controls are constant rates *below* the native rate. Constants frozen from these: 0.24, 0.49, 0.85 (canonical) and 0.07, 0.20, 0.46 (open).
  On the same 96 seeds the constant arms gave per-action volumes within 0.6% to 5.1% of the surplus-driven arms (`val.json.xz`).
* **Exploratory observations at 96 dev seeds** (survival at t = 300, surplus-driven against volume-matched constant at equal volume; not a registered measure here):
  canonical S = 1.2: 51 against 35 (K = 0.3), 63 against 47 (K = 1), 67 against 56 (K = 3); open S = 1.0: 61 against 60, 77 against 57, 81 against 86.
  So the allocation of mutation to hosts with surplus energy may matter at equal volume; MUT-1 registers births, meltdowns and novelty for this contrast, not survival.
* **Dev3, 12 seeds, descriptive** (post-founding births per world, share reaching the window, novelty per birth in (25, 50], meltdowns per birth):
  canonical S = 1.2: K = 0: 42, 0.25, 1.53, 0.000; K = 0.3: 105, 0.83, 6.50, 0.117; K = 1: 150, 0.83, 6.51, 0.252; K = 3: 213, 1.00, 7.35, 0.239; native: 192, 0.92, 7.39, 0.256.
  Open S = 1.0: K = 0: 65, 0.75, 4.78, 0.000; K = 1: 110, 0.92, 7.28, 0.072; K = 3: 172, 0.92, 9.07, 0.052; native: 189, 1.00, 7.87, 0.114.
  The direction of the dose claims (A, B, E) was therefore visible; the volume-matched contrasts (C, D, F) were not distinguished from zero at 12 seeds.

## Decisions fixed by the development runs

Window (25, 50] on post-founding births; the constants above; 128 seeds per cell; the matching and reach guards in `REGISTRATION.md`.

# Topology pilot (v5, larger) — fixed size and gate

Sealed before any run of this pilot. Extends `REGISTRATION.md` (sealed at `6b98b023`). Nothing in the v5 registration changes; this document only sets the size and gate for a larger topology pilot.

## Question

Does the Numogram's topology add novel viable amalgamations over a shuffled topology? The confirmatory hypothesis H2 (C1 − C5 > 0) depends on this. The 20-seed v5 pilot could not resolve it (G-B failed).

## Size (fixed here)

Sizing used the spread of the per-seed contrast C1 − C5 in the v5 pilot (seeds 8142–8161): mean −20, SD 76.9 per 10⁵ steps, n = 20. This is the only use of that pilot's data, and it is for sizing alone.

Target: 95% CI half-width ≤ 20 per 10⁵ steps. Required n ≥ 57 under that SD (`n ≥ (1.96·SD/20)²`).

**Fixed size: n = 60 seeds.** Rounded up from 57 to absorb uncertainty in the SD estimate from 20 seeds.

## Seeds (fixed here)

**8270–8329** (60 contiguous seeds). Outside every consumed range (consumed list in `experiments/ndax1/preflight/SEED_ALLOCATION_NOTE.md` and v1–v5 records), and disjoint from the confirmatory 8200–8249 and the reserve 8250–8269. The seeds 8162–8199 were not used because the contiguous 60-seed block from 8162 would overlap the confirmatory range.

This is a new allocation beyond the operator's decision 6, recorded here.

## Conditions

Full v5 model, unchanged: all seven cells (C1 to C6, D1) are run per seed, so the topology pilot is also a full pilot.

## Gate (fixed here, unchanged from the amended gates)

**G-B (topology detectable).** Paired bootstrap 95% CI of C1 − C5 on novel viable per 10⁵ steps, over the 60 seeds, **excludes 0, in either direction.**

## Decisions fixed by the outcome

- **G-B passes, with the CI above 0:** the Numogram's topology adds novel viable amalgamations over a shuffled topology at this precision. H2 is licensed for the confirmatory run.
- **G-B passes, with the CI below 0:** the shuffled topology does better. H2 is reversed. Reported as reversed. H2 is not licensed as a support claim, but the confirmatory run may proceed on H0 and H1 only if the operator decides so.
- **G-B fails (CI includes 0):** the topology effect is smaller than about ±20 per 10⁵ steps at this size. H2 is reported as **not resolvable at this precision**, not as a null. The confirmatory run's H2 is then reported as not resolvable.

No decision here is open to revision after the run. The gate is G-B exactly as amended.

## Disclosure

- The size was computed from the v5 pilot's data, with the seeds of that pilot excluded from this one. Nothing in this pilot was seen before sizing.
- The seed block 8270–8329 sits outside the operator's allocation. It is recorded here because the 60-seed size cannot fit in 8162–8199 without touching the confirmatory range.

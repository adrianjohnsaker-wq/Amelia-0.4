# Pilot 5100–5119 — run summary (sealed 1c main, unmodified)

Source: `ndax1c.py` main at `8debbeb7bb12d3f28e313c0cdc9cfcd2c37af95c`, `--seed-start 5100 --seed-end 5120`, 4 workers. 400 rows = 20 seeds × 20 cells. Output: `runs.jsonl`.

**Label.** Unregistered 1c replication on seeds 5100–5119, not the Stage 2b recovery pilot. Seeds 5100–5119 are consumed. See `README.md`.

**Composition (verified).** 400 rows, 20 distinct cells. All `viab_level = moderate` and `depth_cap = uncapped`: off, deficit and random at α = 0 across three cores (9); active at α ∈ {1, 2, 4} across three cores (9); and active α = 2 with θ = 0.5 and θ = 1.5 on the true core (2). No strict or lax viability arm is present, so the narrow yield band is expected.

**Configuration caveat.** No registration for seeds 5100–5119 exists in the repository. This run uses the sealed 1c main's default cells (uncapped, moderate viability). It is a raw run with no pre-registered analysis. Nothing here is a confirmatory or decision-grade result.

| Cell | n | Pooled yield (ia / accepts) |
|---|---|---|
| `active|a1|th1|ablated` | 20 | 0.1010 |
| `active|a1|th1|shuffled` | 20 | 0.1013 |
| `active|a1|th1|true` | 20 | 0.1001 |
| `active|a2|th0.5|true` | 20 | 0.1014 |
| `active|a2|th1.5|true` | 20 | 0.1015 |
| `active|a2|th1|ablated` | 20 | 0.1008 |
| `active|a2|th1|shuffled` | 20 | 0.1005 |
| `active|a2|th1|true` | 20 | 0.1008 |
| `active|a4|th1|ablated` | 20 | 0.1007 |
| `active|a4|th1|shuffled` | 20 | 0.1002 |
| `active|a4|th1|true` | 20 | 0.1010 |
| `deficit|a0|th1|ablated` | 20 | 0.0992 |
| `deficit|a0|th1|shuffled` | 20 | 0.0992 |
| `deficit|a0|th1|true` | 20 | 0.0992 |
| `off|a0|th1|ablated` | 20 | 0.0999 |
| `off|a0|th1|shuffled` | 20 | 0.0999 |
| `off|a0|th1|true` | 20 | 0.0999 |
| `random|a0|th1|ablated` | 20 | 0.0999 |
| `random|a0|th1|shuffled` | 20 | 0.0999 |
| `random|a0|th1|true` | 20 | 0.0999 |

Sanity check (not a claim): the true-core, active α = 2, θ = 1 cell pools to 0.1008, inside the registered 1c true-core interval [0.0921, 0.1062]. The pooled-yield estimate is from a different seed set, so this is only a plausibility check.

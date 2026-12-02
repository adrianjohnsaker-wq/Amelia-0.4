# Seed allocation — consumed ranges and proposed amendment

Status: a note, not a sealed amendment. The seal's seed allocation document is not in this repository, so the amendment below is proposed for the operator to adopt or reject.

## Consumed ranges (from the sealed records in `origin/ccr-9657afc8-pvj8qj` and this branch)

| Range | Used for |
|---|---|
| 2000–2049 | 1b (per the 1c registration's "shared" reference) |
| 3000–3004 | Pre-flight A (anchor) and Pre-flight B (seed 3000) |
| 3000–3049 | 1c confirmatory (never reused) |
| 3900–3903 | 1c calibration pilot |
| 4000–4019 | 2a pilot |
| 5000–5079 | 2a extension |
| 5100–5119 | **Unregistered 1c replication, run on `8debbeb7`. Consumed.** |
| 6000–6019 | **2b pilot** (`stage2b_pilot_6000-6019.jsonl`, `RULES_2b_pilot.md`) |
| 7000–7019 | 2b calibration |

## Conflict to resolve before the 2b pilot

The operator plan keeps the confirmatory range at **6000–6049**. The repository records that **6000–6019 was used by the 2b pilot**, and `RULES_2b_pilot.md` says confirmatory seeds must be fresh. So 6000–6049 cannot stay unchanged. The confirmatory range must be redefined, and 6000–6019 must be excluded.

## Proposed amendment (for adoption)

- Reason: pilot range 5100–5119 consumed by an unregistered 1c replication run on `8debbeb7`. The pilot is reallocated to fresh seeds.
- Pilot: 5100–5119 → **5200–5219**.
- Extension: 5120–5139 → **5220–5239**.
- Confirmatory: 6000–6049 → **not 6000–6019**. Proposed: **6020–6069**, to be confirmed.

No 2b pilot has been run on any of these ranges. The 2b pilot itself is not sealed (see the calibration outcome, Option 3).

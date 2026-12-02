# Confirmatory run — v5, seeds 8200–8249 (n = 50)

Licence: `AMENDMENT_2.md` (sealed at `b9a542ba`). Analysis: `analyze_confirm_v5.py`, output `analysis_confirmatory.txt`. Data: `confirmatory_8200-8249.jsonl`.

## Hypotheses (licensed; Holm across H0 and H1)

| ID | Contrast | Mean per 10⁵ steps | 95% CI | p (Holm) | Verdict |
|---|---|---|---|---|---|
| H0 | flow alone: novel viable | 78.7 | [68.2, 89.6] | 0.0002 | **supported** |
| H1 | C1 − C2 (processing effect) | +181.5 | [160.8, 201.9] | 0.0002 | **supported** |

## Descriptive (not tested)

| Cell | Novel viable / 10⁵ | Events / 10⁵ | Viable / event | Distinct outputs |
|---|---|---|---|---|
| C1 Full (Numogram) | 260.2 | 65 051 | 0.538 | 288 |
| C2 Flow alone | 78.7 | 65 051 | 0.546 | 484 |
| C3 Numogram alone | 0 | 0 | n/a | 0 |
| C4 Both off | 0 | 0 | n/a | 0 |
| C5 Flow + shuffled topology | 280.1 | 65 051 | 0.438 | 281 |
| C6 Flow + random processing | 248.8 | 65 051 | 0.582 | 240 |
| D1 Flow + Numogram, learning frozen | 277.8 | 65 051 | 0.552 | 288 |

## What this supports

- **Desire is a productive flow.** It produces about 65 000 connection events per 10⁵ steps. Flow alone yields novel viable amalgamations (H0).
- **Processing across the processes tested adds novel viable amalgamations to the flow** (H1): processed conditions give 249–280 against 79 for flow alone.
- Processing reduces the number of distinct outputs (288 vs 484 for flow alone) and raises novel viable output. The novelty is in new combinations, not in variety.

## What this does not support

- **The Numogram's specific topology.** The shuffled topology (C5, 280) and frozen-learning Numogram (D1, 278) do as well or better than the live Numogram (C1, 260), and random processing (C6, 249) is close. H2 and H3 are not tested under this licence, and the descriptives do not favour the Numogram's structure. The claim is "processing in general", not "the Numogram specifically".
- **Viability:** processed and flow-alone outputs are viable at similar rates (0.54 vs 0.55), so the viability criterion does not separate them. H1 is the novelty gain at comparable viability.

## Post-confirmatory analysis (descriptive; computed after the run; not hypothesis tests)

Paired seed bootstrap, 10 000 resamples, on the same 50 seeds (8200–8249). Recorded here as post-hoc, not as part of the sealed confirmatory set.

| Contrast (novel viable per 10⁵ steps) | Mean | 95% CI |
|---|---|---|
| C1 − C5 (Numogram − shuffled topology) | −19.9 | [−47.7, +7.6] |
| C1 − C6 (Numogram − random processing) | +11.4 | [−15.1, +38.2] |
| C1 − D1 (live learning − frozen learning) | −17.6 | [−33.8, −2.6] |
| C5 − C6 (shuffled − random) | +31.3 | [+3.7, +58.7] |
| C1 − C2 (processing effect, for reference) | +181.5 | [+160.5, +202.3] |

Distinct outputs per run: C1 288, C2 484, C5 280, C6 240, D1 288.

### Reading

- The processing effect over flow alone is large and positive.
- The Numogram's specific topology adds nothing measurable over a shuffled topology of the same 29 gates, or over random processing.
- Live learning slightly reduces novel viable output relative to frozen learning.
- The Numogram's routing gives a bounded repertoire (288 distinct outputs against 484 for flow alone). That bound comes from a sparse fixed gate set, and a shuffled set of the same size produces the same bound (280).
- The shuffled topology beats random routing by 31, a small but significant difference, so the structure of the gate set matters more than the particular Numogram layout.

### What this changes

The claim the confirmatory run supports is "processing through a sparse fixed gate set adds novel viable amalgamations to desire's flow." It does not support "the Numogram's specific topology or learning produces them."

# NAME-1 (registration draft, 1 December 2026): does a name act back beyond the route it writes?

**Status:** draft for the operator's approval. Not registered, not sealed, not run. NAME-1 had no design until now: the 26 November design left it as a second stage after METHOD-1. The operator approved NAME-1 on WORLD-1's data on 1 December; this is that design. It runs only after METHOD-1's cast function and checks (`METHOD1_DRAFT_01DEC.md`).

## The three lines (CLAUDE.md rule 1)

- **What it adds if it works:** a name, read as text by her own linguistic reduction, acts on her beyond the span its route writes. The name is more than a label for the route.
- **What a null would mean:** the name adds nothing beyond its span and its letters. The same route under another name with the same reduction zone does the same, so a name is a dose like any other. Below the minimum detectable difference, the result is "not established", not "absent".
- **Compute:** four new arms on 12 copies (48 replays of ten days), on the headlines where METHOD-1's M arm writes a span: about an hour on six jobs. It starts after METHOD-1's short run (rule 5), when the Actions pool is free (rule 12).

## Dependency

The route is METHOD-1's M arm: the same casts, spans, copies and starts. A name arm writes only on a headline whose M cast terminates; on the others, no arm writes anything. If METHOD-1 is void, NAME-1 is void.

## What her reduction reads (checked against the code)

Her linguistic reduction (`src/outside/LinguisticReduction.ts`, Orange line; cipher A1Z26) normalises the text to letters, sums each word's letter values, reduces each sum to a zone (0 stays 0; otherwise ((n − 1) mod 9) + 1), and appends the zone of the total. For the 45 names in `experiments/pf1/pandemonium-45.json` (serials 0 to 44, all present, each once), two facts follow:

1. **The reduction gives one zone per name.** For a one-word name the route is [z, z]: the word's zone and the total's zone coincide. LURGO sums to 73, zone 1, route [1, 1]. DUODDOD sums to 67, zone 4, route [4, 4]. MUR MUR has two words and reduces to [7, 7, 5].
2. **So the channel must keep order.** The name channel proposed here is each letter's zone, in order: LURGO → 3 3 9 7 6; DUODDOD → 4 3 6 4 4 6 4; MUR MUR → 4 3 9 4 3 9. Shuffling letters keeps the sum and changes this sequence, which is what makes an order control possible.

Names per reduction zone (the total's zone): 1: 7 · 2: 10 · 3: 6 · 4: 3 · 5: 3 · 6: 4 · 7: 4 · 8: 6 · 9: 2. Every zone has at least two names, so a same-zone control exists for every entity. Zone 9 holds only KUTTADID and TCHAKKI.

## Arms (per copy, on METHOD-1's headlines)

| Arm | Written after the span | Role |
|---|---|---|
| R | nothing: METHOD-1's M arm, the reference | the route alone |
| RL | the entity's name, letter zones in order | the name channel |
| RX | another name with the same reduction zone, letter zones in order (seeded draw) | the same route under another name: letters beyond the reduction |
| RSh | the entity's name with its letters shuffled (seeded) | order within the name |
| L | the entity's name, letter zones, no route | the name alone |

The name's zones are written as consecutive crossings, with the same inscriber and rule as METHOD-1's D arm (κ = 0.4, half-life one day, unchanged).

## Contrasts and thresholds (stated before the run)

- **Primary:** RL − RX on M2, the name's letters beyond the reduction zone. One value per copy, 12 copies, exact sign-flip, two-sided. Holm across the primary and the secondary contrasts at α = 0.05.
- **Secondary, on M2:** RL − R (N: the name channel beyond the route); RL − RSh (letter order); L against R (the name alone). M1′, M4 and M3 each run as their own family.
- An exact sign-flip over 12 copies can reach p = 1/4096 (about 0.0002). The power therefore rests on the calibration and the effect size, not on the count.

## Codes (proposed)

- **N** (not derivable from the route): RL differs from R.
- **U** (the letters predict): the letter zones of the name predict the crossings she makes in the 120 steps after the write, more in RL than in RX.
- **P** (persistence): the shift survives a silent day beyond the written dose's decay.
- **S0** and **Z** are inherited from METHOD-1: the stream's order check and the replay regression.

## Detectability and checks

- A calibration before the run, as in METHOD-1, on the same planted-shift design, for the primary contrast.
- The name function, tested on LURGO (3 3 9 7 6), DUODDOD (4 3 6 4 4 6 4), MUR MUR (4 3 9 4 3 9), and on a seeded shuffle of each, which must keep the sum and so the reduction zone. RX and RSh are checked for the shared zone before any run.
- A short run: two copies, three days, all four new arms, structure only, reviewed before the twelve copies (rule 5).

## Decisions for the operator

1. **The name channel.** Letter zones in order (recommended). The reduction gives one zone per one-word name, so a channel of route zones would make RX identical to RL for those names and the test degenerate. The route zones carry information only for multi-word names.
2. **The control name (RX).** A seeded draw among the other names with the same reduction zone (recommended; every zone has at least two names). The alternative, a random other name, changes the zone as well.
3. **The codebook cap for the name channel.** The name is built catalogue text, not the stream. My proposal is I2. The cap is the operator's to set against the codebook before sealing.

## Status (1 December)

- **Reviewed by the operator on 1 December:** progress satisfactory; continue at the current defaults.
- **Built and tested (not registered):** `experiments/name1/name_channel.mjs` (her letter zones and reduction, the route, the same-zone control, the shuffled letters); tests pass, including the zone counts of the 45 names and a same-zone control for every name.
- **Defaults in use:** decision 1 (letter zones in order) and decision 2 (a same-zone control name).
- **Open:** decision 3, the codebook cap (I2 proposed); the operator sets it before sealing. The registration waits on METHOD-1's alignment (decision A).

## What it does not claim

The names are catalogue names from the CCRU Pandemonium Matrix, and the letter zones are her cipher's. The channel is a built source. Nothing here says the names mean anything outside the simulation, and every code reads "built name", never an Outside.

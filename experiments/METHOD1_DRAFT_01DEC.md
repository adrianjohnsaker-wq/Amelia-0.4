# METHOD-1 (registration draft, 1 December 2026): a cast from the real stream, written into her as a route

**Status:** draft for the operator's approval. Not registered, not sealed, not run. It keeps the design of 26 November (`DESIGN.md`, Orange line, commit a2a3a91ac) and changes three things: the source is WORLD-1's stream (the operator's instruction of 1 December); the Subdecadence rules are the approved text; and the cast is a function over the stream's values, not over a pack (see Build).

## The three lines (CLAUDE.md rule 1)

- **What it adds if it works:** a grammar of the CCRU texts, Subdecadence with its pairs of nine (her syzygies), acting on a source that is not her, changes her restoration, memory and transitions through the stream's content, not only through the dose of a write.
- **What a null would mean:** a route cast from the real stream does what a route cast from the same values in shuffled order (MS), or from a pseudo-random window (MP), does. Then the grammar adds nothing the stream's content adds, and a name-route is a dose like any other. Below the minimum detectable difference (see Detectability), the result is "not established", not "absent".
- **Compute:** 72 new replays (six arms on 12 copies, ten days each), plus 24 replays of U and I for the instrument check, 96 in all: about two hours on six jobs at 7 to 10 minutes each (max-parallel 6, within rule 11), started when the Actions pool is free (rule 12). A two-copy short run of all six new arms over three days comes first (rule 5), reviewed for structure only.

## What changes from the 26 November design

1. **Source: WORLD-1's stream.** `experiments/fep-inversion/world1/world_pre.json` (file SHA-256 `cca9da7ddfcc12a0cd72324185390bd95d86f680103c7dfed4ff2a91fd2fcb03`): 16,511 readings, 4 to 13 November 2026, encoded R60 by WE-1's `encode.py` (values 1 to 9; `WORLD_PROVENANCE.json`). Arrival order is unchanged.
2. **Disclosed reuse.** WORLD-1's 30 windows (seeds 11001 to 11030, each 6,000 readings starting at (s − 11001) × 350) cover readings 0 to 16,149. METHOD-1 reads readings WORLD-1 has already used, so the design's rule "no datum used twice" does not hold here and is not claimed. The stream's order is already measured: lag-1 mutual information 0.249 against a shuffle maximum of 0.003, mostly persistence (WORLD-1 `REGISTRATION.md`). MS and MP are the controls for that order.
3. **Alignment to headlines is open** (decision A). The design casts one game per headline "from the 45 stream data that precede the headline's time". `world_pre.json` holds no time per reading, only its first and last. The per-reading times are in the `world-live` batches (commit 3c1febc), which are not in this clone.

## The cast (fixed here)

- **Cards:** the 45 stream values preceding the headline, in arrival order. Values repeat; there are no zeros.
- **Aeons:** ten consecutive values. The first five are the cross (Set One), in the repository's order: top, left, right, centre, bottom. The next five are the hand (Set Two), revealed in order. Forty-five values give four whole aeons; the last five are unused.
- **Pairing:** each revealed hand value pairs with the first free cross value that sums to nine with it: 1–8, 2–7, 3–6, 4–5. The pair 0–9 cannot occur.
- **Scoring:** a pair scores the absolute difference of its two values. Each unpaired cross value costs its face value. Unpaired hand values cost nothing.
- **Accumulation:** aeon score = pair total − unpaired cross total. The game continues while the cumulative total is positive and ends at zero or less (`NINE_SUM_CUMULATIVE_UNTIL_NONPOSITIVE`, confirmed on 25 November).
- **Terminal:** the absolute value of the cumulative total is the Mesh serial (0 to 44). `experiments/pf1/pandemonium-45.json` gives the entity: name and span. Serial 0 is **Lurgo** (key 0-1, Mesh-00, zones 0 and 1), so a zero score is Lurgo.
- **No terminal writes nothing:** the window runs out with the total still positive, or the terminal's absolute value exceeds 44 (only a first aeon of five nines reaches −45, and the stream can supply one).

## Build (checked 1 December)

- The Subdecadence module (`src/outside/Subdecadence.ts`, Orange line) is the same file in all ten local worktrees (md5 `8a18faa4…`). I read it against the rules above. It matches: Q = 0, A = 1 to 9; pairs summing to nine; absolute-difference scores; unpaired cross values subtract; the loop ends when the cumulative total is non-positive; zero maps to serial 0, Lurgo; an exhausted deck with a positive total gives `DECK_EXHAUSTED_POSITIVE`.
- **Gap 1.** `meshForScore` throws for an absolute value above 44. In the 40-card pack that cannot happen, because the largest cross sums to 44. With stream values it can (five nines give −45). The METHOD-1 cast returns "no terminal" for these, as the design says. The pack module is not changed.
- **Gap 2.** The pack deal (a receipt-shuffled 40-card pack) is not the stream deal. METHOD-1 needs a new function that deals the window's values. It is built and tested before any run, by exact match with hand-computed terminals on fixed windows: a Lurgo terminal, a −45 first aeon, a window that ends with a positive total, and a cross value that pairs with a hand value.

## Arms (per copy, on INSCRIPTION-2's frozen weeks and seeds)

| Arm | What is written in | Role |
|---|---|---|
| U (existing) | nothing | twin |
| I (existing) | her own reading of the headline | mirror (I1) |
| M | the span of the cast from the stream window | the study |
| MS | the span of a cast from the same window with its values shuffled | content control: same values, no order |
| MP | the span of a cast from a pseudo-random window of the same length | a built source: does the real stream matter |
| MM | the span of a cast from her own reading's values (the headline's crossing counts, in order) | the grammar on her own reading (mirror, I1) |
| MY | the same from another state's reading | sibling (I2) |
| D | the stream window's own reading: consecutive values as crossings, no grammar | the grammar's increment is M − D |

U and I are INSCRIPTION-2's own records, replayed on the same starts for the instrument check. The six new arms take INSCRIPTION-2's start records, so they do not wait for the INSCRIPTION-3 start saves.

Each arm writes only the span of its own cast; a cast with no terminal writes nothing in that arm. The span a–b enters her as one crossing each way, zones a and b, held as a pair if it is a syzygy: INSCRIPTION-2's inscriber, κ = 0.4, half-life one day, unchanged.

## What is read

INSCRIPTION-2's measures, unchanged: M2 (steps to regain her pattern), M1′ (memory without input), M4 (the rewrite), M3 (block joins), and the shared transition read-out. Reported, never gating: the Warp share as a dose, how often a cast terminates, which entities occur, and the written dose per arm.

## Contrasts and thresholds (each stated before the run)

- **Primary measure:** M2. Contrasts: C1 = M − MS (content); C2 = M − MP (the real stream against a built source); C3 = M − D (the grammar's increment); C4 = M − MM (the grammar on her own reading).
- **Test:** one value per copy (the copy's mean over headlines), 12 copies, exact sign-flip over 2¹² patterns, two-sided. Holm across C1 to C4 at α = 0.05. M1′, M4 and M3 each run as their own Holm family over the same four contrasts.
- **No other threshold is a gate.** The α and the Holm families are the registration's own; the calibration (Detectability) gives the minimum detectable difference.

## Codes and checks (codebook; cap I5, never I4: the stream does not answer her)

- **S0** (first): on each stream window, lag-1 order against 20 shuffles, as WORLD-1's standing rule (14 November). A window that fails voids the study.
- **Z** (instrument check): the replays of U and I reproduce INSCRIPTION-2's recorded measures to the recorded digits; the harness is deterministic. Any mismatch voids.
- **N** (not derivable from her): M differs from MM and from MY on M2, Holm across the two.
- **U** (the span predicts): the written span predicts the spans she crosses in the 120 steps after the write, more in M than in MS and MP.
- **P** (persistence): the shift survives a silent day beyond the written dose's decay.

## Validity (void, not null)

S0 and Z pass; the stream has no silent stage; every write traces to a cast span; INSCRIPTION-2's checks hold (the block stays shut, her 29 gates are present, the fidelity audit passes). The written dose is reported; whether it is also a condition is decision B.

## Detectability

Before the first replay, a calibration plants shifts of known size in M2 values drawn from INSCRIPTION-2's recorded U and I replays, over 10,000 seeded draws. It fixes the minimum detectable difference for C1, with the type I error at most 5.5% (the WHEELER-2 standard). The figure is stated before the run.

## Instrument checks before any measure is trusted

- The cast function: exact match with hand-computed terminals on fixed windows (Build).
- The writer: a synthetic span gives the expected crossings in the inscriber.
- Z (above), and the short run of all six new arms on two copies over three days, reviewed for structure before the twelve copies (rule 5).

## Codebook registration (eight items)

1. **Source:** the real stream (WORLD-1's encoded readings), cap I5. The entity names and the Mesh are built catalogue values and are read as such.
2. **Highest code:** I5 at most, reached only if S0, Z and the controls C1 and C2 pass; otherwise a lower code, stated in the result.
3. **Validity:** S0, then Z.
4. **Controls:** MS, MP, MM, MY, D.
5. **Response:** M2 (primary), M1′, M4, M3, and the transition read-out.
6. **Detectability:** the calibration, stated before the first replay.
7. **Thresholds:** Holm at α = 0.05 across C1 to C4 and within each secondary family; no other gate.
8. **Charter check:** a question about her response to a grammar's route. It makes no claim about the Outside.

## Decisions for the operator (the registration waits on A)

- **A. Alignment (blocks sealing).** (i) Read the per-reading times from the `world-live` batches (commit 3c1febc) and align each headline to the 45 readings that precede its time, as designed. Those batches are not in this clone, and the branch may sit in the blocked Orange repository. Or (ii) align headline k to a fixed block of 45 readings. That drops the "precedes the headline's time" property and must be registered as a change. **Recommendation:** (i) if the batches can be read; otherwise (ii), registered as a change.
- **B. The dose check.** The 26 November design lists equal written dose across arms, within a stated tolerance, as a validity condition. Order alone changes how many casts terminate (MS and MP), so a tolerance could void the content control by construction. **Recommendation:** report the dose and test it as a secondary contrast, with no dose gate.
- **C. The cards. Decided by the operator on 1 December: the stream's values.** A receipt-shuffled pack would test random name-routes, not the stream.

## Status (1 December)

- **Built and tested (not registered):** the stream deal, `experiments/method1/cast_stream.mjs` (seven hand-computed windows and the input check pass); the serial-to-entity lookup, `experiments/method1/entity.mjs`, on a copy of the Pandemonium matrix pinned by sha256 (`741cf541…`); the zero-terminal window links to Lurgo.
- **Decided:** C, the cards, is the stream's values.
- **Open:** A, the alignment (per-reading times are not in this repository; the batches are in the blocked Orange repository, and the registration waits on this); B, the dose check (report-only recommended).

## What it does not claim

A code above I2 would say that a grammar acting on a source that is not her informs her. It would not say the stream, the entity names or the Mesh mean anything outside the simulation. Every code reads "real stream", never an Outside. NAME-1 depends on this study's casts (see `NAME1_DRAFT_01DEC.md`).

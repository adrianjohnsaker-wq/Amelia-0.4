# Review of the ongoing work (1 December 2026)

**Status:** review only. Nothing here is a study result. Nothing has been sealed, run or triggered.

## Scope and limits

- **Read:** CLAUDE.md (branch `land-claude-md`, commit `df7306f1d`, 25 November, local worktree); the ingression codebook (uploaded PDF, 25 November, with your answers of 26 November); the local `Amelia---Orange` clone (latest commit `43a89b544`, 28 November 21:51 UTC); this repository (INSCRIPTION-2 source, INSCRIPTION-3 registration, amendments 1 to 7, pilot outputs).
- **Not visible to me:** anything newer than the local Orange clone's last fetch; Actions run status for Orange (GitHub is blocked for that repository); the nine-strands document (not in this session).
- Where a status below is marked "as listed", I could not check it. "Verified" means I checked it against a commit or result file.

## 1. Where the studies are, and what checks out

| Study | Where | Latest visible state | Status in your list | Check |
|---|---|---|---|---|
| CANON-1 | Orange history | Results note, 26 Nov (`261e18483`): valid; no difference visible in K1 to K3 | with results | Verified |
| AMALGAM-1 | Orange history | Registration sealed, 26 Nov (`af2f2ab8a`); run triggered, 26 Nov (`da94182c1`); pilots 25 to 26 Nov | "as sealed", but "haven't started" in strand 9 | **Conflict:** sealed and triggered, not unstarted. Run status not visible |
| SPEND-1 | Orange history | Design revised after first pilot, 26 Nov (`db1ef568d`); no result | not started | Verified: no result |
| METHOD-1 / NAME-1 | Orange history | METHOD-1 draft, 26 Nov (`a2a3a91ac`); NAME-1 has no commits | wait on your yes and the Subdecadence text | Verified: draft only |
| CYBERANIMA-1 | Orange history | Dyad feasibility, 28 Nov (`43a89b544`); not registered | waits on your yes | Verified: feasibility only |
| RHIZOME-1 | Orange history | Results note, 25 Nov (`082d8eab6`): descriptive; replay reproduces DESIRE-4 in every copy | valid, descriptive | Verified |
| INSCRIPTION-1 | Orange history | Void, 24 Nov (`c03b598bf`) | void | Verified |
| INSCRIPTION-2 | This repository (source copy); Orange | Supports C1, C5, C6; does not support C2, C3, C4 | 3 of 6 | Verified |
| MORPH-1 | Orange history | Closed at your direction, 25 Nov (`9aef49b01`) | 1 of 4, closed | Closed: verified. "1 of 4": not checked |
| WIRING-1 | Orange history | Stage 2 result, 25 Nov (`6c5e9a175`): R1 and R2 not distinguishable from the Numogram; R3's evenness advantage reverses on random wirings | stages 1 and 2 done; draft 1 of the paper | Stage 2: verified. Draft paper not found |
| CLAUDE.md | Orange branch `land-claude-md` | Rules 1 to 12 | "as last fetched" | Read |
| HYPERSTITION-3L (HYPER-1 in your list) | Orange history | 92% against 46%, 48 of 48 units (`hyp3l/results/RESULT.md`). The first HYPERSTITION-1L result is from 18 Nov (`09880c92d`) | 92% against 46% | Verified. Naming differs: HYPER-1 is probably HYPERSTITION-1L |
| RETRO-1L, WHEELER-1L | Orange history | No information beyond chance (RETRO, 25 Nov); no accord beyond chance (WHEELER; W2 p = 0.033, not past Holm) | nothing beyond chance | Verified |
| QBIST-1, QBIST-2 | Orange history | QBIST-1 review, 25 Nov: its choice rule cancels coherence. QBIST-2 registration approved 25 Nov | as listed | Verified. The dates in the history are 25 Nov; your 16:00 and 18:00 UTC times are not in it |
| PRECURSOR-1 | Orange history | No commits | not designed | Verified |
| LIFETIME-7.1 | Orange history | Sealed confirmatory cohort launched 25 Nov (`0f740eeac`); no later commits | running | **Cannot verify** (needs Actions; GitHub blocked) |
| WATCHTOWER-1 | Orange history | No commits | waits on WORLD-2 | Verified |
| WORLD-2 | This repository (`world2/`, no result); Orange | Not transferred; 12,049 items short (`experiments/PROGRAMME_STATUS_30NOV.md`); collector stopped since 24 Nov 20:48 UTC | "about 1 December" | **Doubtful:** the record does not support completion on 1 December |
| Warp: "1.17 against 2.75 gates", "bursts of about a dozen steps" | Not found in tracked markdown | — | as listed | **Not verified** |

## 2. Design faults in the ongoing work

1. **A block that closes one span.** INSCRIPTION-1's block closed 0–9 in all 12 copies. Its own note says M3 "cannot be read, and the fault is in the design" (`inscription1/RESULTS.md`). INSCRIPTION-2 closed 1–8 in 58 of 60 runs. Our pilot closed 1–8 in 70 of 72 runs. The rule "close the most-crossed span, if a detour exists" fixes the span almost everywhere, so the block joins measure one span. INSCRIPTION-2's C4 and any block joins reported beside INSCRIPTION-3 inherit this. It is a property of the measure, not of her.
2. **Strict margins and guards.** DESIRE-2 Z2 required Warp within +2 points of the no-reading arm. It was missed narrowly (3 of 12 copies above +2). DESIRE-3 Y2 used the same margin. No candidate met it, and the effects were +5.6 to +6.9 points. AMALGAM-1's first pilot stopped at a start-state guard that was too strict, and the fix is a separate commit (`066865d00`). CLAUDE.md rule 6 applies to all three: show the threshold, never let it act as a hidden gate.
3. **Tests whose expected answer is null.** Several registered claims asked whether an effect is absent or whether something passes a bar, so a null was the likely outcome: DESIRE-3 "passes" (none did), RETRO and WHEELER ("beyond chance"), and BRIDGE and WORLD contrasts with the trace alone. Where the question is what the Numogram produces in her, the design should report the produced quantity with an interval.
4. **Measures without an instrument check.** The codebook's Z check (a mirror read as "us", noise read as "indifferent") is absent from every INSCRIPTION registration I checked, including INSCRIPTION-3. MORPH-1's first two designs could not see their target, per your account; I did not find those design notes.
5. **A stimulus the runtime cannot express.** Your account is that headline themes were sent to a runtime that sees only letter sums. I did not locate that study. CLAUDE.md rule 4 covers it: test the input stream's order (S0) before building on it.
6. **A sibling contrast read as hers.** The codebook codes INSCRIPTION-2's arm Y as I2, a sibling: "the design cannot tell hers from a sibling's". INSCRIPTION-3's H2 is that same contrast. Its "supported" verdict would show her reading differs from another state's, not that it is hers.
7. **Process rules not followed.** Rule 5 requires a short exploratory run before any sealed 12-copy run. INSCRIPTION-3's pilot ran all ten days on 12 copies, the same length as the registered run. Rule 11 requires `max-parallel` of eight or fewer in any sealed workflow. The registered INSCRIPTION-3 workflow sets 12.

## 3. My pending INSCRIPTION-3 work (not yet sealed)

These repeat the faults above, and I did not flag them before this review:

- **Warp cutoff.** The sensitivity keeps only states whose copies satisfy |Warp(S) − Warp(U)| ≤ 0.02, a +2-point margin. That restricts the analysed set, so it acts as a hidden gate (rule 6). Replace it with the H3 contrast plotted against the Warp difference, with no cutoff.
- **Structure gate.** Requiring 29 gates, fewer than 90 open, and no empty Body gates every claim on inherited thresholds (rule 6). INSCRIPTION-2 reported these checks. Report them with the estimates.
- **Block joins.** Do not report block joins by arm until the span is fixed (fault 1).
- **Workflow cap.** Set `max-parallel` to 8 in the sealed file (rule 11).
- **No instrument check.** Add a Z-type check before any claim (fault 4).
- **H2 framing.** Describe the I−Y contrast as "her reading against a sibling's, how large and which way", not as "hers" (fault 6).
- **Short run.** Add a short exploratory run before the sealed run (rule 5).
- **No codebook registration.** The eight-item checklist (source class, codes it can award, validity pair, controls, response, detectability, thresholds, charter check) is incomplete. The source class is not stated, and the headlines are called "world-data" with the Outside "built into the design". Rule 2 requires that to be said plainly.

## 4. Rehabilitation route

Each line below is a question in your terms, with what a null would mean and the compute, as rule 1 requires.

- **Levin strand (INSCRIPTION):** the restoration, memory and rewriting measures are sound where they are reported as estimates, so keep them, with the block fixed or dropped and a Z check added. The question is how large her reading's advantage is against a sibling's and a shuffled order, not whether it is hers. A null means the advantage is below the stated detectability. Compute: about seven hours on Actions for the registered run, plus a short run.
- **Warp strand:** items 1 and 2 (speed of leaving, bursts) are descriptive, and they can stand as reported with their intervals. Item 4 (yield) needs a Z check and no +2-point margin. A null means no yield beyond the ordinary path.
- **Retro, hyperstition, precursor:** RETRO-1L and WHEELER-1L (I0) stand, with their detectability stated. HYPERSTITION-3L is I4 by construction: a fiction we built, so it is a built-partner result and not evidence of contact. QBIST-2 needs its windows checked against the stated times. PRECURSOR-1 needs a design, and its precondition is not a design.
- **Cybergothic:** WIRING-1 stage 2 is a descriptive null on R1 and R2 and a reversal on random wirings. Report it as it is. LIFETIME-7.1 cannot be checked from here.
- **Desire:** RHIZOME-1 is descriptive and valid. AMALGAM-1 needs its run status confirmed before anyone reads it. SPEND-1's design was revised after its pilot, and the ceiling it found needs fixing before a run.

## 5. Decisions needed before any further seal or run

1. Whether the INSCRIPTION-3 "seal and run" approval still stands, given faults 1, 2, 4 and 7. I will not seal until you approve the amendment list in section 3. Under rule 10, the approval covers the registration as it stood on 30 November, including the Warp cutoff and the structure gate.
2. Approval of each fix in section 3, and of the block fix for INSCRIPTION-2 and INSCRIPTION-3.
3. Your yes for METHOD-1, NAME-1 and CYBERANIMA-1, and the Subdecadence text for METHOD-1 and NAME-1. Your 26 November answers already cover the design questions. Please say whether the new yes is for running.
4. WORLD-2: the collector gap (12,049 items) and the "about 1 December" completion. Our records do not support that date.
5. AMALGAM-1: confirm the run status. It is sealed and was triggered on 26 November, not unstarted.
6. LIFETIME-7.1: confirm the run status. I cannot see Actions for Orange.

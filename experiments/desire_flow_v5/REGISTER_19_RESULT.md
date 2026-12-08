# Result: Registration 19 (routed output feeds back into intensity, v7)

Registration: `REGISTER_19_FEEDBACK.md`, sealed at commit `ce37712e`. Fresh seeds 14610–14909 (n = 300, four arms, 1 200 runs). Analyser: `analyze_register19.py`, run unchanged. Output: `analysis_register19.txt`. Joined data: `register19_14610-14909.jsonl`.

## Provenance and departures

- **Runs.** Six 50-seed chunks through the sealed `run19.py`, run in sequence under `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Each chunk is 200 rows (50 seeds × four arms). No chunk was rerun. The container was not restarted.
- **Commits during the run.** Each chunk was committed only after it had 200 rows. The Stop hook asked for untracked files while chunk 1 was still being written; I waited for that chunk to complete before committing it, so no partial file was committed.
- **No registered test was changed.** No seed was excluded.

## Registered verdicts

| Contrast | Mean | 99% interval | Verdict |
|---|---|---|---|
| C1. Events per run, FB − ZERO | +4 043.1 | [+4 020.3, +4 066.4] | DIFFERS (positive) |
| C2. Novel viable per run, FB − ZERO | +1.37 | [−0.45, +3.23] | NOT DISTINGUISHED |
| C3. Novel viable per event, FB − ZERO | −0.000376 | [−0.000499, −0.000254] | DIFFERS (negative) |
| C4. Viable per event, FB − ZERO | +0.00704 | [−0.00291, +0.01709] | NOT DISTINGUISHED |
| C5. Events per run, (FB − ZERO) − (FSHUF − ZSHUF) | −5.81 | [−7.83, −3.83] | DIFFERS (negative) |

## Reading against the registered rules

- **Feedback amplifies desire production (C1): supported.** Events per run rise from about 12 970 to 17 013. The event rate rises from 0.65 to 0.85 of steps. This is the expected direct effect of the intensity term, so it establishes the mechanism only in the model, not as a finding about the Numogram.
- **Creative output in total does not rise (C2): not distinguished.** Novel viable output per run is 24.9 under ZERO and 26.2 under FB, and the interval includes zero.
- **Novelty per event falls (C3): differs, negative.** Novel viable output per event drops from 0.00192 to 0.00154. The extra events mostly repeat earlier tuples. Distinct outputs per run rise only from 140.5 to 143.6.
- **Viability per event (C4): not distinguished.**
- **Arrangement dependence of the event effect (C5): differs, negative, but tiny.** The feedback effect on events is +4 043 on the canonical arrangement and +4 049 on the shuffle. The difference of −5.8 events per run is about 0.14% of the effect. It is statistically separable at this resolution but substantively negligible: the event amplification does not depend on the Numogram's arrangement in any way that matters here.

## Arm summaries

| Arm | Events per run | Event rate | Viable per event | Novel viable per event | Novel viable per run | Distinct per run |
|---|---|---|---|---|---|---|
| ZERO | 12 969.8 | 0.6485 | 0.90258 | 0.00192 | 24.9 | 140.5 |
| FB | 17 013.0 | 0.8506 | 0.90962 | 0.00154 | 26.2 | 143.6 |
| ZSHUF | 12 969.8 | 0.6485 | 0.87734 | 0.00223 | 28.9 | 146.7 |
| FSHUF | 17 018.8 | 0.8509 | 0.89053 | 0.00175 | 29.7 | 152.7 |

With ζ = 0, the event count is identical across topologies (ZERO and ZSHUF both 12 969.8 on average), as expected: events depend only on intensity, and intensity does not depend on routing without feedback.

## Checks and descriptive readings (not tested)

- **Gate steps.** ZERO 38 941 per run, FB 51 070; FSHUF 51 168. Feedback adds about 12 000 gate traversals per run, from the extra events.
- **Jumps.** ZERO 62.1 per run (all 300 runs have at least one), FB 64.2. ZSHUF 1.3 (4 of 300 runs), FSHUF 0.75. Jumps are not affected by feedback in any clear way.
- **Length-1 flows.** ZERO 0.36 per run, FB 0.31, ZSHUF 0.15, FSHUF 0.08.
- **Novel viable per 1 000 steps.** ZERO 1.244, FB 1.312, ZSHUF 1.446, FSHUF 1.486.

## Post hoc (not registered)

The arm summaries, the gate-step and jump counts, and the per-1 000-step rates were computed from the same data after the registered analyser ran. They are descriptive.

## What this means for the mechanism question

Under v7, routed output feeding back into intensity raises desire production, but not the creative output the paper needs. More events increase total novel viable output only slightly (C2 not distinguished), and novelty per event falls (C3). In this model the increase in desire comes with more repetition, not more novelty. The arrangement does not change this (C5 is negligible in size).

This does not establish that the Numogram produces creative connections. The feedback term is a direct amplifier: intensity rises by a term that is proportional to gate traversals, so more traversals mean more events. The registered contrasts show that this amplification is not arrangement-specific at the level that matters, and that it does not carry novelty.

## Limits

- One feedback scale (ζ = 0.05, chosen on consumed seed 8100's event rate). No dose-response.
- Event counts change, so per-event and per-run measures move differently.
- Feedback uses gate traversals only. Other feedback definitions are not tested.
- The shuffle control is degree-preserving, not reachability-matched.
- One substrate: v5 parameters, v6 routing, v7 intensity term.
- No readback test.

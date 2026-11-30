# Desire line: updated summary (30 November 2026)

This update supersedes the earlier summary of HEAD-1, DESIRE-1 to DESIRE-3, DISJ-1 and DISJ-2, and BRIDGE-3. Each figure was checked against the registered result files in `experiments/fep-inversion/*/RESULTS.md`. DESIRE-2 and DESIRE-3 results are in the local history of `Amelia---Orange` (commits `d5b189593` and `78c064230`), which this session can read but not fetch. Nothing here is new analysis. Where the earlier wording goes beyond the record, the correction is stated.

## 1. Claim-by-claim check

| Earlier claim | What the record shows | Status |
|---|---|---|
| Desire couples to the Outside about 3× more than surprise-seeking (1.49 vs 0.56) | HEAD-1 H1: 1.49 vs 0.56, +0.93 (+0.88 to +0.97), SUPPORTED. The ratio is 2.7×. | Verified; say "about 2.7×" |
| Desire produces more surprise (2.56 vs 1.57) | HEAD-1 H6: SUPPORTED, +0.99 (+0.94 to +1.03). | Verified |
| Productive coupling, not surprise-seeking, drives the effect | HEAD-1: all six claims SUPPORTED (Holm across six, 30 seeds). | Verified; the strongest registered result |
| Restratification and rollback sustain about 8× morphogenesis | DESIRE-1 C4: SUPPORTED. Rollbacks 49.8 without pruning against 1.5 with. The results text says her form changed at "nearly eight times" her own rate. | Verified; say "nearly 8×" |
| 13 of 30 runs ended saturated without rollback | DESIRE-1, D-rb arm: 13/30. Without restratification (D-strat): 4/30. | Verified. "Mandatory" overstates it: both mechanisms reduced saturation |
| Carry index 0.245 against 0.013, across 30 of 30 seeds | BRIDGE-3 T1: SUPPORTED, +0.23 (+0.21 to +0.25). Every seed carried positively under desire plus trace. | Verified, for the BRIDGE-3 setting only |
| The Outside's trace adds to desire while the Outside speaks | BRIDGE-3 T6: CONTRADICTED (late coupling 1.38 against 1.45). | Omitted earlier; contradicted |
| WORLD-1 and WORLD-2 validated the Stone Tape assemblage | WORLD-1: W2, W5 and W6 SUPPORTED; W1 UNDECIDED; W3 and W4 CONTRADICTED. WORLD-2 has no result (not transferred; no RESULT file). | Not validated. WORLD-1 is mixed; WORLD-2 has no result |
| Inclusive disjunction keeps the system more open (0.95 against 0.74) | DISJ-1 X1: SUPPORTED, +0.22 (+0.09 to +0.33). | Verified |
| Feeding the record into steering drops coupling about 30% | DISJ-1: 1.35 against 0.95 with the record, −0.39 (−0.52 to −0.27). The registered claim that the record amplifies coupling (X6) was CONTRADICTED. | Descriptive reading of the same contrast, not a registered finding |
| Keeping the record as a passive surface restored maximum openness (1.31 to 1.35) | DISJ-2: the 1.31 is the no-record arm (DT). Deferring records gave 0.99 to 1.21. Y1 to Y3 (deferring records restore coupling against the DISJ-1 setting) were SUPPORTED. Y5 (deferring records amplify coupling over no record) was CONTRADICTED. | Corrected: the no-record arm was the most open. Records repaired part of the loss |
| Warp share back at the ND-1b baseline (7.7% against 7.9%) | DESIRE-2 Z2 (registered): NOT SUPPORTED, narrowly. The averages match, but 3 of 12 copies were above +2 points, p = 0.0173 against the Holm level 0.0167. | Corrected: the registered Warp claim failed |
| Growth bounded, with about 50 open gates flat from day 2 | DESIRE-2 Z1: SUPPORTED (50.5 against 86.3 open gates on day 10). | Verified |
| Saturation rollbacks fell from 14 to 0 per copy | DESIRE-2 main results: 14.3 to 0, reported. | Verified as reported |
| DESIRE-3 resolves the external forgetting problem | DESIRE-3 (20 November), `78c064230`: NOT PASSED. No candidate selected. Every candidate fails Y2 (Warp within 2 points), Y3 (at least 80% of the guard's coupling) and Y6 (tension bounds). The trace-renewal candidate D3 passes Y1, Y4 and Y5, and protected the bridges with 4 dissolutions. | Contradicted |
| Dissolution about 3,500 steps after silence | Not in the DESIRE-3 result. | Unverified; no source found |
| The empty Body without Organs is a thermodynamic failure mode | Supported in these runs (saturation without rollback or restratification). | Verified, with "mandatory" removed |
| The Numogram is an organ, not a mystical attractor (DEMON-1R, WARP-X1, WT-4L, HYST-1L) | WT-4L (`df4909f3e`): no component identified. HYST-1L (`3a2969125`): four registered tests not identified. DEMON-1R and WARP-X1: no results found in the local history. | Not supported as written |
| The recording surface must not steer ("empirical proof") | The steering result is descriptive (DISJ-1). The registered claims that tested it, X6 and Y5, were contradicted. | Interpretation, not proof |
| Reference [1] | No source in the summary. | Unsourced |

## 2. Corrected headline

The Desire line has one strong registered result and a few supported ones. HEAD-1 shows, on 30 seeds in one simulator, that desire (connection-making) couples to the simulated Outside more than surprise-seeking does, and that its novelty arises as a by-product of connection. DESIRE-1 shows that restratification and rollback are both needed to prevent saturation. BRIDGE-3 shows that the Outside's trace can carry order through silence, in that setting. DISJ-1 and DISJ-2 show that steering by the record reduces coupling and that deferring records repair part of it. The no-record arm was the most open.

The Stone Tape result is confined to BRIDGE-3. WORLD-1 is mixed and WORLD-2 has no result. The Desire-3 trace-renewal candidate was not passed. The Warp criterion was missed by all candidates in DESIRE-2 and DESIRE-3. The organ-versus-diagram and "empirical proof" claims are interpretations, not results.

The scope is one simulator. The Outside is a simulated stream, and the agent is a simulator model. The claim "a novel class of ALife controller" is broader than this evidence.

## 3. Route forward

1. **Adopt this headline.** Retire "proving", "empirical proof", "dramatically", "validated WORLD-1 and WORLD-2", "resolves" (for DESIRE-3), the 3,500-step figure until it has a source, and the "passive surface" wording.
2. **Check the replications before extending anything.** The `replication-*` folders (desire1, head1, bridge1 to 3, world1) have not yet been read. HEAD-1 and BRIDGE-3 are the cores, and their replications decide how far the summary can go.
3. **Treat DESIRE-3 as a registered negative.** Do not tune the thresholds after the result. A new trace-renewal candidate needs a calibration read on separate seeds, then a new registration on fresh seeds. The Warp criterion is the binding one: D3 missed it by 6.9 points, and DESIRE-2 missed it narrowly.
4. **Find the source of the 3,500-step dissolution claim.** Keep it out of the summary until it is sourced.
5. **Decide the WORLD-2 collector gap before any WORLD-2 run.** The programme status records 12,049 items short. Until WORLD-2 runs, the world claims rest on WORLD-1 alone.
6. **Scope the Stone Tape claim to the BRIDGE-3 setting,** and state that T6 was contradicted.
7. **Reframe the recording-surface claim** as: steering by the record reduces coupling (DISJ-1); deferring records repair part of the loss (DISJ-2); and no record was the most open arm. Drop "passive surface restored maximum openness".
8. **Organ versus diagram:** the WT-4L and HYST-1L results do not support the claim as written. Either register a test of it, or remove it.
9. **Keep the Deleuze and Guattari mapping as an interpretive frame,** labelled as such, separate from the registered results.

## Sources

- `experiments/fep-inversion/head1/RESULTS.md` (HEAD-1, H1 to H6)
- `experiments/fep-inversion/desire/RESULTS.md` (DESIRE-1, C4 and saturation counts)
- `experiments/fep-inversion/bridge3/RESULTS.md` (BRIDGE-3, T1 to T6)
- `experiments/fep-inversion/bridge1/RESULTS.md`, `experiments/fep-inversion/bridge2/RESULTS.md` (B3, C6)
- `experiments/fep-inversion/world1/RESULTS.md` (W1 to W6)
- `experiments/fep-inversion/disj1/RESULTS.md` (X1, X5, X6), `experiments/fep-inversion/disj2/RESULTS.md` (Y1 to Y6)
- `experiments/PROGRAMME_STATUS_30NOV.md` (WORLD-2 collector gap)
- Local history, `Amelia---Orange`: DESIRE-2 `d5b189593` (`experiments/live-amelia/desire2/RESULTS.md`), DESIRE-3 `78c064230` (`experiments/live-amelia/desire3/RESULTS.md`), WT-4L `df4909f3e`, HYST-1L `3a2969125`

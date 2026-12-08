# Result: Register 29 (jump effect, extension C)

Registration: `REGISTER_29_30_JUMP.md`, sealed at `341f1fda`. Seeds 17 810–18 109 (n = 300), two arms paired by seed. Analyser `analyze_v10.py`, run unchanged. Chunks `v10_chunks/register29_*.jsonl` (six chunks, 600 rows, all complete; committed at `50e603ef`).

This is a result for the substrate plus the jump extension (labelled extension C, which breaks the rule that information passes through gates). It is not a result about the Numogram alone.

## Verdicts (as fixed in advance)

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable outputs per event, JUMP_WARP − NOJUMP | +0.000062 | [+0.000047, +0.000079] | DIFFERS (positive) |
| P2. Viable outputs per event, JUMP_WARP − NOJUMP | +0.028421 | [−0.017741, +0.073114] | NOT DISTINGUISHED |

## Arm means (descriptive)

| Arm | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Seeds with ≥ 1 novel viable output |
|---|---|---|---|---|---|
| NOJUMP | 0.1775 | 0.0000210 | 0.27 | 22.5 | 54 of 300 |
| JUMP_WARP | 0.2060 | 0.0000830 | 1.07 | 312.1 | 149 of 300 |

Other descriptive measures (JUMP_WARP vs NOJUMP): share of steps in Warp 0.105 vs 0.836; zone-visit entropy 1.38 vs 0.65 nats; jumps per event 0.042 vs 0; distinct demon sequences per run 246 vs 21. The maximum share of any W_d row is 0.992 in both arms, so desire stays concentrated in both.

## Reading (as fixed in advance)

- **P1 DIFFERS positive.** The jump raises novel viable output per event. The effect is small in absolute terms: about four times the baseline rate, from 0.000021 to 0.000083 per event, or from 0.27 to 1.07 novel viable outputs per run.
- **P2 NOT DISTINGUISHED.** Viable output per event is not shown to change. The interval is wide and contains zero.

## Limits

- The primary effect is four times a very small rate. The verdict is about the sign of the difference, not its size.
- Register 30 tests whether the Warp restriction matters beyond generic random jumps. Until it reports, nothing here says the effect is specific to Warp.
- The rate j = 0.1 was chosen after an exploratory sweep (disclosed in the registration).
- Desire concentration (W_d row share 0.99) is unchanged by the jump, so the jump does not reduce the desire bottleneck identified in the sweep.

# Result: Register 30 (scope control: Warp-restricted vs any-zone jumps, extension C)

Registration: `REGISTER_29_30_JUMP.md`, sealed at `341f1fda`. Seeds 18 110–18 409 (n = 300), two arms paired by seed. Analyser `analyze_v10.py`, run unchanged. Chunks `v10_chunks/register30_*.jsonl` (six chunks, 600 rows, all complete; committed).

This is a result for the substrate plus the jump extension (labelled extension C, which breaks the rule that information passes through gates). It is not a result about the Numogram alone.

## Verdicts (as fixed in advance)

| Primary | Mean | 97.5% interval | Verdict |
|---|---|---|---|
| P1. Novel viable outputs per event, JUMP_WARP − JUMP_ANY | −0.000262 | [−0.000308, −0.000219] | DIFFERS (negative) |
| P2. Viable outputs per event, JUMP_WARP − JUMP_ANY | +0.117519 | [+0.088475, +0.148473] | DIFFERS (positive) |

## Arm means (descriptive)

| Arm | Viable per event | Novel viable per event | Novel viable per run | Distinct outputs per run | Seeds with ≥ 1 novel viable output |
|---|---|---|---|---|---|
| JUMP_WARP | 0.2168 | 0.0000840 | 1.09 | 316 | 144 of 300 |
| JUMP_ANY | 0.0993 | 0.0003460 | 4.49 | 1543 | 223 of 300 |

Other descriptive measures (JUMP_WARP vs JUMP_ANY): share of steps in Warp 0.106 vs 0.342; zone-visit entropy 1.36 vs 1.89 nats; jumps per event 0.042 vs 0.400; distinct demon sequences per run 248 vs 982. The largest W_d row share is 0.994 in both arms.

## Reading (as fixed in advance)

- **P1 DIFFERS negative.** At matched jump rate, restricting jumps to Warp gives *less* novel viable output per event than jumping from any zone. The Warp restriction does not raise novelty. Any-zone jumps raise it about four times more.
- **P2 DIFFERS positive.** The Warp restriction keeps viability high: 0.217 per event against 0.099 for any-zone jumps. Any-zone jumps spread the flow more, and more of the spread is non-viable.

## Reading across Registers 29 and 30

- Register 29: a jump from Warp raises novel viable output per event over no jump (P1 positive), with no shown change in viability (P2 not distinguished).
- Register 30: at the same rate, jumping from any zone raises novel viable output more than jumping only from Warp (P1 negative for Warp), and it lowers viability (P2 positive for Warp).
- The effect in Register 29 is therefore a generic effect of allowing the flow to leave the closed class. It is not specific to Warp. The Warp restriction protects viability, at a cost in novelty.

## Limits

- The novelty differences are small in absolute terms (per-event rates of 10⁻⁴). The verdicts concern signs.
- The rate j = 0.1 was chosen after an exploratory sweep (disclosed in the registration). Other rates are descriptive only.
- The viability and novelty measures are the Register 21 and later measures, unchanged. Novelty counts exact zone-tuples; it does not count demon sequences as novelty.
- Desire concentration is unchanged in both arms (largest W_d row share 0.99), so the desire bottleneck identified earlier is not relieved by either scope.
- Extension C is not the Numogram. Nothing here is a claim about the Numogram's own creative output.

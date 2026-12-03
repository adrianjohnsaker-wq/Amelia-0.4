# Register 5 result: fan-out-only controls

Registration: `REGISTER_5_FANOUT.md` (sealed in `b5a37491`). Analyser: `analyze_register5.py` (committed before the run). Data: `register5_9810-10209.jsonl` (400 seeds × 5 cells = 2000 rows, complete, no duplicates). Output: `register5_analysis_9810-10209.txt`.

## Registered verdicts

The registered rules classify each comparison as WITHIN (98.75% CI inside a 10% margin of the reference), DIFFERS, or UNRESOLVED. Both registered claims came out SUPPORTED under the rules as written.

| Comparison | Mean difference | 98.75% CI | Margin | Verdict |
|---|---|---|---|---|
| A1: nvp(RO) − nvp(C7) | +0.00042 | [+0.00003, +0.00082] | ±0.00155 | WITHIN |
| A2: via(RO) − via(C7) | −0.03402 | [−0.04127, −0.02668] | ±0.0520 | WITHIN |
| B1: nvp(RC) − nvp(C1) | −0.00010 | [−0.00026, +0.00006] | ±0.00039 | WITHIN |
| B2: via(RC) − via(C1) | +0.03052 | [+0.02000, +0.04104] | ±0.0516 | WITHIN |

- Claim 1, open outcome explained by open out-degree: **supported** under the rule.
- Claim 2, canonical outcome explained by canonical out-degree: **supported** under the rule.

## Descriptive means (seeds 9810–10209)

| Cell | nvp per event | viable per event |
|---|---|---|
| RC (canonical out-degree, random targets) | 0.00395 | 0.551 |
| C1 canonical | 0.00405 | 0.521 |
| C5 shuffled | 0.00448 | 0.460 |
| RO (open out-degree, random targets) | 0.01580 | 0.487 |
| C7 open | 0.01538 | 0.521 |

## What the verdicts do and do not mean

**Novelty is reproduced by out-degree.** Both random controls reproduce their reference's novelty within the margin, and for canonical the CI is centred on zero (B1). Random targets with the canonical out-degrees give the same novel viable output per event as the canonical Numogram. Random targets with the open out-degrees give the same as the open topology. On this outcome, out-degree (with self-loops) is sufficient within the margin.

**Viability is not reproduced.** The verdicts are WITHIN, but both viability CIs exclude zero, and the viability gaps are not small:
- Random graphs with canonical out-degrees are more viable than the canonical Numogram (+0.031, CI [+0.020, +0.041]).
- Random graphs with open out-degrees are less viable than the open topology (−0.034, CI [−0.041, −0.027]).

The margin is 10% of the reference viability (0.052). A gap of 0.03 is inside that margin, and it is also a real, significant difference. The registered verdict "explained" is therefore weaker than it reads: out-degree explains the novelty, and it explains viability only to within the margin. The margin was fixed in advance and is not changed here. It is wide for viability, and a narrower margin would have returned DIFFERS on both viability comparisons. That is stated as a limit, not as a re-analysis.

**Consequence for the canonical reading.** The shuffle result (Register 1, 3) showed canonical viability above shuffled viability (0.52 vs 0.46). Register 5 shows that random graphs with canonical out-degrees have viability higher still (0.55). So canonical's viability is not a special property of its wiring relative to random graphs with the same out-degree. It is lower than out-degree-matched random graphs, and higher than the in- and out-degree-preserving shuffle. The earlier phrase "canonical wiring trades novelty for viability" is only true against the shuffle, not against random targets. The conservative-stratum reading in Act III needs to be reduced to that comparison.

**Consequence for the shuffle novelty gap.** The random canonical-degree graphs reproduce canonical novelty (B1), and not the shuffled novelty (C5 0.00448 vs RC 0.00395). The shuffle's novelty advantage is therefore not an out-degree effect, and it is not reproduced by random targets. It is associated with the in-degree preservation that the shuffle has and the random controls do not. Register 5 does not test in-degree directly, so this is a reading and not a result.

## Limits

- The margins are conventions (10% of the reference). Different margins give different verdicts, as shown above for viability.
- The random controls are one draw per seed. Other random-graph families are untested.
- Out-degree and self-loops are preserved; in-degree is not. The novelty result says out-degree is sufficient within the margin, not that in-degree is irrelevant.
- Viability is the v5 criterion, a modelling choice.

## Status

Register 5 is complete. Together with Registers 1–4, it leaves: the open topology's novelty explained by out-degree within margin; the canonical novelty explained by out-degree within margin; viability not reproduced by out-degree alone (both viability differences significant); the shuffle's novelty gain not reproduced by random targets. The break-point test in (0, 0.25] is not registered and remains open.

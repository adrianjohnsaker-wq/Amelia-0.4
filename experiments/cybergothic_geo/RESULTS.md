# GEO-1 results (2 January 2027)
Sealed at commit 30279f7b4607b2e534319393f9e5631bc9aff5b4 (registration, harness, gate, analysis frozen). Cohort: 1,000 seeds per mode (220000001 to 220001000), thirteen arms, gate passed before and after in both modes, replay audit 48 seeds, 0 mismatches in both modes (`results_run.log`). Result SHA-256: hybrid `c0576e271207095448e313f505502c357113f9aefeb8525045016cf51331a61d`, canonical `650cce0c9caf3137de71e900954dba7c44ce6b653f525f2ddf9625ef5bc1f640`. Analyses: `results/geo_{hybrid,canonical}_analysis.json`. Holm at 0.05 over 28 claims per mode. Hybrid and canonical are reported separately. Intervals are 95% seed-cluster bootstrap; L living hosts, E founder-lineage entropy (nats); margins +-5 hosts, +-0.15 nats. Eligible worlds for C: hybrid 992/1000, canonical 638/1000.

## B. Memory (t = 240): not supported; restoration without memory
| contrast | hybrid L | hybrid E | canonical L | canonical E |
|---|---|---|---|---|
| B1 shock's dead - random digits | +0.19 [-0.59, 0.97] | -0.010 [-0.039, 0.020] | +0.23 [-0.44, 0.88] | +0.003 [-0.025, 0.031] |
| B2 survivors' code - random | +0.03 [-0.72, 0.78] | -0.008 [-0.037, 0.022] | +0.11 [-0.56, 0.77] | +0.007 [-0.020, 0.033] |
| B3 held-then-released - natural | +0.59 [-0.19, 1.38] | +0.007 [-0.023, 0.037] | +0.25 [-0.41, 0.94] | -0.013 [-0.040, 0.014] |
| B4 random - natural | +0.16 [-0.60, 0.91] | +0.005 [-0.025, 0.034] | -0.04 [-0.73, 0.63] | -0.020 [-0.047, 0.007] |
| B5 shock's dead - natural | +0.34 [-0.43, 1.12] | -0.005 [-0.035, 0.025] | +0.18 [-0.48, 0.85] | -0.017 [-0.045, 0.011] |
| B6 natural - return cut at 60 | +4.77 [3.93, 5.60] supported | +0.720 [0.673, 0.768] supported | +4.80 [4.06, 5.53] supported | +0.802 [0.756, 0.850] supported |
B1 to B5 are inside the margins in both outcomes and both modes; B6 is positive and significant. By the registered reading this is *restoration without memory*: the return matters, its content does not, and the shock's own dead carry no record that helps the next shock. Without return, 252/1000 (hybrid) and 293/1000 (canonical) worlds are extinct by t=240, against at most 1/1000 with it. Realised window reinjections per world were 137 to 149 (hybrid) and 120 to 128 (canonical) across the return arms.

## A. Scar (late window 480 to 600 against the unshocked reference)
| contrast | hybrid | canonical |
|---|---|---|
| A1 paired window, L | -7.7 [-9.5, -5.9] supported, beyond the -5 margin | -4.6 [-6.2, -3.1] supported, not beyond margin |
| A1 paired window, E | -0.105 [-0.136, -0.074] supported, inside the margin | -0.072 [-0.104, -0.042] supported, inside the margin |
| A2 trend (late gap - early gap), L | +21.8 [20.0, 23.6] supported | +15.5 [13.8, 17.3] supported |
| A2 trend, E | +0.339 [0.305, 0.373] supported | +0.317 [0.283, 0.349] supported |
| A3 shock with return - shock with return cut, L | +9.3 [8.0, 10.6] supported | +9.3 [8.1, 10.5] supported |
| A3, E | +0.967 [0.933, 1.001] supported | +1.004 [0.966, 1.040] supported |
Registered readings: hybrid L is a *scar* (A1 wholly beyond the negative margin) and, because A2 is positive and significant, a *healing-but-present* scar; hybrid E and both canonical outcomes are *persistent but small* (A1 significant, not beyond the margin), also with positive A2. The gap closes steadily: living-host gap -31.8, -26.9, -16.9, -10.2, -5.5 at t = 120, 240, 360, 480, 600 (hybrid); -22.3, -17.1, -10.1, -5.8, -3.6 (canonical); entropy gap -0.45 to -0.08 (hybrid), -0.41 to -0.05 (canonical). The reference itself declines over the run (registered limit). Without the return after the shock, 616/1000 (hybrid) and 610/1000 (canonical) worlds are extinct by t=600, against 2/1000 and 0/1000 with it.

## C. Depth at equal dose (3 kills, eligible worlds): no depth effect
All ten contrasts (C1 to C5, L and E, both modes) lie wholly inside the margins and none is significant; largest |estimate| 1.2 hosts and 0.033 nats. By the registered reading: *no depth effect*. Extinctions at t=600 are 0 or 1 of 1000 in every C arm.

## What the registered readings allow
- The Plex does not function as a memory bank of shock in this model: content-blind, and its shock-specific content is no better than noise.
- A transient shock leaves a detectable trace that heals; only a structural (headcount) scar in hybrid exceeds the margin.
- Where a shock lands, at equal dose, does not matter here.
- The return is what rescues the ecology from a shock, and it does so without remembering it.
Interpretation beyond these findings (Difference and Repetition; the Plex as a restorative rather than archival flow) is interpretation and is marked so wherever it is used.

## Limits (as registered, plus)
- The doses are small in C (3 agents); the null concerns that dose and these strata definitions, in worlds with every stratum occupied (canonical: 64%).
- The scar is a gap against a reference that itself decays; healing is relative to that moving reference.
- The same analyst built harness and analysis; replay is reproducibility, not independent replication. Records are public GitHub commits, not RFC 3161 timestamps.

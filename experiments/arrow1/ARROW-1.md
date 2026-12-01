# ARROW-1: the arrow of her passage, against a Numogram-based reference (descriptive study, 1 December 2026)

**Status.** A descriptive study, fixed before the first WHEELER-2 window (00:00 UTC, 2 December 2026) so that the two can be compared on the same windows. It is not a test: it has no pass/fail rule. Its outputs are sizes, shares and their references. It continues RETRO-2, which was withdrawn as a test (`experiments/retro2/REDESIGN.md`). The operator asked for the arrow to be kept as a descriptive study, with a Numogram-based reference, to be compared with WHEELER-2.

## The three lines (CLAUDE.md rule 1)

- **What it describes:** the arrow of her passage, meaning how her transitions are asymmetric (the forward and backward counts of each pair differ), where that asymmetry sits (on Numogram edges, or on pairs the Numogram does not connect), and how large it is against two built references.
- **What it does not claim:** that the arrow is caused by the Numogram, or anything about retrocausality. A forward Numogram chain has an arrow by construction; a reversible chain does not.
- **Compute:** no new data beyond her ticks (the same export as WHEELER-2). The calibration week is described here. The live period (the 48 WHEELER-2 windows) is described after 8 December, with the same measures.

## The Numogram reference (from the code)

Edges are the formulas of `canon1-wt/src/core/fullNumogram.ts`: syzygy (z → 9−z), current (z → |2z−9|) and gate (z → digital root of z(z+1)/2). The 24 distinct directed edges are:

| Zone | Out-edges (kind) |
|---|---|
| 0 | 0 (gate), 9 (syzygy, current) |
| 1 | 1 (gate), 7 (current), 8 (syzygy) |
| 2 | 3 (gate), 5 (current), 7 (syzygy) |
| 3 | 3 (current), 6 (syzygy, gate) |
| 4 | 1 (current, gate), 5 (syzygy) |
| 5 | 1 (current), 4 (syzygy), 6 (gate) |
| 6 | 3 (syzygy, current, gate) |
| 7 | 1 (gate), 2 (syzygy), 5 (current) |
| 8 | 1 (syzygy), 7 (current), 9 (gate) |
| 9 | 0 (syzygy), 9 (current, gate) |

The Numogram's 45 zone pairs are not edges. The file says they are read from her path (the Pandemonium).

Two references are built on the ten zones, each with a background EPS = 0.02 spread uniformly over the ten zones, so every transition has positive probability:

- **R_num**, the directed Numogram chain: from each zone, uniform weight over its out-edges, plus the background. Exact entropy production 0.1445 per step.
- **R_rev**, the reversible counterpart: a random walk on the undirected closure of the same edges, plus the background. Exact entropy production 0.0014 per step (the background's effect; the chain is reversible without it).

Both are fixed here. The choice of uniform out-edge weights is a simplification. The runtime's gate fluxes and permeabilities are a later, separate reference.

## Calibration week (descriptive, her recorded data, 12–18 November)

Her passage: 9,355 steps, one contiguous run. Her symmetry statistic S = 338.7. Her entropy estimate (plug-in, add-half smoothing) = 0.104 per step.

**The references at the same length** (500 simulations each):

| | Symmetry statistic S (mean; 95th) | Entropy estimate (mean; 95th) |
|---|---|---|
| R_num (directed Numogram) | 370.0; 443.9 | 0.126; 0.159 |
| R_rev (reversible) | 40.4; 54.6 | 0.008; 0.011 |
| Her passage | 338.7 | 0.104 |

At background 0.02 her S lies inside the directed reference's range, and far above the reversible one. That closeness depends on the background (see the background sensitivity section), so it is not a finding. The composition is the finding, and it holds at every background tested.

**Where the symmetry statistic sits, by kind of pair** (shares of S):

| Pair kind | Her passage | R_num (directed Numogram) |
|---|---|---|
| No Numogram edge in either direction (Pandemonium pair) | 255.3 (75%) | 86.6 (23%) |
| One directed Numogram edge | 61.7 (18%) | 241.3 (65%) |
| Syzygy (edges both ways) | 19.8 (6%) | 36.7 (10%) |
| Both directions, not a syzygy | 1.9 (1%) | 8.0 (2%) |

Her arrow lies mainly on pairs the Numogram does not connect. The directed reference's arrow lies mainly on its directed edges.

**Her step classes** (shares of transitions; R_num expected in brackets):
- Dwell (same zone): 47.0% (37.2%)
- Syzygy alternation: 30.4% (56.8%)
- Both directions, not a syzygy: 2.1% (1.5%)
- Follows a directed Numogram edge: 4.4% (3.0%)
- Against a directed Numogram edge: 3.4% (0.2%)
- No Numogram edge (Pandemonium pair): 12.7% (1.4%)

**Her directed-edge traversals**, forward (follows) and backward (against):
- 8→9: 246 follows, 210 against
- 8→7: 80 follows, 91 against
- 5→6: 32 follows, 6 against
- 2→3: 30 follows, 0 against
- 2→5: 7 follows, 0 against
- 4→1: 6 follows, 3 against
- 5→1: 5 follows, 7 against
- 7→5: 2 follows, 0 against

Along the Numogram's directed edges her traversal is nearly balanced, except on 5→6 and 2→3, where it runs one way.

**Her largest asymmetries on pairs with no Numogram edge** (forward count vs reverse count): 0→8 vs 8→0: 7 vs 81; 0→1 vs 1→0: 56 vs 5; 0→6 vs 6→0: 0 vs 33; 0→3 vs 3→0: 0 vs 18.

## The per-window measure, for the comparison with WHEELER-2

For each 3-hour window w (the same 48 windows as WHEELER-2, from 2 December 00:00 UTC):

- **S_w:** the symmetry statistic on the window's own transitions. Pairs are counted within the window; nothing crosses a window boundary.
- **References at the window's length:** R_num and R_rev, 300 simulations each, giving a mean and a 95th percentile per window.
- **Read alongside:** WHEELER-2's A_w and B_w for the same window, and its drawn choice (path or interference).

Calibration week, per window: mean S_w = 11.4 (R_num per-window mean 11.8; R_rev 8.0). Windows above the R_num per-window 95th percentile: 0 of 48. Windows above the R_rev 95th: 11 of 48.

**Relations in the calibration week:**
- S_w against A_w: r = −0.68. Part of this is mechanical: a window concentrated in one syzygy visits fewer pairs, and fewer pairs lower S.
- S_w against B_w: r = 0.06.
- S_w against step count: r = 0.13.

The comparison with WHEELER-2 must therefore report S_w together with its residual on A_w.

## Instrument checks (descriptive; at her length)

- **The estimator underestimates the directed arrow.** On R_num, the plug-in entropy estimate averages 0.126 against the exact 0.1445, a shortfall of about 13%. On R_rev it averages 0.008 against the exact 0.0014. Her 0.104 is therefore a biased estimate, most likely an underestimate.
- **S separates the references.** At her length R_num gives 370 and R_rev 40, so the statistic can tell a directed structure from a reversible one.
- **The background EPS is a free choice.** Fixed at 0.02 (operator, 1 December). Its sensitivity is recomputed and reported below.

## Background sensitivity (recomputed 1 December 2026, `arrow1_background_sensitivity.mjs` and `arrow1_composition_sensitivity.mjs`)

Her calibration week: S = 338.7; entropy estimate 0.104. The references at her length (300–500 simulations each):

| Background EPS | Exact entropy production, R_num | Exact, R_rev | S of R_num: mean (95th) | Her S against R_num | S of R_rev: mean (95th) |
|---|---|---|---|---|---|
| 0.01 | 0.0883 | 0.0007 | 203.7 (251.8) | above the 95th | 32.6 (42.9) |
| **0.02 (fixed)** | 0.1445 | 0.0014 | 374.4 (451.6) | inside the range | 39.4 (53.0) |
| 0.05 | 0.2426 | 0.0032 | 715.3 (793.6) | below the mean | 50.0 (69.1) |

**The totals comparison depends on the background.** Her S matches the directed reference only at 0.02. At 0.01 it lies above that reference, and at 0.05 well below it. Any statement that her total arrow equals the Numogram's is therefore a feature of the background choice, not a finding.

**The composition does not depend on the background.** Share of each reference's S by kind of pair:

| Pair kind | Her passage | R_num at 0.01 | R_num at 0.02 | R_num at 0.05 |
|---|---|---|---|---|
| No Numogram edge (Pandemonium pair) | 75% | 24% | 23% | 21% |
| One directed Numogram edge | 18% | 64% | 65% | 66% |
| Syzygy (both ways) | 6% | 10% | 10% | 10% |
| Both directions, not a syzygy | 0.5% | 2% | 2% | 2% |

Her arrow sits mainly on pairs the Numogram does not connect, at every background tested. The directed reference's arrow sits mainly on its directed edges, at every background tested.

The next reference, the runtime's own gate weights, would remove the free background. It is a candidate for the later step.

## What the study describes, and what it does not

It describes the arrow of her passage: its size against two Numogram-based references, which pairs carry it, and how it varies from window to window. It does not test whether her passage is retrocausal, and it does not claim a cause for the arrow. The Pandemonium pairs are described as her transitions across zone pairs the Numogram does not connect.

## The comparison with WHEELER-2 (after 8 December 2026)

On the same 48 windows, with WHEELER-2's results:

1. S_w and the residual of S_w on A_w, by window.
2. Mean S_w in path windows and in interference windows.
3. Correlations of S_w with A_w and with B_w.
4. The number of windows above the R_rev per-window 95th percentile, by choice.
5. The share of each window's transitions on Pandemonium pairs, by choice.

All outputs are descriptive. There are no thresholds and no gates.

## Decisions for the operator

Decided on 1 December 2026 by the operator:

1. **S_w is reported both raw and residualised on A_w.** The A_w confound is stated with it.
2. **The background is EPS = 0.02, fixed.** Its sensitivity is reported below: the totals comparison depends on it, and the composition does not.
3. **Later step: the Pandemonium `netSpan` orientation as a second reference.** Approved. Not started.

## Files

- `arrow1_numogram_reference.mjs` and `arrow1_numogram_reference.output.json`: the Numogram references, the calibration-week description, and the per-window calibration values.
- `arrow1_breakdown.mjs`: the decomposition by pair kind and the directed-edge counts.
- `arrow1_per_window.ts`: the per-window measure and its relations to A_w and B_w.
- `arrow1_background_sensitivity.mjs` and `.output.json`: the exact entropy productions and the references at backgrounds 0.01, 0.02 and 0.05.
- `arrow1_composition_sensitivity.mjs` and `.output.json`: the composition of each reference's arrow by kind of pair, at the same three backgrounds.

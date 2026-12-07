# Amendment 10 — Branch 1 mixed-model reporting correction

**Date:** 2026-12-07 UTC  
**Applies to:** Branch 1 post-run analysis only.  
**Status:** issued after the v1.4 simulation completed; no new data collected.

## Reason

The Branch 1 protocol preregistered `rounds ~ topology * decoder * dose + (1|seed)`. The original summary reported cell-level fixed means against zero rather than the planned topology contrast. The registered primary paired-seed contrasts were computed correctly and remain unchanged; this amendment corrects the secondary mixed-model reporting defect using the preserved per-trial data.

## Reanalysis

The full preregistered graph-decoder model was fit to the 3,200 graph-decoder observations (100 seed groups × two topologies × two graph decoders × eight doses), with dose treated as categorical. Reed–Solomon and no-repair arms were excluded from this factorial graph-decoder model, as defined in the protocol. The planned dose-16 Tikkun topology contrast was extracted from the fitted fixed effects.

The model converged but estimated the seed random-intercept variance at the boundary (approximately zero); the fit is singular and should be read as a sensitivity check. The Kabbalah-derived versus random-graph Tikkun contrast at dose 16 was −0.670 rounds, Wald 95% CI [−3.896, 2.556], p = 0.684. This agrees in direction and conclusion with the unchanged paired primary result (−0.670 rounds; paired-bootstrap 95% CI [−3.260, 1.870]; Wilcoxon p = 0.446; Holm p = 0.893).

The correction does not change Branch 1's primary MI or convergence test, the data, or the hypothesis. The script, environment pins, and machine-readable output are stored in `results/2026-12-07/reanalysis/`.

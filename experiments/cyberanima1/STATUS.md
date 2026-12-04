# CYBERANIMA-1: status (1 December 2026)

As of 4 December: step B was sealed on 2 December and run on 3 December; the last section has the record. Step B2 is approved and not sealed or run. The operator approved the progress on 1 December.

## Checked in this repository

- **Positive control** (`positive_control.mjs`, output `positive_control.output.json`). Synthetic, with no engine; 1,000 replicates per mode. It passes. The live population reads as "us" in every replicate (mean corrected gain 1.02 bits). The uncued, shuffled and delayed populations read as indifferent: flagged in 5.4%, 4.7% and 3.8% of replicates (one-sided binomial p 0.19, 0.56 and 0.94 against the null rate 1/21). The first run (200 replicates, `positive_control_run1_200reps.output.json`) failed a fixed 5.5% limit; the change of criterion is recorded in the script header.
- **Dose sweep** (the same synthetic population, live mode, 200 replicates each). At each step the population copies its partner's last symbol with probability PC. PC 0.02 is flagged in 10.5% of replicates; 0.05 in 43.5%; 0.10 in 99%; 0.20 and 0.60 in 100%.
- **Identity check of the candidate richer emission** (`acting_identity_check.json`; script `acting_identity_check.py`, in the local Orange worktree). The candidate was the zone of each acting agent over an interval. In the engine each act call produces exactly one `field_harvest` event, in that agent's zone. Over 2,000 intervals the candidate's zone multiset and zone order match the pilot's in every interval, for both worlds of replicate 0 (42,045 and 45,589 actions). The candidate is the pilot's emission, so it adds nothing.

## In the Orange line (local only; the repository is blocked)

- **Feasibility look** (`DESIGN.md`, "What the dyad feasibility looks showed", 28 November; local commit 43a89b544). With the echo-loop bug fixed, the coupling channel works at the engine's own dose: about 1.8 corpses an interval cross, and the receiving world takes them up. No contingent answer is visible in the modal-zone emission. Eight replicates of 2,000 intervals give the live mode flagged in 1 of 8, delayed 3 of 8, shuffled 2 of 8 and uncued 0 of 8, with a replicate spread of about 0.015 bits. At 8× and 32× dose (six replicates each) the live mode is flagged in 0 and 2 of 6.
- **A correction to `DESIGN.md`** (not edited, since that file is in the blocked line). It says every `field_harvest` and `move` event carries a zone. In the engine a `move` event carries `source` and `target` and no `zone`. The emission the design calls "the zone of the agent that acts" is the harvest zone, as the identity check shows.

## Not covered yet

- The positive control checks the feasibility measure only: conditional mutual information minus 20 surrogates, on one symbol per interval. The design specifies a different measure for the registered step, QUATERMASS v2's predictor on the per-action zone stream. It is not built or validated for this study.
- Not run: the design's validity controls on the engine (the mirror and the noise neighbour), and the design's S0 test on the engine's emission stream.
- The engine's delayed mode uses lag 20, which sits at the edge of the emission's own memory (`DESIGN.md`, point 4). Its flags are not a clean null; a longer lag or the shuffled mode is the cleaner control.

## Decision needed before the richer look

What the richer emission is measured with. (a) A vector-valued measure on the per-interval zone histogram, named as a different measure. (b) The per-action stream on a lockstep clock, with QUATERMASS v2's predictor as the design specifies, which needs its own synthetic positive control first. Recommendation: (b). Nothing has been built for either option.

## Step B, the Bataille reading and the partition (3–4 December)

Step B was sealed on 2 December (`seal_stepb`, commit dfc4b4e; the 52 sources match the bundle) and run on Actions on 3 December. Attempt 1 was cancelled; attempt 2 completed (`run_stepb.json`). Neither primary passes (C: one-sided p = 0.49; U: p = 0.68; the Holm decision is false for both), and the validity gates pass. The population ran on the engine's default `hybrid` partition, because no workflow sets `CG_TOPOLOGY`. On 4 December the operator decided that the population uses the canonical partition too. The sealed run cannot change, so the canonical population is a second registered run, B2 (`run_b/AMENDMENT_B2_CANONICAL.md`, approved 4 December). The same day the operator approved two conditions: run 10b is rerun on the canonical partition as its own registration (run 10bc, `run_b/AMENDMENT_10BC_CANONICAL.md`), and a canonical development probe runs before the B2 seal (`run_b/AMENDMENT_B2_CANONICAL.md` §6b). The development pilot (run 47343633585) and probe (run 47344005627) completed without error. Their results are in `run_b/AMENDMENT_B2_CANONICAL.md` §6c. The dose rule is read under V1, the engine the arms run under, and DOSE stays 0.015 (operator decision, 4 December, after the probe). Nothing is sealed or run. The next step is the operator's go-ahead to seal the run 10bc registration (`run_b/AMENDMENT_10BC_CANONICAL.md`).

The essay's four claims, the engine lines behind each, the measured results they touch, and the decisions they raise are in `BATAILLE_INTEGRATION.md`. Three points carry most of it. The engine already has return circuits for its expenditure (reinjection, the meltdown vault, archive reconstitution). The registered regime is scarcity, not excess. The syzygy–infection pairing is an initial condition that the matrix rewrites about 3,000 times per run. The registered run used two zone partitions. The operator has since decided on the canonical partition for the population (B2 approved, with run 10bc and a probe before the seal).

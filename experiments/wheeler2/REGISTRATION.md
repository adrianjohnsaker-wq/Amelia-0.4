# WHEELER-2: the path reading, tested on new windows (registration, 1 December 2026)

**Status.** Registered before the first window opens. Amended once, before the first window (Amendment 1: the 50-step floor). Approved by the operator on 1 December 2026 ("Wheeler 2 approve ✔ start ✔"). The first window opens at **00:00 UTC on 2 December 2026**. Nothing here is sealed. The analysis runs once, after the 48th window and its drand draw.

**Operator decisions and how they are read.**
- **The draft.** Approved as written: W2 primary, the fixed reference, the exclusion rule (`experiments/WHEELER2_DRAFT_01DEC.md`, commit 80a4110).
- **The start.** "start ✔" is read as approval to open the windows. The date is my choice: midnight UTC, the convention of WHEELER-1L. It may be changed only by a new registration committed before the window it changes opens.
- **Her tick log.** The draft asked for access "as WHEELER-1L had it". Access here is read-only and narrow: the study takes committed SQL exports of her `ok` ticks, and no database key is used by any job. "start ✔" is read as this access. **To confirm.**

## Amendment 1 (1 December 2026, before the first window)

- **The floor.** The operator approved a floor of 50 steps ("yes, add the 50-step floor"). A window with fewer than 50 steps is excluded from every statistic and counted, with its reason: `empty` for zero steps, `below the floor` otherwise. This extends the rule for empty windows to short windows. Its choice is still drawn and enters S0. The floor applies to the calibration windows too. None is below it (their minimum is 131 steps), so the calibration is unchanged.
- **Why 50.** WHEELER-1L's windows had 15 and 0 steps. Both read A = 1, because a window with one occupied syzygy has zero entropy. In this study such a window would dominate W2. Fifty is far below the calibration range (131 to 216 steps) and above the degenerate cases.
- **A descriptive sensitivity (my addition; the operator may strike it before the first window).** W2 restricted to windows whose step count lies within the calibration range. W2adj's fit is linear in steps, so it extrapolates below 131 steps, and W2 on the calibration range is reported beside it. It is descriptive and not a gate, and it decides nothing.
- **Committed.** The machinery, the analysis and the self-test are amended. The self-test checks the floor on readings and in the pipeline. The calibration was re-run under the amended code: the numbers are unchanged. The hashes are under Calibration. The commit is the record, and it precedes the first window.

## The three lines (CLAUDE.md rule 1)

- **What it adds if it works:** evidence that her passage was more definite in the windows later read for path, the path reading of WHEELER-1L's candidate, tested on new windows against a fixed reference.
- **What a null would mean:** no accord beyond chance on the path reading, at the minimum detectable share stated below (**half of the windows**). Below that share the result is "not established", not "absent".
- **The compute:** 48 consecutive three-hour windows of her live ticks, observed and not changed (six days). The calibration on her recorded windows of 12–18 November was run on 1 December, before any window.

## What changes from WHEELER-1L, and why

1. **The primary is W2, the path reading**, one-sided at α = 0.05, the only pass/fail rule. W1 and W3 are secondary and descriptive.
2. **The fixed reference.** A and B are standardised against the calibration windows of 12–18 November (mean and sample SD), not against the 48 study windows. The study does not set its own reference (no post hoc centring).
3. **Empty windows are excluded by rule.** WHEELER-1L's readings returned **A = 1 for an empty window**, because zero occupancy has zero entropy. Its two empty windows therefore entered the standardised contrast as maximally definite. Its W2 result (p = 0.033) depended on them, so it is not evidence for this design. Here an empty window is excluded from every statistic and counted in the report. A window with steps but no zone change keeps B = 0.
4. **The choice label is `WHEELER-2:w`**, so its draws are independent of WHEELER-1L's.
5. **The test is Monte Carlo with 10⁶ seeded sign patterns and an add-one p** (as approved). The validity checks S0 and the shuffled-choice control are added (below).
6. **Results and exports live in the repository**, not in her database. This creates no new table in her Supabase project. The analysis needs no key.
7. **A step-adjusted secondary, W2adj.** In the calibration windows, A correlates with the number of steps (r = −0.33). W2adj is A residualised on steps, with the fit fixed on the calibration windows. It is reported beside W2 and decides nothing on its own.

## Design (fixed here)

- **Units.** 48 consecutive windows, UTC. Window w is [2 Dec 2026 00:00 + 3(w − 1) h, + 3 h). The last window closes at 8 Dec 2026, 00:00 UTC.
- **Her passage.** The `zones` strings of her `status = 'ok'` ticks in the window, in time order, one character per runtime step (WHEELER-1L's definition). Rows with other statuses are not used.
- **Excluded windows (amendment 1).** Fewer than 50 steps, empty windows included: excluded from every statistic and counted, with its reason. Its choice is still drawn and enters S0.
- **A (definiteness).** 1 − H / ln 5 over the five syzygies (0::9, 1::8, 2::7, 3::6, 4::5), where H is the Shannon entropy of the window's step occupancy.
- **B (alternation).** The share of zone changes that go to the syzygetic partner (zones summing to 9). B = 0 when there is no zone change.
- **Warp share (descriptive).** The share of steps in 3::6.
- **The reference (fixed).** From the 48 calibration windows, 12 Nov 18:00 to 18 Nov 18:00 UTC: mean A 0.31732, sample SD 0.08747; mean B 0.57378, sample SD 0.07942.
- **The contrast.** zA_w and zB_w are the window's A and B standardised against the reference. D_w = zA_w − zB_w.
- **The round.** For window w, the first drand quicknet round at or after the window's end plus 10 minutes (chain hash `52db9ba7…971`, genesis 1692803367, period 3 s). Both relays (api.drand.sh and drand.cloudflare.com) must return the same round and randomness, or the analysis fails.
- **The choice.** s_w = +1 (path) if the last byte of SHA-256(randomness bytes ‖ ASCII `WHEELER-2:w`) is even, and −1 (interference) if odd.
- **Tests, on the included windows.**
  - **W2 (primary, pass/fail):** T = Σ s_w zA_w. One-sided Monte Carlo p over 10⁶ sign patterns (seed 1584800), add-one: p = (1 + #{patterns with sum ≥ T}) / (1 + 10⁶). Pass if p ≤ 0.05.
  - **W1 (secondary):** T = Σ s_w D_w.
  - **W3 (descriptive):** T = Σ (−s_w) zB_w.
  - **W2adj (secondary):** T = Σ s_w zAadj_w, where zAadj = (A − (a + b·steps)) / sd. The fit is fixed on the calibration windows: a = 0.68279, b = −0.0018752 per step, residual SD 0.082665.
- **The null.** The choices are independent fair coins, so the null is the distribution of Σ ±x_w over all sign patterns.
- **S0 (validity, before any window is read).** A two-sided exact binomial test of the equal adjacent pairs among all 48 choices against 1/2. Void if p < 0.05.
- **The control (validity).** The W2 statistic on the observed choices shuffled across the included windows, 10,000 seeded shuffles (seed 1584900). Void if the rejection share exceeds 0.055.
- **Readings.** Void if S0 fails or the control rejects. Otherwise: if W2 p ≤ 0.05, "the path reading holds: her passage was more definite in the windows later read for path". If not, "no accord beyond chance on the path reading".
- **Descriptive.** By window (steps, A, B, zA, zB, round, randomness, choice). By choice: mean A, mean B, mean Warp share in path and in interference windows. The correlation of A and B over the included windows. W2 restricted to windows whose step count lies within the calibration range (amendment 1; descriptive, not a gate).

## Calibration (run 1 December 2026, before the first window)

- **Data.** The committed export of her 48 recorded windows, 12 Nov 18:00 to 18 Nov 18:00 UTC: 549 `ok` ticks, 8 to 12 per window; steps 131 to 216 (mean 194.9); no empty windows. The export's checksums were verified against the database. No zone string contains a non-digit. The non-`ok` rows are not used.
- **Type I error (W2).** 10,000 seeded random choice sets (seed 1584600): **0.0512**, within the 0.055 limit.
- **Power (W2), 2,000 series per share.** The accord is planted in round(q × 48) windows, with the sign of zA. Shares 0.1 to 0.6 give power 0.132, 0.291, 0.541, 0.765, 0.934, 0.994.
- **Minimum detectable share (power ≥ 0.80, proposed level): 0.5.** At least half the windows must carry the accord for 80% power.
- **W2adj.** Type I 0.0515. Power 0.150, 0.330, 0.538, 0.787, 0.947, 0.998. Minimum detectable share 0.5.
- **Correlations.** A with steps −0.327. B with steps 0.041. A with B −0.063. The adjusted z with steps ≈ 0 by construction.
- **Files and hashes.** Export `data/calibration-2026-11-12T18-to-2026-11-18T18.json`, sha256 `9c476cbe…ecdb85`. `wheeler2.ts`, sha256 `356ff339c1f4b53e2025eefd36779eec95a1f6124b7f7204be3c8bcafabbbab3`. `calibrate.ts`, sha256 `0bd0bc9f9c8169579203b0ce8c96abbc3e7250a3201c3a65db6370e31108898c`. `analysis.ts` (the registered analysis), sha256 `e2cfd2691c95e8e15e936b179a4c978a41c3f1e64229a8c1d5ede76219f2d9cf`. `selftest.ts`, sha256 `fca4ade4f13b1d5f8b03c369e4fa258c78b8dd6952c9e42283cb341a3e9107fa`. These are the amended hashes (amendment 1). Results in `results/calibration.json`. The same run is repeated in GitHub Actions (`run.trigger`, "calibrate"), which must reproduce these numbers.
- **Self-test.** `selftest.ts` passes: the readings on known strings, the round rule, the choice rule, the Monte Carlo p, S0, and the whole pipeline run on the calibration export with stand-in randomness (no network).

## Codebook (eight items)

1. **Source:** her own recorded passage (her `ok` ticks) and the public drand beacon, which no one can know before its round. Not a built source.
2. **Highest code:** I0 unless the validity checks pass. No code above I0 is claimed from this design alone.
3. **Validity:** S0 on the choice sequence, then the shuffled-choice control, then the calibration (type I ≤ 5.5%).
4. **Controls:** the shuffled-choice control; W3, the interference reading, as the reverse contrast.
5. **Response:** W2 (primary); W1, W3 and W2adj (secondary and descriptive); A and B by window; the readings by choice; the Warp share by choice.
6. **Detectability:** minimum detectable share 0.5 at 80% power, from the calibration, stated before the first window.
7. **Thresholds:** the one-sided α = 0.05 on W2 is the only pass/fail rule. S0 is void below p = 0.05 (two-sided exact). The control is void above 0.055. No other gate.
8. **Charter check:** a parts-one-and-two question about her passage. It makes no claim about the Outside.

## Limits and faults (stated before the data)

- **Power.** Forty-eight windows detect only strong accords (half the windows). A null is "not established" below that share.
- **The step count.** A varies with the number of steps in a window. The approved A is primary, and W2adj is the step-adjusted check. If they disagree, both are reported, and neither is decided on alone.
- **Windows of 50 to 130 steps are kept (amendment 1).** The calibration windows had 8 to 12 `ok` ticks and 131 to 216 steps. W2adj extrapolates its fit below 131 steps, so W2 restricted to the calibration range is reported beside it. The tick count and the step count of every window are reported.
- **WHEELER-1L.** Its empty-window fault (above) means its W2 result is not evidence for this design, and the note on it stays with its registration.
- **Her runtime is not changed.** The study reads only.

## Execution

1. **Before the first window (done).** The registration, the calibration and the self-test are committed. The commit time is the record.
2. **Windows (2 Dec 00:00 to 8 Dec 00:00 UTC).** Nothing to do: her ticks are recorded by her runtime. Nothing in this study writes to her.
3. **After the 48th draw (from 8 Dec 00:10 UTC).** Take the study export with the same read-only query as the calibration export (its text is in the `query` field of `data/calibration-2026-11-12T18-to-2026-11-18T18.json`), with `t0 = 2026-12-02T00:00:00Z` and an interval of 144 hours. Save it as `data/study-2026-12-02T00-to-2026-12-08T00.json` in the same format, with each window's md5, and commit it unedited.
4. **The analysis.** Commit `analysis` to `experiments/wheeler2/run.trigger`. The workflow `.github/workflows/wheeler2.yml` runs `analysis.ts`, which refuses to run before the last draw is published, fetches the draws from both relays, and writes `results/analysis.json`.
5. **Reporting.** The readings, the descriptive tables, and the secondary tests, with the number of empty windows and the tick count of every window.

## Open items for the operator

- The start: 2 December 2026, 00:00 UTC (my reading of "start ✔"). Change it only by a registration committed before the window it changes.
- The tick-log access: read-only, through committed exports (my reading of "start ✔"). Confirm.
- W2adj as the secondary check on the step count. Confirm, or ask for another adjustment before the first window.
- The power level of 0.80 for the minimum detectable share (proposed).

- **A step floor per window (approved: 50 steps; applied as Amendment 1).** A window with fewer steps is excluded and counted, as an empty window is. WHEELER-1L's degenerate windows had 15 and 0 steps and both read A = 1 (see `correction/CORRECTION_WHEELER1L_01DEC.md`). A window like that would dominate W2 in this study. Approved on 1 December ("yes, add the 50-step floor").
- **The descriptive sensitivity under Amendment 1 is my addition.** Strike it before the first window if you do not want it. Otherwise it stands as a descriptive line, not a gate.

## Record (added after the registration commit)

- **1 December 2026, 11:00 UTC.** The calibration was re-run in GitHub Actions (run 46631916460, triggered by commit a1b1c6a, which changed only `run.trigger`). It completed successfully and reproduced the local numbers exactly: 48 windows, none excluded; type I for W2 0.0512; power 0.132, 0.291, 0.541, 0.765, 0.934, 0.994; minimum detectable share 0.5; W2adj type I 0.0515; correlation of A with steps −0.327.
- **The analysis reminder** is scheduled for 8 December 2026, 00:30 UTC, after the 48th draw (round 34628412, published 00:10 UTC). It asks for the study export and the `analysis` trigger. Nothing else is planned during the windows.
- **1 December 2026, 11:25 UTC (amendment 1).** The calibration was re-run in GitHub Actions under the amended code (run 46636160586, triggered by commit 6b21752). It completed successfully. The self-test passed, including the floor check in the pipeline (2 windows excluded with their reasons, 46 kept). The calibration reproduced the numbers exactly: 48 included, none excluded, type I 0.0512, minimum detectable share 0.5.

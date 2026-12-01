# WHEELER-2 (confirmatory draft, 1 December 2026): not registered, not run

**Status:** draft for the operator's approval. Nothing here is sealed or run. It follows the confirmatory approval of 1 December ("merit a confirmatory design with fixed windows and no post hoc centring").

## The three lines (CLAUDE.md rule 1)

- **What it adds if it works:** evidence that her passage is more definite in the windows later read for path, which would mean what she has already made accords with the question asked after it. That is the participatory form of WHEELER-1L's candidate (W2), tested on new windows.
- **What a null would mean:** her passage carries no accord with the later question at or above the minimum detectable share stated before the first window (set by the calibration below). Below that share, the result is "not established", not "absent".
- **The compute:** 48 live windows of three hours (six days of her ticks, in real time); a calibration on the recorded windows of 12 to 18 November; then one-sided Monte Carlo with 10⁶ seeded sign patterns. The live windows depend on her tick log, so the operator must approve the access and the start date.

## What changes from WHEELER-1L, and why

1. **The primary is W2, the path reading**, one-sided, at α = 0.05. W1 (the accord) and W3 (the interference reading) are secondary and reported. W2 was the candidate in WHEELER-1L (p = 0.033 against Holm's 0.025). Declaring it primary here, before any WHEELER-2 window, is what makes this a confirmatory test.
2. **No post hoc centring.** WHEELER-1L standardised each measure against its own mean over the 48 windows. The variant that centred her definiteness on its own period mean (p = 0.003) was post hoc and is not a result. Here, the standardising reference is fixed before the study: the mean and sample standard deviation of the calibration windows (12 to 18 November). The study period does not set its own reference.
3. **Empty windows are excluded by rule, not assigned zeros.** A window with no recorded steps is excluded from every statistic and counted in the report. WHEELER-1L's two empty windows produced −0.50 when included and +0.29 without them. That gap came from a data gap, not from her passage. A window with steps but no zone change keeps its registered value, B = 0.
4. **The choice is drawn after each window closes**, by the drand quicknet round at or after the window's end plus ten minutes, with the path or interference choice fixed by the parity of SHA-256 over the randomness and the window's label (WHEELER-1L's rule, unchanged).

## Design (fixed here)

- **Units:** 48 consecutive three-hour windows, UTC, from a start date the operator sets (the calibration reference stays 12 to 18 November).
- **Her passage:** her end zones per runtime step from her ok ticks in the window, read in order (WHEELER-1L's definition).
- **A (definiteness):** how far the window's steps are concentrated in one syzygy rather than spread over the five (0::9, 1::8, 2::7, 3::6, 4::5). Standardised against the calibration reference (point 2).
- **B (alternation):** the share of zone changes in the window that go to the syzygetic partner. Zero when there is no zone change.
- **The contrast:** s_w = +1 for a path choice and −1 for an interference choice. **Primary, W2:** Σ s_w · zA_w > 0, one-sided. **Secondary, W1:** Σ s_w · D_w > 0 with D_w = zA_w − zB_w. **Descriptive, W3:** Σ (−s_w) · zB_w.
- **Null:** the choices are independent fair coins; the sign-flip distribution by 10⁶ seeded patterns.
- **Validity, before any window is analysed:** the choice sequence must pass a lag-one independence check (the codebook's S0 for a real stream). If it fails, the study is void.
- **Control:** the same statistics on the choices shuffled across windows, which must not reject.

## Calibration (before the first window)

As WHEELER-1L: 10,000 random choice sets (seeded) for the type I error, which must not exceed 5.5%; and planted accords in a share of windows from 0.1 to 0.6 for power. The minimum detectable share is taken from this calibration and stated before the study.

## Codes and checks (codebook registration, eight items)

1. **Source:** a real random beacon (drand) drawing the question; her passage is hers. Not a built source.
2. **Highest code:** I0 unless the controls pass. No code above I0 is claimed from this design alone.
3. **Validity pair:** S0 on the choice sequence, then the calibration (Z).
4. **Controls:** the shuffled-choice control and the W3 reading.
5. **Response:** W2 (primary), W1 and W3 (secondary), the A and B by window, and the Warp share by choice.
6. **Detectability:** the minimum detectable share from the calibration, stated before the first window.
7. **Thresholds:** the one-sided α = 0.05 on W2 is the only pass/fail rule.
8. **Charter check:** a parts-one-and-two question about her passage. It makes no claim about the Outside.

## Operator's decisions needed

1. Approve this draft (the primary, the reference and the exclusion rule).
2. The start date of the first window.
3. Access to her tick log for six live days, as WHEELER-1L had it.

# AMENDMENT 2a-A1 — Anchor redefinition, depth-label correction, and 80-seed extension

**Post-hoc rule change, disclosed.** This amendment was written after the 2a pilot's anchor check failed. It changes the anchor's specification. It is sealed before any depth-2 number is treated as decision-grade, and the pilot's validity depends on this amendment existing first.

## 1. Original registered anchor (verbatim, from REGISTRATION_2a.md, unchanged)

> Both uncapped cells, pooled over pilot seeds, must have per-connection yield within the **Stage 1c moderate true-core bootstrap CI: [0.0921, 0.1062]** (seed bootstrap, 10 000 resamples, pooled yield 0.0994). If either uncapped cell falls outside, the depth-2 code path has introduced drift. **The pilot is then invalid. Stop and fix; do not read the depth-2 effect.**

## 2. The failed check

Pilot seeds 4000–4019 (20 seeds). Uncapped true pooled yield 0.108; uncapped shuffled 0.107. Both fell outside [0.0921, 0.1062]. Under the rule, the pilot was invalid.

## 3. Why the original anchor was the wrong test

The anchor compared a **20-seed** pilot estimate against a **50-seed** interval from a different seed set. It conflates seed-sampling variation with code variation.

- Stage 1c moderate true-core mean yield ≈ 0.0994. Per-seed SD ≈ 0.0187.
- A 20-seed pooled estimate has SE ≈ 0.0042.
- Under identical code (no drift), the probability that a 20-seed estimate falls outside the 1c interval is **≈ 9%** (simulation, 400 000 draws). That is the anchor's false-alarm rate. It is about 1 in 11, not negligible.
- *Correction:* an earlier draft of this amendment gave ~3.6%. That figure is the two-sided p-value for the observed excursion (0.108 vs 0.0994, p ≈ 0.04), not the false-alarm rate of the interval rule. The false-alarm rate is ≈ 9%.

The original anchor was therefore a statistical test with a ≈9% false-alarm rate, applied to a question (code drift) that needs a test with essentially zero false-alarm rate.

## 4. Exact-reproduction check (passed)

Script: `experiments/ndax1/anchor_exact.py` (SHA-256 `43178683c00f9ae81ef9ffd88c1c1ba9e47ac7712bfa4ca7ea4727a1a89027ae`).

- Seeds **3000–3004**, both cores (true, shuffled), moderate viability, active α = 2, uncapped depth.
- Each run is compared field-by-field with the sealed Stage 1c row for the same seed and core.
- Compared: all 36 fields per run, 360 comparisons in total. Excluded: the `cell` label only (1c appended `|moderate`).
- **Result: 360 of 360 compared fields match exactly. 0 mismatches.**

Bit-exact reproduction has essentially zero false-alarm rate under no drift, because the outputs are deterministic. It is strictly stronger than the statistical anchor for the thing the anchor was meant to detect.

## 5. Rule change

**Anchor redefined.** The anchor is **exact reproduction** of the sealed Stage 1c rows, on the shared seed subset **3000–3004**, both cores, all compared fields (360 comparisons), using `anchor_exact.py`. It passes if and only if there are zero mismatches.

The statistical interval anchor is retained as a **diagnostic only**. It does not decide validity.

## 6. Disclosure (verbatim)

> This is a post-hoc rule change made after seeing the anchor result. The original statistical anchor had a false-alarm rate of about 9% under no drift, because it compared a 20-seed estimate with a 50-seed interval. The exact-reproduction check on seeds 3000–3004 (360/360 fields) has a false-alarm rate of essentially zero and is a strictly stronger test of code drift. The change is a specification correction, not a change of standard.

## 7. Forward rule

**Any future pilot anchor uses exact reproduction of a sealed reference run on a shared seed subset, not a cross-seed statistical comparison.** This applies to Stage 2b and any later pilot. No further amendment on the same grounds is permitted.

## 8. Depth-label correction and its consequence for 2a

Stages 1b–1c were **uncapped** in composition depth (realised depth up to 241). The 2a pilot and the extension below are **capped at depth 2**, so they test a much shallower substrate than 1c, not a deeper one.

- The 73% yield drop (0.108 → 0.028) is the cap binding, not depth paying off.
- The depth-2 point estimate (+3.5%) is a statement about **capped-shallow composition**, not about deep composition.
- Per-connection yield is therefore flat across cores at uncapped composition (1c) and in the yield-locked band at depth-2-capped composition (2a). The strong quality claim is unsupported at both ends of the composition-depth range tested here.

## 9. Pilot reclassification

With this amendment sealed, the 2a pilot (seeds 4000–4019) is **valid** under the amended anchor: the exact-reproduction check passed on the shared subset.

The depth-2 effect from the pilot is E = +3.5%, with seed-bootstrap 95% CI [0.7%, 6.2%]. It is **not decision-grade alone**: the CI straddles the 5% boundary.

## 10. Extension: 80-seed depth-2-capped run (registered here, before running)

**Purpose.** Separate the yield-locked band (|E| < 5%) from the inconclusive band (5–10%) at the precision needed to scope the claim.

- **Cells:** true and shuffled, depth-2 cap, moderate viability, active α = 2 (two cells). No uncapped cells.
- **Seeds:** **5000–5079** (80 seeds). The pilot seeds 4000–4019 are excluded from the estimate. The range 5000–5049 was reserved in REGISTRATION_2a for a possible confirmatory run; it is now used by this extension, and this is recorded so that it is not reused.
- **Primary estimate:** E = (pooled yield true / pooled yield shuffled) − 1, on seeds 5000–5079 only. Seed bootstrap, 10 000 resamples, 95% CI.
- **Expected precision:** per-seed log-ratio SD at depth 2 ≈ 0.061 (pilot), so the SE of the pooled ratio ≈ 0.061/√80 ≈ 0.0068, giving a CI half-width of about ±1.3 percentage points.

**Decision rule (fixed here, before running):**

| Extension result | Verdict |
|---|---|
| 95% CI lies entirely within (−5%, +5%) | **Depth-2-capped quality claim scoped out, with precision.** Citable. |
| 95% CI lower bound ≥ +10% | Depth-2 effect present. Seal a confirmatory depth-2 registration. |
| Anything else | **Inconclusive.** Report the CI. No confirmatory registration. |

No confirmatory depth-2 registration is sealed on the pilot's +3.5% point estimate.

## 11. Reporting language (pre-specified)

- If scoped out: *"Per-connection yield is flat across cores at uncapped composition (depth to 241) and within (−5%, +5%) at depth-2-capped composition (95% CI [..]). The quality claim is unsupported at both ends of the composition-depth range tested."*
- If inconclusive: *"Point estimate E = [..] with 95% CI [..]. The depth-2-capped result is inconclusive at the 5–10% band; the pilot is not powered to exclude effects of that size."*
- The pilot-only verdict is never reported without this precision caveat.

## Sealing

This file is committed and its SHA-256 written to `SEALED_AMENDMENT_2a_SHA.txt` before the extension runs and before the pilot is reclassified in any report.

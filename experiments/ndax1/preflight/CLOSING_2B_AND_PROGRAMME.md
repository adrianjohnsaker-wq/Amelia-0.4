# NDAX-1 — Closing document: Stage 2b terminal status and programme scoping

This is a closing document, not a registration. It records a terminal status and what the record supports. It does not register a test and licenses no run.

## Disclosure

Earlier conversational guidance described a shift at step 4,000, a "Gate 0", and graded-reward constants (D_ref = 0.78, φ, W_warm, W_base, Δ_check, W_rec, shift_step) that are not in the repository. None of them is in any sealed document. This document follows `RULES_2b_pilot.md` and `REPORT_2b_cal.md`, and where they and prior guidance conflict, they govern. The 0.78 originated in a toy harness used for self-testing, not in a sealed specification.

Sources, all on `origin/ccr-9657afc8-pvj8qj`:
- `RULES_2b_pilot.md` — commit `aa87e540`
- `stage2b_pilot_6000-6019.jsonl` — same commit as the rules
- `REPORT_2b_pilot.md` — commit `ecd8a8e9`
- `RULES_2b_cal.md` — commit `8ebbf08c`
- `REPORT_2b_cal.md` — commit `8debbeb7` (newest 2b document; nothing supersedes it)

## 1. Terminal status of Stage 2b on this substrate

- **Option 3 stands.** Ecology calibration is not possible at the current substrate. Stage 2b is not sealed.
- The 6000–6019 recovery pilot is complete (40 rows: 20 seeds × true and shuffled, single shift), analysed in `REPORT_2b_pilot.md`, and its outputs are degenerate: the pre-shift hit rate is about 0.0005 per step, the usefulness survival is 0.0005, and T_r sits at the 1,000-step search floor.
- The graded measure also failed. Calibration on 7000–7019 pinned median latency at 1,000 steps (gate 1 failed) and gave an amplitude ratio of 0.68 against a required 3 (gate 2 failed).
- **No confirmatory 2b registration is set, and none is licensed.** No further runs on any 2b seeds.

## 2. The substrate finding

**Primary evidence for why 2b is untestable on NDAX-1 (code fact, not inference):** the composition rule and the controllers in `ndax1c.py` (at `8debbeb7`) read only parent quantities (flow, difference, affordance, modulation N, utility U) and never read a target. Parents are drawn uniformly at random from the working set; the acceptance probability is `sigmoid(alpha·dpos + BETA·N + GAMMA·U − theta)` (line 232). A shift changes which targets count, so nothing in the substrate responds to it. This is verified from code and does not depend on the degenerate calibration outputs.

The calibration report's diagnosis (Option 3) is consistent with this, but is an inference from degenerate outputs. The code fact is the stronger basis.


The calibration report's diagnosis holds on inspection of the sealed code. The composition rule in `ndax1c.py` draws parent pairs uniformly at random from the working set. The controllers (`off`, `deficit`, `random`, `active`) choose whether to accept a connection from quantities that depend only on the parents themselves (flow, difference, affordance, modulation N, utility U). No term reads a target. Nothing in the substrate searches toward targets, so a shift changes which targets count but produces no re-acquisition dip to measure.

This is consistent with 1b and 1c: per-connection yield is flat across conditions (Stage 1b, per-accept 0.100–0.104 in every cell), and the true/shuffled quality ratio is 0.997 at moderate viability (Stage 1c). It is a property of the substrate, not of the calibration.

## 3. What would make 2b testable

Two changes, each out of scope for NDAX-1 and each needing its own registration:
- **A target-directed substrate.** Composition must use target information, for example a proposal distribution or pair selection that depends on target proximity. Only then can a shift produce a measurable re-acquisition process.
- **A connection-cost structure.** Selectivity only means something if connections cost something. Without a cost, more connections weakly dominate, so acceptance cannot pay off. The run logs record an `energy` field, but no cost is implemented.

## 4. Hypothesis status

The Stage 2b hypothesis — whether the acceptance constraint pays off under volatility — is **untested, not refuted**. The recovery measure cannot bite on this substrate, so the question has no answer here. The acceptance gap between the true core and the controllers (Stage 1b, about 64% vs about 30% mean acceptance) is real and replicated, but it is an acceptance result, not a recovery result, and it does not decide the 2b hypothesis.

## 5. Seed closure

| Range | Status |
|---|---|
| 1–4 | Stage 1 pilot, pre-amendment, not used for inference |
| 1000–1049 | Stage 1 confirmatory; registered verdicts uninformative (composition saturation, `REPORT.md`) |
| 2000–2049 | Stage 1b confirmatory |
| 3000–3049 | Stage 1c confirmatory; 3000–3004 also Pre-flight A and B |
| 3900–3903 | Stage 1c calibration pilot |
| 4000–4019 | Stage 2a pilot (anchor amended, valid) |
| 5000–5079 | Stage 2a extension |
| 5100–5119 | Unregistered 1c replication on `8debbeb7`; not a 2b run |
| **6000–6019** | **The Stage 2b recovery pilot.** Analysis complete. Not decision-grade for 2b. |
| 7000–7019 | Stage 2b calibration (Option 3) |
| **5200–5239, 6020–6069** | **Not used and released.** Never registered; no run is licensed on them. |

Earlier drafts reserved 5200–5239 and 6020–6069, and described 5000–5019 as a withdrawn pilot and 6000–6019 as exploratory. Both descriptions were wrong. The corrected list is in `SEED_ALLOCATION_NOTE.md`.

## 5a. Considered and not pursued

A salvage variant was considered: cumulative viable amalgamations under a shift, true versus shuffled, with no recovery latency. It is measurable. It was not pursued. Without a connection cost, more connections weakly dominate. Stage 1b already shows the shuffled core makes more connections (14,113 vs 12,779) at the same per-connection yield, so the expected result is shuffled ≥ true. That is a handicap of the shuffled core's routing, not an adaptation, and it is already implied by 1b and 1c. It would be a new registration, not a 2b revival, and it does not justify the seeds.

## 6. Programme scoping result

Stated against the reports as written, not as summarised:

- **Uncapped composition (Stage 1b–1c, realised depth to 241).** The numogram's effect is confined to acceptance. The true core makes fewer connections than the shuffled core, and the per-connection yield is the same. The quality claim is a null: true/shuffled ratio 0.997 (CI 0.987–1.007) at moderate viability, and at the strict activation arm the ratio is 1.02 (CI 0.986–1.051). Effects of about 2% or less are not excluded at that arm.
- **Depth-2-capped composition (Stage 2a).** The verdict is **inconclusive**, not null. E = +4.0%, 95% seed-bootstrap CI [+2.8%, +5.3%]. The CI excludes zero and straddles the registered 5% boundary. The report does not call this yield-locked, and it does not call the quality claim refuted at depth 2. The two substrates are not numerically related.
- **Ecology (Stage 2b).** Not testable on this substrate. Option 3.

**Correction to the earlier summary:** "the strong quality claim is unsupported at every composition depth tested" overstates the record. At uncapped depth the quality claim is not supported. At depth-2 cap there is a detectable small true-core advantage (3–5%) that the registered rule classed as inconclusive. The accurate statement is that the strong quality claim is not established, and the record does not support it at uncapped depth.

## 7. Record corrections carried forward

- Stage 1 confirmatory (seeds 1000–1049): all registered verdicts fail, and the substrate had a composition-saturation defect (about 96% of creations were the full 12-primitive set). Those verdicts are uninformative about H1–H3 and H5. Stage 1b fixed the defect under a new registration.
- Stages 1b–1c were labelled "depth 1" in earlier registrations. They are uncapped (realised depth to 241). The sealed registrations are not edited; `REPORT_1c.md` carries the correction.
- Stage 1b's H1 and H3 raw PASS verdicts show that the active controller increases the number of connections, and through them the number of amalgamations. Per accepted connection, the amalgamation rate is the same in every condition (about 0.10). The raw verdicts do not show that desire raises productivity per connection.
- The Stage 1c and 2a verdicts are as stated above. Neither has been re-read as a rescue of the scoping claim.

## 8. What this document does not do

- It registers nothing and licenses no run.
- It does not seal a 2b registration.
- It does not describe the numogram as refuted. The record supports a null at uncapped composition and an inconclusive result at depth-2 cap.

## 9. Citation discipline

Reading order (sequential, not symmetric; the scoping result follows from the sequence):
1. **Stage 1b** → 2. **Stage 1c** → 3. **Stage 2a** → 4. **This document.**

Read these together, not as independent claims:
- **Stage 1b** (`REPORT_1b.md`): acceptance-layer effects and the H2-reverse (shuffled core makes more connections at the same per-connection yield).
- **Stage 1c** (`REPORT_1c.md`): the quality-layer null, under a filter confirmed to bite (strict arms cut yield 4–8×).
- **Stage 2a** (`REPORT_2a.md`): the depth-2-capped small positive (E = +4.0%, CI [+2.8%, +5.3%]) and its inconclusive registered verdict.
- **This document** (cite the latest commit touching `CLOSING_2B_AND_PROGRAMME.md`, `git log -1 -- <this file>`; first version `c7050f37`): terminal 2b status, the code-level substrate finding, and "untested, not refuted" for the ecology hypothesis.
- **Stage 1 confirmatory** (`REPORT.md`): superseded background. Its registered verdicts are uninformative (composition saturation), not evidence either way.

## 10. Programme status: closed

Programme status: **closed.** No runs are licensed. Cite `REPORT_1b.md`, `REPORT_1c.md`, `REPORT_2a.md` and this document (the latest commit touching `CLOSING_2B_AND_PROGRAMME.md`, `git log -1 -- <this file>`; first version `c7050f37`) as the complete record. Stage 1 is superseded background. The 2b hypothesis is untested, not refuted.

Any continuation requires a substrate change (target-directed composition, or a connection-cost structure) and would be a separate registration on a new substrate, with its own seeds, pre-flights and calibration. It is not a Stage 3 of NDAX-1. A new programme should start cold, with its own seal discipline, and should state explicitly how its hypotheses connect to NDAX-1's results, so it does not silently inherit NDAX-1's assumptions.

**2a is final at depth 2.** The +4.0% (CI [+2.8%, +5.3%]) is not extended or confirmed by any later stage or by this document. The registered verdict (inconclusive) is the final word on depth-2 composition in this programme.


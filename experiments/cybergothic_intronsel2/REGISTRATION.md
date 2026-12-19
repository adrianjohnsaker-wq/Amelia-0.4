# INTRON-SEL-2: which route carries the population-scale benefit of silent code?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026 (item 1 of the follow-up list), after the development run in DEV_DISCLOSURE.md.

## 1. Question

INTRON-SEL-1 found that founders carrying a closed intron leave about 30 more living hosts at 240 units than founders carrying the same digits run. A post-hoc buffer audit (`../cybergothic_intronsel/post_hoc/BUFFER_AUDIT.md`) found two coupled routes: (a) a silent tail silences actions that would otherwise run (31.7% of actions against 17.2%), and (b) it gives infection and recycling a place to put code where it does no harm (21.4% of insertions landed in an intron body against 11.2%). The audit could not separate them.
**If insertions are barred from landing inside a closed intron, does the silent tail still raise the population? How much of the SEL-1 gap needs the insertion route?**

## 2. What is frozen

* `../cybergothic_intronsel/sel_world.py` (INTRON-SEL-1's harness, imported unchanged) and the viral-stop engine files it imports (`../cybergothic_intronmech/engine/`). This seal pins each of them.
* Added here: `sel2_world.py`, `run_sel2.py`, `regress_sel2.py`, `replay_sel2.py`, `analyse_sel2.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Ecology and tails:** as INTRON-SEL-1: 36 founders, native rules, cap 180; the 7-digit tail `6011109` (silent) or `6011100` (active) appended to every founder genome at time 0.
* **Arms (same seed, founders and random stream; four arms):** `silent`, `active` (identical to SEL-1; the gate checks their event-log hashes equal SEL-1's), and `silent_barred`, `active_barred`: the same genomes with **a bar on insertions**. Direct infections, vector infections and recycled-corpse reinjections whose insertion point would fall inside a closed intron (after its opening `60`, up to and including between the `0` and `9` of its closing `09`) are made immediately before the opening `60`; the target's instruction pointer is left where it was. No random draw is added or removed. The bar applies to every closed intron in the genome (the tail, and any natural one), in both barred arms.
* **Not barred:** point mutation (including shrapnel), fission, scavenging and time-splicing, which can still change an intron body or its stop. This is a limit of the intervention and is stated in the paper.
* **Seeds:** 1,200 new seeds 207000001 to 207001200. Excluded: development seeds 207099901 to 207099940 and every earlier range.
* **Outcomes at 60, 120, 180, 240 units:** as SEL-1.

## 4. Registered claims

20,000 seed-cluster bootstrap resamples (one resampling of seeds shared by all contrasts), RNG seeded from the SHA-256 of `intron-sel-2-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over four, two-sided, living hosts at 240:**

* **B1 = silent_barred minus active_barred.** Does the silenced-actions route alone raise the population?
* **B2 = silent minus silent_barred.** What the insertion route adds to a silent tail.
* **B3 = (silent minus active) minus (silent_barred minus active_barred).** The share of SEL-1's gap that depends on insertions.
* **B4 = active_barred minus active.** Control: what the bar does where the tail is not a closed intron.

**Interval claims (not Holm-tested):** B2 and B3 are "small" if their 95% intervals lie inside +-5 hosts. **Secondary, untested:** the same contrasts at 120; births, closed-intron carriers, meltdown and failed-prophecy deaths by arm.

## 5. Readings fixed in advance

* **B1 positive and supported:** the benefit of a silent tail at population scale does not need the insertion route; silencing actions is enough. B3 small or unsupported adds that the insertion route contributes little; B3 positive and supported says the insertion route carries part of the gap.
* **B1 not supported:** the SEL-1 benefit depends on insertions landing in the intron, and silent code protects a population only by being a place to put code. This would be reported at the same prominence.
* **B4 supported (either sign):** the bar itself changes the ecology where no intron is added, and the barred comparison is read with that caveat.
* None of these readings is a claim about which route is larger in the wild; the bar is one way of removing one route.

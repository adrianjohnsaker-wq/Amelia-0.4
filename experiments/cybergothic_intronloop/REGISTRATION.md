# INTRON-LOOP-1: after the silent code has started a difference, what carries it?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 22 December 2026 ("Agreed. Confirmatory run"), after the development runs in DEV_DISCLOSURE.md. No confirmatory seed was run before the seal.

It replaces the draft INTRON-POP-2, which removed hazards from time zero and so could not separate what starts a process from what sustains it. POP-2 was not sealed or run.

## 1. Question

The author's framing, after Weber: what starts a process need not be what sustains it, and a positive feedback loop, once under way, may no longer need what set it going.

Populations of founders with a closed (silent) intron end with more living hosts than populations of founders with the same digits ruptured. If silence is removed from every host after the difference has formed, does the difference remain, and if it does, by which of three routes?

1. **Head start:** the larger population stays larger in the same proportion.
2. **Positive feedback:** more hosts means more growth per host, so a lead enlarges itself.
3. **Inheritance:** the silent history has left something behind other than numbers and silence, in the hosts or in their surroundings.

## 2. Design

* **Topologies:** hybrid and canonical (`CG_TOPOLOGY=canonical`), same seeds, every claim evaluated separately in each.
* **Histories:** the SEL-1 founders, 36 per world, all closed `6011109` (silent) or all ruptured `6011100` (active). Natural rules up to the switch time T. Each seed gives one world of each history.
* **Code switch:** `keep`, or `off`: from T the interpreter runs closed introns (`parser_mode='intron_active'`) for every host. No genome is edited.
* **Size switch:** at T, hosts are removed at random without trace (no corpse, no archive entry, no death event; their forecasts go with them). `full` removes none; `half` and `quarter` leave that fraction; `match` cuts the larger of the two histories of a seed to the size of the smaller.
* **Arms:** `keep_full`, `keep_half`, `off_full`, `off_half`, `off_quarter`, `off_match`, each in both histories.
* **Times:** primary, switch at 120 and read at 240. For the first 200 seeds of each topology, also read at 360, and the whole set again with the switch at 60, read at 180 and 300 (descriptive).
* **Cap on living hosts:** 5000 (the engine's default is 180). Any cap refusal voids the claims of that topology.
* **Seeds:** 216000001 to 216001000. A search of every script and document (.py, .sh, .md) in every remote branch found no earlier number in the 216 series.

## 3. Measures

All are natural logs of ratios of means over seeds.

| Symbol | Definition |
|---|---|
| R_T | hosts in silent over active histories at T |
| R_off, R_keep | the same at 240, with the code off or kept, full size |
| K | silent over active at 240 in `off_match`: equal numbers at T, silence removed |
| S | (R_off - R_T) - K: the part of the later difference in growth that goes with the difference in numbers |
| Φ | hosts at 240 per host left after the switch, both histories pooled: `off_full` minus `off_half` |

By construction **R_off = R_T + K + S**: head start, inheritance, and size-linked growth. S is a remainder and is reported, not tested. Φ is the direct test of feedback: it changes the number of hosts in the same worlds and asks whether fewer hosts then grow less per head. It does not require the population to be increasing.

20,000 seed-cluster bootstrap resamples, one resampling shared by all statistics; RNG seeded from the SHA-256 of `intron-loop-1-v1-hybrid` or `intron-loop-1-v1-canonical`; p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`.

## 4. Registered claims

**Holm step-down at 0.05 over five, two-sided, within each topology:**

* **C1** R_off differs from 0 (the difference outlives the code). Predicted positive.
* **C2** Φ differs from 0 (feedback). Predicted positive in hybrid; no prediction in canonical.
* **C3** K differs from 0 (inheritance). No difference predicted.
* **C4** R_off - R_T differs from 0 (the ratio changes after the code is removed). Predicted positive.
* **C5** R_keep - R_off differs from 0 (the code still adds something after T). No difference predicted.

**Margin:** ln 1.10. "No effect of practical size" means the whole 95% interval lies within plus or minus the margin. A failure to reject is not by itself read as absence.

## 5. Reading rules, fixed in advance

Per topology; a statement about the study as a whole requires the same reading in both.

* **Outlives the code:** C1 supported, positive. If not, no statement about routes is made.
* **The code is no longer needed:** outlives, and R_keep - R_off within the margin.
* **Feedback**, read from Φ:
  * interval wholly above +margin: a positive feedback loop;
  * C2 supported and positive, interval not wholly above the margin: weak positive feedback;
  * C2 not supported and interval within the margin: no feedback;
  * interval wholly below zero: the reverse (crowding holds growth down);
  * anything else: not resolved.
* **Inheritance:** C3 supported, positive; absent if K is within the margin and C3 is not supported.
* **Head start alone:** outlives; R_off - R_T within the margin with C4 not supported; no feedback; no inheritance.

## 6. Scope

* The feedback claim concerns halving at T = 120, read at 240. Halving was chosen because the difference at the switch is a factor of 1.3 to 1.5. Development runs gave different answers for quartering and for later reading times (DEV_DISCLOSURE.md), and those arms are descriptive.
* A positive Φ would show that in this ecology larger populations grow more per head. It would not show which mechanism does so, or that the loop amplifies without limit.
* "Inheritance" covers everything the two histories differ in at T apart from numbers and silence: genomes, the opcode matrix, corpses, field stocks.
* Nothing here measures agency, desire or communication.

## 7. Frozen files and order of running

`loop_world.py`, `run_loop.py`, `regress_loop.py`, `replay_loop.py`, `analyse_loop.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`, `dev/`; imported unchanged: `../cybergothic_intronsel/sel_world.py`, both engine directories and `../cybergothic_solar/analyse.py`.

After the seal commit, for each topology: gate, cohort, gate again, replay of 24 seeds (all identical), analysis (`sh run_cohort.sh`). Any departure is recorded with the results.

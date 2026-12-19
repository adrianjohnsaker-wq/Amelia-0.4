# INTRON-SEL-1: does silent code pay at population scale?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026, after the development pilot in DEV_DISCLOSURE.md. `DESIGN_NOTES.md` is the earlier note this replaces.

## 1. Question

R4, R6 and R7 show that a host carrying a silent intron survives a contact better (24 or 48 units); the mechanism studies place most of that protection in the dangerous operations not running and the residual in prophecy. BIRTH-1 found silence also cost births (joint p = 0.048, hybrid only), and INTRON-CHANCE-1 found introns are formed at the chance rate and not retained in more hosts than introns the interpreter ignores. So the paper can say that silence protects a host in the minutes after a contact, and cannot yet say whether a *population* that carries silent code fares better, worse or the same over a long horizon, when protection, the cost in births and the ordinary churn of mutation and infection act together.
**If every founder of a population carries the same seven digits at the end of its genome, closed as an intron in one arm and run as ordinary code in the other, how many hosts are alive at 120 and 240 time units?**

## 2. What is frozen

* The viral-stop engine files, imported unchanged (`../cybergothic_intronmech/engine/`: `pilot_stop_screen.create_world`, `digit_world`, `legacy_engine`, `portable`, `assemblage`, `reactor`, `adaptive`, `storage`). This seal pins each of them.
* Added here: `sel_world.py`, `run_sel.py`, `regress_sel.py`, `replay_sel.py`, `analyse_sel.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Ecology:** `create_world(seed)` (36 founders of twelve random digits, the native infection, mutation, fission and energy rules, population cap 180), unchanged except for the intervention at time 0.
* **Intervention (no random draw):** each founder receives a 7-digit segment appended to the end of its genome. Appended, so that no later `09` of the founder's own can close or open it, and so that offspring (which inherit the second half of a genome) inherit it. Five arms from the same seed and the same founders:
  * `silent`: `6011109` (`60`, body `111`, stop `09`): a closed intron. Segment digit sum 18, every founder's signature unchanged.
  * `active`: `6011100`: the stop ruptured (09 to 00), the same digits, run. Digit sum 9, signature unchanged.
  * `bare`: no segment (the unmodified ecology; the gate checks this reproduces it exactly).
  * `silent2`, `active2`: `6075009` and `6075000`, a second body (`750`, digit sum 12). Signatures unchanged.
* **Seeds:** 1,200 new seeds 203000001 to 203001200. Excluded: development seeds 202099901 to 202100050 and every earlier seed range.
* **Outcomes, read at 60, 120, 180 and 240 model-time units:** living hosts; hosts that carry a closed intron; births to date; distinct lineages; hosts descended from a founder; deaths by meltdown and by failed prophecy to date; extinction.

## 4. Registered claims

20,000 seed-cluster bootstrap resamples (one resampling of seeds shared by all contrasts), RNG seeded from the SHA-256 of `intron-sel-1-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over four, two-sided:**

* **S1 = living(silent) minus living(active) at 240.** The silent tail raises the population at the long horizon.
* **S2 = the same at 120.**
* **S3 = births(silent) minus births(active) at 240.** Silence costs births at population scale (negative) or does not (positive).
* **S4 = living(silent) minus living(bare) at 240.** A silent tail beats carrying no extra code at all.

**Secondary, with intervals, untested:** the same contrasts on the second body (silent2 minus active2 at 120 and 240); living at 60 and 180; active minus bare (what a running tail does); closed-intron carriers; founder descendants alive; deaths by meltdown and by failed prophecy; distinct lineages; extinctions.

## 5. Readings fixed in advance

* **S1 and S2 positive and supported:** silence protects the population, not only a recipient in the first moments after a contact; the paper's finding extends to the scale of the ecology. S4 positive and supported adds that this is not a matter of the extra digits being absent from the run: a silent tail is better than none.
* **S1 negative and supported:** the cost of silence dominates at population scale, and the paper's "silent code protects" is a statement about a recipient's first encounters. This would be reported at the same prominence as a positive result.
* **S1 not supported (interval spans zero):** protection of a recipient does not reach the population in this ecology at this size and horizon.
* **S3:** births follow the number of living hosts, so a positive S3 alongside a positive S1 is not evidence against BIRTH-1's cost in births per host; it is read as a count. Neither sign alone settles BIRTH-1.
* **Second body:** a different sign or a size clearly different from the first body's means the result depends on what the tail's digits do when run, not on silence as such, and is reported so.
* Interpretation of why (a buffer that takes viral insertions; fewer hosts run dangerous operations) is **not** registered and would be a post-hoc audit.

## 6. Audits

* `regress_sel.py` (before and after): on eight fixed seeds the bare arm reproduces the unmodified ecology's event-log hash at 240 units; every founder's signature is unchanged by each segment in every arm; at time 0 at least 95% of the silent arm's segment digits are silent and at least 99% of the active arm's run; the five arms are different worlds; the population never exceeds 180.
* `replay_sel.py`: 48 seeds re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One engine (the older hybrid), one tail (seven digits, appended), two bodies, one cap (180) and one horizon (240); an intervention at time 0 on every founder, not a natural intron.
* The silent tail also changes genome length, which the engine's fission (offspring inherit a genome's second half), infection (insertions land at a host's pointer) and mutation rules act on; the active arm is the control for length, and the bare arm for the presence of extra code.
* The population is capped at 180 hosts; a result near the cap would be a ceiling.
* Founders are random; the intron is the only designed element. A natural population's introns arise by chance (INTRON-CHANCE-1); a result here does not say natural introns are retained.
* The development run (DEV_DISCLOSURE.md) showed the direction and size of the answer before sealing.

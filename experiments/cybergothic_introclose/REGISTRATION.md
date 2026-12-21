# INTRON-CLOSE-1: does the mechanism chain close in a free-running host?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised this study on 21 December 2026 ("3. Please"), to be sealed and run after the development run in DEV_DISCLOSURE.md.

## 1. Question

The mechanism chain of the paper (the dangerous operations, then the Chrono family, then prophecy, then failed forecasts and the execution rate) has been established by interventions in which the recipient is restricted to a family or an operation (INTRON-RESID-2 to 7, INTRON-MECH-3 to 5). A recipient that runs only the five Chrono operations, or only prophecy, is an artificial organism, so those tests show where the effect runs, not how a host that runs everything behaves. The free-running comparison (nothing suppressed) has so far been measured only as a total (INTRON-MECH-1, INTRON-RESID-1 and 6: the intact stop's advantage, +8.5 to +13.8 points).
**In a free-running recipient, in each topology: (1) do the chain's links carry the intact stop's advantage, by intervention (failed forecasts made non-fatal; the dangerous three suppressed; prophecy count capped); and (2) once both the dangerous three are suppressed and failure is non-fatal, with every other operation running, is any gap left?** This closes the loop on the silent-code finding's mechanism in a host that is not restricted to a family; it does not re-test whether silence protects.

## 2. What is frozen

* INTRON-RESID-7's world, `../cybergothic_introresid7/resid7_world.py` (`WagerWorld`: NOKILL and PCAP interventions), imported unchanged, with INTRON-RESID-6's world, the older engine's `stop_trial.py`, the frozen CAN-2 engine `../cybergothic_intronmech_r7/engine/` (topology from `CG_TOPOLOGY`) and `../cybergothic_solar/analyse.py`. `../cybergothic_introresid/results/introresid1.json.xz` is used by the gate. This seal pins each of them.
* Added here: `close_world.py`, `run_close.py`, `regress_close.py`, `replay_close.py`, `analyse_close.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Selection and follow-up (unchanged from INTRON-RESID-1, 6 and 7):** the screen run of each seed to model time 180 selects the first natural infection into a vulnerable intron; the recipient is the target; follow-up is 24 time units after the contact; no replacement or top-up.
* **Arms per population (ten).** Stop `intact` or `ruptured` (the 09 made 00, signature kept) crossed with: `N` nothing suppressed (free-running); `NK` as N, and a forecast of the recipient that expires unmet is removed and logged but does not kill it (the 0.4 stake is still paid); `D` overclock, shrapnel and catastrophe skipped, everything else running; `DNK` D and non-fatal failure. Plus two ruptured-only arms: `CAPN` (N, with the recipient's prophecy executions capped at n_N, the number the intact recipient executed in its N arm; every later prophecy operation skipped before its random draw) and `CAPD` (D, with the cap n_D from the intact D arm). Interventions act on the recipient only, after the contact, and draw no random number. In every arm the recipient and everything else runs the frozen engine.
* **Topologies:** `hybrid` and `canonical`, each with its own seeds and analysis; not pooled. The hybrid mode of the engine reproduces INTRON-RESID-1's sealed event-log hashes for the N and D arms (checked in the gate).
* **Seeds:** 3,000 new seeds 214000001 to 214003000 in each topology (about 2,100 to 2,700 eligible expected, from 52 and 58 of 60 in the development run). Excluded: development seeds 214099901 to 214099960 and every earlier seed range.
* **Outcome:** survival of the recipient at 24 time units after the contact, in percentage points.

## 4. Registered claims

gap_k = survival(intact, k) minus survival(ruptured, k) per population. 20,000 seed-cluster bootstrap resamples per topology (one resampling shared by all contrasts), RNG seeded from the SHA-256 of `intron-close-1-v1:<topology>`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over six, two-sided** (three claims in each topology):

| id | quantity | meaning |
|---|---|---|
| G1 | gap_N minus gap_NK | lethality of a failed forecast carries part of the free-running gap |
| G2 | gap_N minus gap_D | the dangerous operations carry part of it |
| G3 | survival(ruptured, CAPN) minus survival(ruptured, N) | matching the prophecy count rescues the free-running ruptured recipient |

**Interval claim (no p-value; met if the 95% bootstrap interval lies wholly inside -1.5 to +1.5 points, as INTRON-RESID-5 and 7):**

* **G4 = gap_DNK.** The chain closes: with the dangerous three suppressed and failure non-fatal, no gap remains in a host that runs every other operation.

**Secondary, with intervals, untested:** gap_N, gap_NK, gap_D; gap_DNK divided by gap_N (the share of the free-running gap left unexplained by the chain); the interaction gap_N minus gap_D minus gap_NK plus gap_DNK; the gap to the capped ruptured recipient (intact minus ruptured CAPN and CAPD); the cap in the D arm (CAPD minus ruptured D); **the accounting of gap_N and gap_D by cause of death** (ruptured minus intact meltdown deaths, failed-forecast deaths, and the remainder, which sum to the gap); births, forecasts, failures and prophecy executed by arm; populations in which each cap bound.

## 5. Readings fixed in advance

* **G1, G2 and G3 supported and G4 met, in a topology:** the chain accounts for the free-running advantage there: the dangerous operations, the lethality of failed forecasts and the prophecy count each carry part of it, and what is left once the first two are removed is not distinguishable from zero in a host that runs the other operations.
* **G4 not met** (a gap beyond 1.5 points remains with the chain removed): something outside the chain carries part of the advantage in the free-running host. The gap_DNK interval and the cause-of-death accounting are then read for what it is.
* **G2 supported, G1 not supported:** the advantage in the free-running host runs through the dangerous operations (meltdown) and the lethality of failed forecasts adds nothing measurable at this size; this does not contradict INTRON-RESID-5 and 7 (where the dangerous operations were suppressed) but limits the weight of the wager in the free-running host.
* **G1 supported, G2 not:** unexpected; reported as it falls.
* The DNK arms may sit at the survival ceiling (the development run shows 100% in the canonical D arms), so G4 met is the ceiling as much as the mechanism; it is stated so, and the share unexplained and the cause-of-death accounting are the informative quantities.
* Nothing here is pooled between topologies.

## 6. Audits

* `regress_close.py`, before and after, in each topology: hybrid, the N and D arms reproduce INTRON-RESID-1's sealed event-log hashes; N arms suppress nothing; D arms skip only the dangerous three and execute none of them; no recipient dies by failed prophecy in NK or DNK, and where the standard arm had no failed forecast of the recipient the NK or DNK arm reproduces its hash; a cap of 10**9 reproduces ruptured N (CAPN) and ruptured D (CAPD); a cap of 0 leaves no prophecy executed; the registered cap leaves at most n_N and n_D; stop digits are 09 and 00; and the interventions bind (NK and DNK differ from N and D in at least one intact and one ruptured recipient each; each cap in at least 3), over 24 seeds, extended up to 72 until the binding conditions hold.
* `replay_close.py`: 48 seeds (36 eligible, 12 ineligible where available) per topology re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* The free-running recipient is one selected host: a natural infection into a vulnerable intron before time 180, one deadline (24 units), one trial design; the interventions act on it alone and not on the ecology. It is not a free-running population (INTRON-SEL-1 and 2 are the population-scale tests).
* NK removes the death and not the stake; the cap is by number reached and n is the intact recipient's realised count (as INTRON-RESID-4, 5 and 7); n is 0 in a large share of populations, where the cap is an exclusion and not a match.
* Closure is shown by interventions that remove, not by measuring the links in an unmanipulated host; the cause-of-death accounting is the unmanipulated counterpart and is secondary.
* The N arms are exactly the free-running host; the D, NK, DNK and cap arms are not: each is a research intervention on one host. "Free-running" means that no family of operations is switched off to isolate a link, not that the host is untouched.
* The development run (DEV_DISCLOSURE.md) saw the direction of the answer before sealing.

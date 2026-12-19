# INTRON-RET-1: are natural introns retained more when they are silent?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file, imported ones included.** The record is a public GitHub commit, not an RFC 3161 timestamp. The author authorised sealing and running on 19 December 2026 (item 4 of the follow-up list), after the development run in DEV_DISCLOSURE.md.

## 1. Question

INTRON-CHANCE-1 (240 populations, 120 time units) found that point mutation creates introns at the uniform rate (excess +0.04 per population [−0.18, +0.27]) and that silent introns are not retained in more hosts than introns the interpreter ignores: the fraction of living hosts carrying an intron was 1.8 points higher with silence, [−1.3, +4.8], not supported. That interval is wide, and one horizon was read. INTRON-SEL-1 and its buffer audit show a silent segment *imposed* on founders pays and that silent genomes' share of living genomes grows to 240 units. What they do not show is whether silence retains the introns a population *forms by itself*.
**Over 240 time units, on five times as many populations, are natural closed introns carried by more living hosts when they are silent than when the interpreter ignores the grammar?**

## 2. What is frozen

* INTRON-CHANCE-1's frozen R5 population experiment: `../cybergothic_intronchance/digit_study.py` (`make_root`, `span_counts`) and the engine in `../cybergothic_intronmech/engine/` (the same files), imported unchanged; INTRON-CHANCE-1's sealed results (used by the gate). This seal pins each of them.
* Added here: `ret_run.py`, `regress_ret.py`, `replay_ret.py`, `analyse_ret.py`, `run_cohort.sh`, this file, `DEV_DISCLOSURE.md`.

## 3. Design

* **Populations:** `make_root(seed)` (36 founders warmed to time 30, half of the survivors killed), unchanged. **Two parser modes forked from one state:** `self` (the engine's grammar: introns silent) and `literal` (the grammar ignored; the same genomes read as ordinary code), the population-level chance baseline. **Follow-up 240 time units**, read at 60, 120, 180 and 240.
* **Seeds:** 1,200 new seeds 209000001 to 209001200. Excluded: development seeds 209099901 to 209099920 and every earlier seed range. Extinct populations are kept; contrasts use populations in which both modes have living hosts at the time read.
* **Not repeated:** INTRON-CHANCE-1's uniform-substitution null (its claim A), and the two other parser modes.

## 4. Registered claims

B_t = mean over populations of (fraction of living hosts carrying at least one closed intron, `self` minus `literal`), in percentage points. 20,000 population-cluster bootstrap resamples, RNG seeded from the SHA-256 of `intron-ret-1-v1`, p = `min(1, 2*(min(#<=0, #>=0)+1)/(n+1))`. **Holm step-down at 0.05 over two, two-sided:** **B120** (the horizon of INTRON-CHANCE-1) and **B240**. **Interval claim (not Holm-tested):** B_t is "small" if its 95% interval lies inside ±3 points. **Secondary, untested:** B at 60 and 180; hosts with an intron, intron spans, living hosts and births by mode and time; extinctions.

## 5. Readings fixed in advance

* **B120 or B240 positive and supported:** silence is associated with retaining naturally formed introns in more hosts, which is the missing selection-side half of "arise and persist" (INTRON-CHANCE-1 found only the arising to be at chance).
* **Neither supported, and both intervals inside ±3 points:** natural introns are not retained more when silent, at a precision that excludes an effect of more than 3 points; the paper's "arise and persist" is then a statement about arising, and the persistence of silent code rests on the imposed-segment evidence (INTRON-SEL-1) alone.
* **Neither supported, an interval wider than ±3:** not shown either way at this size.
* **B negative and supported:** silent introns are retained in fewer hosts than ignored ones. This would be reported at the same prominence.

## 6. Audits

* `regress_ret.py` (before and after): on the first six INTRON-CHANCE-1 seeds, the 120-unit event-log hashes of both modes equal INTRON-CHANCE-1's sealed hashes; the staged readings differ; the modes differ at 240; living hosts never exceed 180.
* `replay_ret.py`: 48 seeds re-run record-identical. Same analyst, same code: reproducibility, not independence.

## 7. Limits, stated now

* One engine (the older hybrid), one warm-up and mutation rate. "Intron" is a closed `60 ... 09` span; the fraction of hosts carrying one is a coarse retention measure (it does not follow a given intron). Introns arrive also by infection and transfer; the measure counts every intron however it arrived.
* A host carrying an intron in the `literal` mode is carrying the same digits read as active code, so the contrast confounds retention with the effect of the code on the host's own survival; it measures the whole effect of silence on the carriage of introns, which is the claim registered.
* The development run saw the direction of the answer before sealing.

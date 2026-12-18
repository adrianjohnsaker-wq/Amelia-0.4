# INTRON-CHANCE-1: how often do introns form by chance, and does silence retain them beyond chance?

**Status: sealed when the git commit adding `SEALED_REGISTRATION_SHA.txt` exists; that file pins the SHA-256 of every frozen file.** As with the other CyberGothic records, the record is a public GitHub commit, not an RFC 3161 timestamp. The wording was not changed from the draft except this status line. A disclosed development run (8 seeds) had shown both created-intron counts close to the uniform expectation; the cohort tests that on fresh seeds.

## 1. Question

R5 reported that silent introns arise by themselves: 29 of 30 hybrid and 30 of 30 canonical populations formed one by point mutation. That count has no baseline. A start `60`, a later stop `09` and a point mutation that completes the pair are not rare in a string of a few hundred digits, so the count may be what blind mutation produces in *any* digit-string ecology, with or without silence.
(Q1) **Do point mutations create introns more often than a uniform random substitution would?**
(Q2) **Are introns retained, per living host, more often when they are silent (parser mode `self`) than when the interpreter ignores the grammar (`literal`, which reads the same genomes as ordinary code)?** The two modes see identical worlds up to the fork, so the literal arm is the population-level chance baseline.

## 2. What is frozen

* The R5 population experiment, unchanged: `digit_study.py` (the viral-stop evidence bundle's copy, SHA-256 pinned in the seal) and the engine in `../cybergothic_intronmech/engine/` (the same nine files; hashes in the INTRON-MECH-1 seal and repeated in this one). Warm-up root (`make_root`: 36 founders, run to t = 30, half the survivors killed), follow-up 120 time units, four parser modes forked from one state.
* Added here (hashes in the seal): `chance_run.py`, `regress_chance.py`, `analyse_chance.py`, `run_cohort.sh`, this file.
* **The new element is the null.** For every single-digit `genome_mutation` event after the fork, the pre-mutation genome is taken and K = 64 uniform single-digit substitutions (uniform position, new digit uniform over the nine others, the engine's own mutation rule when steering is off) are tried. The fraction of these that create an intron span not present before is that event's chance probability p. The expected number of created introns in a population is the sum of p over its mutation events. K = 64 gives an unbiased estimate; its sampling variance is recorded and is small beside the between-population variance.
  The engine's actual mutation is *not* uniform in this world: attractor steering (`steering_mode = 'target'`) can replace the random candidate digit, which is why the observed and uniform counts can differ.

## 3. Design

* 240 new populations, seeds 189000001 to 189000240. Excluded: development seeds 189099901 to 189099908 and every earlier R5, REP and CAN seed. No replacement. Extinct populations are kept and reported.
* Four modes per seed from one forked state: `self` (the engine's grammar: introns silent), `literal` (no grammar), and, as secondaries, `intron_active` and `promoter_open`.
* Outcomes per population and mode: single-digit mutations, created-intron events (a mutation that creates an intron span not present before), expected created events under uniform mutation, living hosts at the horizon, hosts carrying at least one intron, intron spans, births, deaths.

## 4. Registered claims and rules

**Co-primary, two-sided, Holm step-down at 0.05 over two:** 20,000 population-cluster bootstrap resamples, RNG seeded from the SHA-256 of `intron-chance-1-v1`, p as in the other CyberGothic records.

* **A.** Mean over populations of (created-intron events minus expected under uniform mutation), mode `self`. A > 0 supported: point mutation in this world creates introns more often than a uniform substitution would. A < 0 supported: less often. Neither supported: formation is not shown to differ from the uniform rate, and the count of populations that formed an intron is the rate that random mutation gives.
* **B.** Mean over populations in which both modes have living hosts at the horizon of (fraction of living hosts carrying at least one intron, `self` minus `literal`). B > 0 supported: silent introns are retained in more hosts than introns that the interpreter ignores. B < 0 supported: the reverse.

**Secondary (reported with intervals, no multiplicity adjustment):** the same excess for `literal`, `intron_active` and `promoter_open`; the number of populations with at least one created intron in each mode, against the number expected (approximately 1 minus exp(minus expected) per population); mean intron spans per living host; the fraction of founders carrying an intron at the fork; extinct populations by mode.

## 5. Readings fixed in advance

* A not supported and `literal` populations also form introns in most populations: "silent introns arise by themselves" is a base rate of random point mutation in digit strings. It does not show that the ecology is disposed to produce introns, and it is not a finding about silence.
* B > 0 supported: silence is associated with retaining introns beyond what the same worlds do when introns are not silent. That is a selection effect in this engine, shown at the population level, and is the stronger evidence for the paper's "arise and persist" reading.
* B not supported: retention of introns is not shown to depend on silence in this design.
* A > 0 supported: the engine's mutation (with its steering) produces introns above the uniform rate. That would need its own explanation, and is not a finding about introns being favoured.

## 6. Audits

* `regress_chance.py` (before and after the cohort): the loop reproduces `digit_study.run_seed` event-log hashes in all four modes on three seeds; the uniform-null estimator returns 0 for a genome with no `60` and a positive probability for a genome one digit from closing an intron.
* The raw results file is hashed in the report. The reduced data and analysis are public in this directory.

## 7. Limits, stated now

* One engine (the older hybrid), one follow-up length (120 time units after a 30-unit warm-up), one mutation rate. An intron here is a closed `60 ... 09` span; the paper's other uses of "intron" (graft, forced-active) are not tested.
* Introns also arrive by infection and transfer. The created-event count is point mutation only; the retention outcome B counts every intron, however it arrived.
* The uniform null is a statement about the mutation operator on observed genomes, not about evolutionary expectation. A genome that selection has made intron-rich is not a uniform draw; B is what addresses selection.
* Same analyst, same code: replay is reproducibility, not independence.

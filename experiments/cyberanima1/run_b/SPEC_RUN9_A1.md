# CYBERANIMA-1, run 9, amendment A1 (made after run 9 ran and before run 9b)

**Status:** NOT REGISTERED. Written after run 9's test (`run9_b.json`, 2 December 2026, 18:16 UTC) and before any run 9b result. Run 9's SPEC (`SPEC_RUN9.md`) is otherwise unchanged; this amendment changes only the count of reproduction attempts and the seeds.

## 1. The defect

`SPEC_RUN9.md` §2 counts reproduction attempts as births plus population-cap events, and §0 says refusals at the cap are attempts. The engine emits `population_cap` only inside `add_agent` (`legacy_engine.py`, line 204). Reproduction reaches the cap through `fission`, and `fission` returns before `add_agent` when the population is at `max_agents` (180). A refused reproduction at the cap therefore emits nothing and is never counted. The SPEC's operational definition was blind to the mechanism its own §0 describes.

Evidence, in order:

- Run 9's attempts equal its births exactly, in every dose and both worlds (`run9_b.json`: attempts by dose 1,381.27, 1,904.05, 2,992.03, 3,025.92, 3,018.77, identical to births by dose). Run 9 therefore measured births.
- A development check (`probe_cap_check.py`, `probe_cap_check.json`) reran eight run-9 live replicates at doses 1 and 4, with the same seeds and run 9's own functions. The living count was at 180 in a median of 52 percent of intervals over the 32 worlds (range 0 to 69 percent; one world never reached 180). The engine recorded zero `population_cap` events in all 32 worlds.

Run 9's P1 null is therefore a null for births under a ceiling. It is not a test of the accursed share, and it is not evidence against it. The defect was found after P1 had been seen, so run 9b uses fresh seeds.

## 2. The correction

- **Attempts** in run 9b are births, plus `population_cap` events, plus fissions refused at the cap. The refusals are counted by an audit event emitted by a subclass of the engine's world (`BlockCountWorld`, `runb9b_engine.py`). The subclass emits `fission_blocked` when the engine's own condition holds (energy at least 4 and population at `max_agents`), and then calls the engine's `fission` unchanged. No state, scheduling or random draw changes.
- **Non-invasive check (a gate).** Run 9b must reproduce run 9's births, deaths, living counts, snapshots and harvests exactly on seeds 67001 and 67002 at doses 1 and 4. If it does not, the audit event is changing the dynamics, and run 9b is void.
- **Seeds.** P = 69001 + 2r and Q = 69002 + 2r, r = 0 to 63. Run 9 used 67001 onward, and run 10 uses 68001 onward.

## 3. Unchanged

Doses {0.25, 0.5, 1, 2, 4}; delayed feeds at dose 1 with lags {2, 5, 10, 20}; the uncued arm; K = 2,000 intervals; the focus effect (corrected, live minus uncued); the echo E(L); the stock memory rho(L) from the live dose-1 snapshots; the one-sided tests; Holm across the two primaries; the rule for P2 (lags 10 and 20 with rho below 0.05, and the test is not applicable if none qualifies); the determinism rule (live dose 1, replicate 0, repeated) and the invariants.

## 4. Not decided here

- **P2's lag set.** Run 9's stock memory is 0.70 at lag 10 and 0.54 at lag 20, so no lag qualifies under the rule. A lag set in which the memory has decayed would be a new pre-registered choice (for example lags beyond 20). Run 9b keeps the rule as written and reports P2 as not applicable if no lag qualifies. Extending the lags is left to the operator.
- **Population ceiling as a variable.** The ceiling binds in about half of all intervals, in every condition with feeding. Whether the ceiling should be varied is a design question for the operator, not part of this amendment.

## 5. Order of operations

1. This amendment and `runb9b_engine.py` are committed before any run 9b result.
2. `python3 runb9b_engine.py determinism` writes `determinism_b9b.json`. Run 9b's test refuses unless that file passes.
3. `python3 runb9b_engine.py test` writes `run9b_b.json`.

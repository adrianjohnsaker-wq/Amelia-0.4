# CYBERANIMA-1, run 9b (SPEC_RUN9_A2): registered design

**Status: REGISTERED** by the operator on 2 December 2026 ("Run 9b and Step B registered."). The registered run is the GitHub Actions workflow `.github/workflows/cyberanima9b.yml`. It is sealed with RFC 3161 (the bundle `seal9b/RUN9B_BUNDLE.json`) before the run, and the seal is verified before the test. This amendment supersedes the run 9b plan of `SPEC_RUN9_A1.md`, which was never run as a test. Its determinism check ran locally on an earlier driver and is not the registered gate.

## 1. What is asked (philosophy first)

- **The accursed share (Bataille).** Surplus must be spent. Expenditure beyond use is lost, not stored. The prediction: reproduction attempts, which are births plus refusals at the population ceiling, keep rising with dose after the answer (the focus effect) stops rising. The rival is saturation: attempts track the answer and flatten or fall with it. The ceiling is where surplus meets a limit, so the refusals there are the surplus that cannot be spent, and they count as attempts. The ceiling is varied (90, 180, 360) to see the surplus where it binds and where it does not.
- **The haunt (cybergothic).** The partner's trace returns in the recipient's focus and outlives the stock that carried it. The prediction: a trace-specific residual at lags where the stock's memory has gone, above a shuffled-timing feed of the same total. The rivals: a generic energy effect (a delayed feed carries the same energy as a live one, so it can leave a floor with no trace in it, and the shuffled control removes that floor), and a decaying stock (no residual once the stock is gone).

## 2. Design (fixed)

- **Seeds.** P = 69001 + 2r and Q = 69002 + 2r, for r = 0 to 63 (64 replicates). K = 2,000 intervals.
- **Ceilings.** C ∈ {90, 180, 360}, set as the population ceiling (`max_agents`) of each world after creation. 180 is the engine's default. 90 and 360 are half and double it.
- **Live.** For each C ∈ {90, 180, 360} and dose d ∈ {0.25, 0.5, 1, 2, 4}: both directions fed from the partner's harvests of the same interval (15 runs).
- **Delayed.** At C = 180 and dose 1, lags L ∈ {50, 100, 150, 200}: both directions fed from the partner's harvests L intervals earlier, taken from the same replicate's live dose-1 record at C = 180 (4 runs).
- **Shuffled.** At C = 180 and dose 1: at interval k, both directions fed from the live dose-1 record of interval π(k), where π is a permutation of 0 to K−1 seeded by 2P + 12345. The same feeds, in a random order, so the total feed is the same as the live arm's (1 run).
- **Uncued.** At each C ∈ {90, 180, 360}, no feeds (3 runs, the focus baseline at each ceiling).
- **Total:** 23 runs per replicate.
- **Recorded per world and interval:** births, population-cap events, fissions refused at the cap, deaths, the living count, the field snapshot and every harvest.

## 3. Measures

- **Attempts.** Births plus population-cap events plus fissions refused at the cap, summed over both worlds, per replicate and condition.
- **Focus effect.** The corrected forward focus-following rate (run 9's method, with the cross-replicate null within each condition). At each ceiling, C(live, C, d) minus C(uncued, C).
- **Echo.** E(0) = C(live, 180, 1) − C(uncued, 180). E(L) = C(delayed, 180, L) − C(uncued, 180). The shuffled residual S = C(shuffled, 180) − C(uncued, 180), which is the generic energy floor.
- **Stock memory.** rho(L) is the autocorrelation of the field stock across intervals at lag L, computed on the live (180, 1) snapshots, averaged over channels, worlds and replicates, for L in {2, 5, 10, 20, 50, 100, 150, 200}.
- **Surplus.** The share of zone-channel stocks at the cap (2.5), the living count and the share of intervals at the ceiling, by (C, d).

## 4. Tests

All tests are one-sided at α = 0.05, with Holm correction across the family.

- **P1 at C = 90 and at C = 180 (accursed share).** Per replicate, the least-squares slope of attempts on log2(d) over d ∈ {1, 2, 4}. A one-sided t-test that the mean slope exceeds zero.
- **P2 (haunt).** The lags L ∈ {50, 100, 150, 200} with rho-bar(L) below 0.05, identified from the live (180, 1) snapshots before the test. Per replicate, the mean over the qualifying lags of [C(delayed, 180, L) − C(shuffled, 180)]. A one-sided t-test that this mean exceeds zero. If no lag qualifies, P2 is not applicable and is reported as such.
- **Family.** Holm across {P1_90, P1_180} and P2 when P2 is applicable.
- **Control, reported and not gating.** P1 at C = 360, the non-binding ceiling. Attempts there are mostly births, so a positive slope would show growth without refusals.
- **Secondary, reported and not gating.** The focus slope over {1, 2, 4} at each ceiling, the echo curve, S, and the surplus, living and ceiling-share measures by (C, d).

## 5. Verdict rules (fixed now)

- **Accursed share.** Supported if P1_90 and P1_180 both pass Holm. Partly supported if one passes. Not supported otherwise.
- **Haunt.** Supported if P2 passes Holm and is applicable. Not applicable if no lag qualifies. Not supported otherwise. P2 already subtracts the shuffled control, so a generic energy floor cannot pass it.

## 6. Gates (void if any fails)

- **G1, repeat.** A live (180, 1) replicate with seeds 69001 and 69002 repeats exactly: harvests, births, refusals and deaths.
- **G2, non-invasive.** The audit event leaves run 9's trajectories unchanged. At C = 180, on seeds 67001 and 67002 at doses 1 and 4, births, deaths, living counts, caps, harvests and snapshots equal run 9's.
- **G3, ceiling.** At C = 90, over 300 intervals with seeds 69001 and 69002 at dose 4, the living count never exceeds 90 and refusals occur.
- **G4, invariants.** For every run: the living count changes by births minus deaths from interval 2 on; acts equal harvests; digits, zones and foci are in range.

The test refuses to run unless `determinism_b9b.json` passes all four gates.

## 7. Environment and seal

- **Run.** GitHub Actions, `ubuntu-24.04`, Python 3.13 (set up by `actions/setup-python`), numpy 2.5.3 (pinned in the workflow). The engine is `experiments/cybergothic/engine_r7` in this repository, which is byte-identical to the Orange copy except for `PROVENANCE.md`. `CYBERANIMA_ENGINE` points to it.
- **Seal.** RFC 3161 over `seal9b/RUN9B_BUNDLE.json`. The bundle holds the SHA-256 of `SPEC_RUN9.md`, `SPEC_RUN9_A1.md`, `SPEC_RUN9_A2.md`, `RESULTS_RUN9.md`, `runb9b_engine.py`, `runb9_engine.py`, `runb_engine.py`, `runb4_lib.py`, every file of `experiments/cybergothic/engine_r7`, and the workflow `cyberanima9b.yml`. The Sealer is the one GOAL-RESPONSE-3 used, from commit f1875b5 (`drift1a_c1/beacon.py`), unchanged.
- **Order.** (1) This SPEC, the driver and the workflow are committed. (2) A `seal9b.trigger` commit starts the seal, which is committed back. (3) A `run9b.trigger` commit starts the run. The run verifies the seal and the sources, runs the gates, then the test, and commits its outputs.

## 8. What changed, and why (dated)

- **Refusals at the ceiling are attempts.** The run 9 defect is in `RESULTS_RUN9.md` §3. The count now includes fissions refused at the ceiling.
- **The ceiling is a varied condition** (90, 180, 360), as the operator decided on 2 December.
- **Lags 50 to 200, not 10 and 20.** The operator decided that a real test needs longer lags. The values were chosen from run 9's stock memory: it was 0.70 at lag 10 and 0.54 at lag 20, which halves about every 23 intervals between lags 2 and 20. No outcome at these lags had been seen when they were chosen.
- **A shuffled-timing control (S) is new.** It separates a trace from a generic energy floor.
- **Unchanged.** The qualifying rule (rho below 0.05), the one-sided tests, Holm, the focus method and the echo definition.

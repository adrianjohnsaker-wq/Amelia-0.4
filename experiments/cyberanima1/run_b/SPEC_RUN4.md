# CYBERANIMA-1, run 4: a field-feed channel and a focus-following measure

**Status:** written after run 3 and after a feasibility probe on calibration seeds (not test seeds). Fixed in this commit, before any gate or test run. Runs 2 and 3 are unchanged.

## 1. Why a new channel and a new measure

- Runs 2 and 3 coupled the populations through corpse fragments and scored the zone emission with a predictive gain. The zone of each action is set by a random walk on the zone graph (`legacy_engine.py`, movement at 0.62 per action, uniform or zone-number weights). The field plays no part in movement, so zone emissions cannot respond to any feed. Corpses reach zone emissions only indirectly, and the predictive gain was diluted across all symbols (per-replicate SD about 0.0009 bits per action, against effects near 0.0001).
- **Channel (new):** a field feed. Harvests set the focus: an agent with digit 6 takes the richest channel in its zone, digit 9 switches on a low stock, digit 7 repeats the last successful channel, and intake is `min(0.12, stock)` (`assemblage.py`). So a partner's harvest that deposits stock into the recipient's same zone and channel can change the recipient's focus and intake.
- **Measure (new):** a focus-following hit rate. Each recipient action (zone z, focus f) in interval k is a hit if f equals the partner's most recent focus in zone z during interval k − 1. The corrected rate subtracts a cross-replicate null.

## 2. Feasibility probe (calibration seeds 56001 onward; recorded, not gating)

Two replicates, 600 intervals, recipient Q's hit rate against P's last-interval focus:
- Dose 1, live: 0.3396 and 0.3395. Dose 1, uncued: 0.3337 and 0.3315.
- Dose 4, live: 0.3405 and 0.3398. Dose 4 gives no further gain, so the test uses dose 1.

## 3. Channel (fixed)

- At each interval boundary, every field-harvest event of the partner in the interval (zone z, focus f, intake i) is deposited into the recipient's field: `field[z][f] = min(2.5, field[z][f] + i)`. The cap follows the engine's own nourishment rule.
- The corpse channel of runs 2 and 3 is removed in this run.
- **Modes:** *live* (both directions fed); *shuffled* (both directions fed, but each deposit is taken from a random earlier interval of the same replicate's live record, RNG `Random(7 + r)`); *uncued* (no feeds).

## 4. Measure (fixed)

- Recipient symbols: its field-harvest events, one per action, as (zone, focus).
- For a recipient action in interval k with zone z: the partner's last focus in zone z during interval k − 1 (if the partner harvested there). Hit if the focus matches. Hits and eligible actions are counted per replicate, giving the hit rate h.
- **Cross-replicate null.** For replicate r, the null rates are the hit rates of replicate r's recipient against each other replicate's partner (same mode, same interval index). The corrected rate is C = h(r, own partner) minus the mean of the nulls. This keeps the shared zone-by-time profile (run 2 diagnostics) and breaks the specific pairing.
- Forward: recipient Q, partner P. Reverse: recipient P, partner Q.

## 5. Gates (must pass before the test; if one fails, no test is run and the failure is reported)

**Gate 1, synthetic control (seeds 92000 + r, 24 replicates per condition).** Synthetic partner: per interval, Poisson(25) events with uniform zone and focus. Synthetic recipient: with probability q it takes the partner's last focus in the same zone, otherwise a uniform focus. Conditions: q = 0 (null) and q = 0.01 (built). Pass if the null mean C has |mean| < 0.001, and the built mean lies within [0.004, 0.009] with a one-sample t above 4.

**Gate 2, isolated calibration (uncued pairs, seeds 55001 + 2r and 55002 + 2r, 16 replicates).** Pass if the forward mean C satisfies |mean| < 0.0005 and |t| < 2. Without an isolated calibration, a positive or negative rate would be a bias of the null, not a result.

## 6. Test (run only if Gates 1 and 2 pass)

- Seeds: P = 58001 + 2r, Q = 58002 + 2r, r = 0 to 95 (96 replicates, all new).
- Intervals K = 2,000. Modes: live, shuffled, uncued.
- **Primary test.** d_r = C_live(forward) minus C_uncued(forward). One-sided paired test of mean(d) > 0 at alpha = 0.05 (normal approximation to the t distribution, 95 df), with the sign test alongside.
- **Decision.** "Live exceeds uncued on the focus-following measure" if p < 0.05 and mean(d) > 0. Otherwise "not established". Never "absent".
- **Secondary (reported, not gating).** live minus shuffled (forward), the reverse measure (live minus uncued), the hit rates by mode, and the manipulation check (the hit rate in live against uncued).
- **Power.** Reported after the test: the minimum detectable mean difference at 80% power, from the observed SD of d.

## 7. Validity and void rules

Void if determinism fails (replicate 0 live re-run must match the stream hashes) or any invariant fails (acts equal field-harvest events; zone in 0 to 9; focus in 0 to 2; intake non-negative). Gate failures are not results.

## 8. Not in this run

Corpse channels, the predictive-gain measure, delayed feeds, doses above 1, and reverse-direction primary tests. Built-population results only; nothing here makes a claim about the Outside.

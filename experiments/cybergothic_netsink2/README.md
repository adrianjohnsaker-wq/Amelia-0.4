# Net-sink ledger, rebuilt (exploratory, unregistered)

Written 19 December 2026. **Status: a reconstruction, inferred and not the sealed LIFETIME-5/6 module, validated only against the public reduced data.** It is not a confirmatory study and nothing here is registered.

## Why

The paper's expenditure result (R1: fast reversal of supply raises the modelled net sink rate) was produced by an accounting module (`expenditure.py`) that exists only in the disabled `Amelia---Orange` repository. `../cybergothic_netsink/` could only check the result by covariate on the reduced data; it could not decompose the net sink by ledger entry. This directory rebuilds a ledger from the engines in this repository so that the decomposition can at least be attempted.

## What was built

* `ledger_world.py`: the CAN-2/R7 engine's `create_world(seed)` under `CG_TOPOLOGY=canonical` (this world reproduces LIFETIME-6's population scale at 360 time units: roughly 10 to 28 living, 100 to 160 fission births, 60 environment epochs), with every write to `Agent.energy` intercepted by a property and attributed by the calling function: **sinks** (metabolism 0.24 per action, heat, furnace, shrapnel, decoy, ampy feedback, prophecy stake, steering cost, forage fee, salvage), **transfers** (fission, infection, vector steal, prophecy capture), **income** and **death losses**. Net sink is the sum of the sinks. The supply schedule (regime direction reversing every 2, 12 or 48 epochs, or never; with a mirror flag) is a **reconstruction**; the original schedule code was not available.
* `ledger_run.py`, `analyse_netsink2.py`; `results/ledger_256.json.xz` (256 seeds 213000001 to 213000256 x P2, P12, P48, STABLE x 2 mirrors = 2,048 worlds; SHA-256 of the file `619f70f33cf00f9a8b63a484482b69cf607cc6f44ea1b4d2076cdc2e1d84b46a`), `results/ledger_256_analysis.json`, `results/ledger_256_variance.json`; development run `dev/dev_pilot.json.xz` (seeds 213099901 to 213099924). `VALIDATION.md` states what matched and what did not.

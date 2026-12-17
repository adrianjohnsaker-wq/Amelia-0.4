# Long-loop wing: pilot disclosure (exploratory, unsealed, not registered)

**This is an extension of the model and a pilot.** It tests the idea queued in `../cybergothic_mut1/NEXT_WING_DESIGN_NOTE.md`: Land's *long loop*, in which surplus is reinvested into new energy capture and new wiring, as opposed to the engine's local gain g.
Seeds `186299901` to `186299924` (all pilot, 6 to 24 per cell, designed in sequence); nothing here is confirmatory, and the seeds are excluded from any later registration.

## The rule (`loop_world.py`)

After each action, a host with energy above the fission gate (4.0) pays `inv = RHO * (energy - 4)` out of its own energy (the loop is paid for), and
* **capture:** its zone's capture multiplier rises, `Sz[z] += LAM * inv * (1 - Sz[z] / 3)`; `Sz` starts at S0 in every zone and multiplies that zone's intake and renewal caps (as S does in SOLAR-1);
* **wiring:** with probability `min(1, WIRE * inv)` a gate from the host's zone to a random zone it cannot yet reach is added to the graph (from a separate random stream).

`RHO = 0` reproduces the SOLAR-1 harness exactly (`regress_loop.py`, `GATE PASS`: identical counters, actions, clock, agents, matrix and graph on seeds 1 to 3 at S = 1 and 1.5, with capture and wiring switched on but unfunded; RHO > 0 differs).
The investment cost is paid whether or not capture or wiring is on, so `RHO > 0, LAM = 0, WIRE = 0` is **expenditure only**: surplus spent and not reinvested, a control for "the loop is just a tax".

## Pilot 2: survival by S0 (`pilot_results/pilot_tables.md`; canonical = Warp closed, open = one Warp exit)

* **Expenditure only hurts.** Spending the surplus without returning it moved the canonical survival curve right (survival at S0 = 1.2: 0.33 against 0.67 in the control; 12 seeds) and cut births by a third to a half.
* **Capture lowers the supply a world needs.** Canonical, RHO = 0.05, LAM = 0.1: survival 0.58 at S0 = 0.9 and 0.67 at 1.0, against 0.00 and 0.33 in the control; with one exit, LAM = 0.1 saturates the capture multiplier near its ceiling of 3 in every zone and every world persists, even at S0 = 0.9, with 900 births.
* **Wiring lowers it too.** Adding gates (WIRE 0.1 or 1) raised canonical survival at S0 = 1.1 from 0.33 to 1.00, and the gates are random, so some will be Warp exits (the pilot did not track which).
* **Heat.** In the canonical arm with LAM = 0.1, meltdowns were 62% to 71% of deaths at S0 = 1.0 to 1.2 (control 12% to 32%): the loop's capacity arrives with heat. With one exit and LAM = 0.1 the meltdown share stayed at 20% to 33%.

## Where the capture goes (pilot 3)

In the canonical (Warp-closed) arm, endogenous capture concentrates in the Warp furnace: final mean `Sz` is 3.0 in zones 3 and 6 against 1.5 to 2.1 elsewhere (S0 = 1.2, LAM = 0.1; at LAM = 0.01 it is 2.8 and 2.6 against 1.2). With one exit it spreads to every zone.
So on this rule the long loop *builds the furnace* where the surplus accumulates, and closing the exit is what makes it do so.

## Pilot 3: is the loop more than a higher S?

For each capture cell, the same seeds were run on the native engine at a fixed exogenous S equal to the mean capture multiplier the loop realised (24 seeds per cell; `pilot3_summary.txt`).
**The loop did not beat its matched exogenous S.** Canonical, S0 = 1.0, LAM = 0.1: loop survival 0.71, births 253, against 1.00 and 445 at S = 1.58; S0 = 1.2, LAM = 0.1: 0.79 and 409 against 1.00 and 655 at S = 1.83; the other cells are close or favour the exogenous S.
Capture is paid for, and it arrives late and unevenly, so on this crude match the loop's form adds nothing beyond its level. The match is crude: it uses a time-and-world average, extinct worlds included, and not a trajectory.

## What this supports and does not

* The pilot says the long loop on this rule **raises effective S, lowers the S a world needs, concentrates the capture in a closed furnace, and brings heat with it**, and that the unreinvested spending of surplus (expenditure only) does the opposite.
* It does **not** show that the feedback form (surplus building the conditions of more surplus) does anything that a higher exogenous S would not.
* The rule is one of many (saturating capture, no decay, random wiring, one cost fraction); the pilot's constants were chosen by looking.

## Proposed LOOP-1 registration (not drafted; for the owner's decision)

Factor: loop strength (RHO fixed at 0.05; LAM in {0, 0.01, 0.03, 0.1}) x S0 {0.9 to 1.6} x arm {canonical, random closed, random open}; the **expenditure-only** control and a **trajectory-matched exogenous-S** control (the schedule S(t) the loop realised, applied to the native engine) as the inferential core;
claims on S50 shift, meltdown share, and where the capture goes (Warp share of capture); wiring as a second, separate registration. Hard gate: RHO = 0 reproduces the archived engine on seeds 1 to 3 (done here). Fresh seeds; corrected cap diagnostic (the open arm at LAM = 0.1 reaches about 900 agents, below the 1,425 threshold).

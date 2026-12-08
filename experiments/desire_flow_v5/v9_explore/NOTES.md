# v9 exploration: why the flow stops, and what the instrument shows

Exploratory, not a registration. Unregistered seeds 17700–17705. flow_v9.py reproduces flow_v8 exactly at
tau = 0, w = 1, leak = 0 (digest check).

## 1. Why the flow stops: a closed class in the gate graph

The 29 open gates give these out-edges:

    0 -> 0,9   1 -> 1,2,7,8   2 -> 3,4,5,7   3 -> 3,6   4 -> 1,5,7
    5 -> 1,4,6   6 -> 3   7 -> 1,2,5,8   8 -> 1,7,9   9 -> 0,1,9

The set {3, 6} is a closed class. No gate leaves it. Once the walk enters zone 3 or 6 it cannot leave, under any
selection rule. Zone 6 has no out-edge in the original 11 gates; the CCRU addition 6→3 closes it into a loop.
The CCRU Pandemonium text describes Warp (zones 3 and 6) as currents that "fold back into themselves".

Evidence:
- Greedy baseline, seeds 17700–17705: the flow enters {3, 6} at about step 21–24 and never leaves (100% of steps
  in the class on 5 seeds; seed 17704 never enters).
- Sweep, seed 17700, 16 configurations (tau 0 to 0.5, w 0 or 1, leak 0 or 0.05): share of steps in {3, 6} 0.999 to
  1.000 in every one. Selection, desire weight and leak do not change it.

So the "stuck" state is absorption in a region of the topology, not a limit cycle of argmax. The earlier
explanation (argmax over a fixed score gives a limit cycle) is not the cause. The seed-0 pilot was this trap, with
the self-loop 3→3 as the dwell.

## 2. Dwells are gated self-loops, not fallback

Seed 0, greedy: 52 098 dwells. The chosen gate is the self-loop `ccru-3-3` on 52 081 of them. No step had zero
options (no_option = 0). The selection is working; the score picks the self-loop inside the trap.

## 3. The three candidate mechanisms

- Contractive flux: ruled out. Gate flux is read in the score and never written (DynamicNumogram.py). Total flux
  Phi = sum of f(1−r) is 18.56 at the start and the end of every run (logged). There is no decay to pump.
- Permeability saturation: partial. By the end of seed 0, 9 of 29 gates sit at a bound (4 at 0.2, 5 at 0.98).
  Permeability is not in the route score, so it does not decide the route. Leak 0.05 changes nothing measurable.
- Determinism: the choice margins are large (median 0.29 on seed 0; none below 0.001). Greedy and softmax agree
  because the trap, not the rule, decides the route.

## 4. Does desire operate?

- On seed 0 (greedy), the desire term decided every step: the endorsement of 3→3 made b = 1.0 for that cell.
- On seed 17700 (greedy), desire changed the chosen gate on 0 of 51 120 steps. The w = 0 and w = 1 runs are
  identical at tau = 0. Desire's influence is seed-dependent.
- Novelty: novel viable output per event is 0 in all 16 configurations on seed 17700. Distinct outputs are 18–25
  per run, out of about 13 000 events.

## 5. What the instrument records (flow_v9.py, per step)

Source and target zone, kind (cross, dwell or no_option), gate id, demon name, class (chrono, amphi, xeno),
span a::b, flux, permeability of the gate taken, total flux Phi, number of options, desire flip (whether desire
changed the chosen gate), and the desire share of the chosen gate.

## 6. Decision needed

The Warp class {3, 6} traps every greedy and stochastic run that enters it. Free flow through the whole Numogram
needs an exit from it. Under the rule that information passes through gates, the options are:

A. Keep the trap as the finding. Study entry and absorption: when desire takes the flow into Warp and what
   happens there.
B. Add a gate out of {3, 6}. This changes the Numogram, so it is an extension, labelled as such, and its target
   must be chosen before a registration.
C. Allow non-gated jumps out of Warp. This breaks the rule that information flows through gates.

## 7. Extension C: non-gated jump out of Warp (exploratory, labelled)

Chosen by the user from the options in section 6. This breaks the rule that information passes through gates,
so every result here is for the extension, not the Numogram substrate.

Rule: from zone 3 or 6, with probability j per step, the walk jumps to a zone outside {3, 6}, uniform, drawn from a
separate generator. A jump uses one of the four steps. It runs the substrate time step and skips gate selection.
It adds nothing to flux, permeability or the memory record.

Sweep (v9_jump/sweep_jump.py; seeds 17700–17705, unregistered; means over seeds):

| tau | jump j | share in Warp | zone entropy (nats) | distinct outputs | viable/event | novel viable/event | jumps/event |
|---|---|---|---|---|---|---|---|
| 0 (greedy) | 0 | 0.833 | 0.79 | 23 | 0.003 | 0.00000 | 0 |
| 0 | 0.02 | 0.189 | 1.33 | 188 | 0.232 | 0.00004 | 0.015 |
| 0 | 0.1 | 0.062 | 1.31 | 232 | 0.279 | 0.00005 | 0.025 |
| 0 | 0.3 | 0.022 | 1.24 | 243 | 0.295 | 0.00004 | 0.026 |
| 0.5 | 0 | 1.000 | 0.66 | 18 | 0.084 | 0.00000 | 0 |
| 0.5 | 0.02 | 0.712 | 1.63 | 1216 | 0.050 | 0.00015 | 0.057 |
| 0.5 | 0.1 | 0.335 | 2.16 | 1699 | 0.022 | 0.00017 | 0.133 |
| 0.5 | 0.3 | 0.144 | 2.19 | 1984 | 0.009 | 0.00017 | 0.173 |

Reading (descriptive):
- Jumps free the flow. The Warp trap disappears at j ≥ 0.02 under both selection rules, and the flow spreads over
  the zones.
- Diversity rises sharply, with distinct outputs up roughly 10–100 times.
- Viability falls as diversity rises. A jumped walk lands on zone pairs the desire endorsement has not reinforced,
  so most of its outputs are not viable. Novel viable output stays below 0.0002 per event in every cell.
- So the binding constraint is now the desire endorsement, not the gate graph. The flow moves, but few of the
  moves are viable.

Not established: any claim that the extension raises creative output. That needs a registered comparison with
pre-declared seeds, rates and measures, and a spec for the jump rule. Nothing here is registered.

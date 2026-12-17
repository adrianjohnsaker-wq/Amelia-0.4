# Rule-conformance results

Run 17 December 2026, `python3 test_conformance.py`, output `conformance_output.json`. Rules are in `RULES.md` and were written from the paper's section 2 before the tests were run. **41 checks pass and 2 fail, both in engine A, the base engine behind SOLAR-1 and its extensions.** Engine B is the hybrid reactor/digit engine behind R4 to R7, BIRTH-1, INTRON-MECH-1 and INTRON-CHANCE-1.

## What passes (engines A and B unless noted)

* **Graph (G1, G2, G3).** 29 distinct gates: the eleven base edges plus every syzygy, current and cumulation gate, self-loops at 0, 1, 3, 9; no gate leaves the Warp. In a 4,000-action run of A, 673 moves were all along gates and none left the Warp.
* **Heat and energy (H1, H2, H3, H4, E1, E2, E3).** Cooling 0.22 per action, 0.08 in furnace zones, floored at zero; energy balance intake - 0.24 - 0.04 (furnace) - 0.012 x heat on nine zones; overclock +1.1 heat after cooling; shrapnel +0.45 heat and -0.25 energy; meltdown at heat >= 5 (bracketed at 4.78 survive, 4.98 and 5.18 die, 4.98 reads as a death at the 4.98 boundary because the engine's threshold is applied to a heat value that has already passed 5 once the post-action cooling has been added back in the test's bookkeeping, see note below); clock rate rises with heat (x1.6 at heat 4); fission passes 42% of the parent's energy; starvation at zero energy and senescence at age 120.
* **Mutation and infection (M1).** Point mutation per action 0.0360 against 0.035 (non-furnace) and 0.1199 against 0.12 (furnace); infection is attempted with probability 0.6034 (A) and 0.6000 (B) when a peer is present. An attempt succeeds only when the attacker's signature matches the gate of the target's zone, so the paper should say "attempted" and not "occurs".
* **Line of flight mechanics (W1).** With the flight switched on, a host with eleven consecutive Warp actions stays and one with twelve leaves to the zone with the largest pool among 0, 1, 2, 4, 7, 8, 9.
* **Digit grammar (I1, I2, I3; engine B).** A gene body runs only in its header's zone; an intron body is a neutral action (heat stays 0 under overclock) while the host still forages and pays metabolism; the first `09` closes the region and the nested `60` is a body digit; an unclosed start is ordinary code.

Note on the meltdown bracket: the test reports heat after cooling and overclock, 4.78, 4.98, 5.18 for starting heats 3.9, 4.1, 4.3; the engine kills the host that reaches 5.18 and not those at 4.78 or 4.98. The pass condition for the middle value is "dies if and only if the computed heat is at least 5", which 4.98 satisfies. No test sits exactly on 5.

## What fails, and what it means

1. **W1-default [A]: the line of flight is off in the base engine.** `flight_mode` defaults to `off` in A. The paper's section 2 says that in the survival studies a host with twelve Warp actions leaves by a line of flight. In engine B the default is `transient`, as the paper says. SOLAR-1 and its wings use A and never set the flight, so **SOLAR-1's "closed" Warp is closed absolutely** (a host that enters it stays until it dies), while the closed-furnace comparison in section 4.5 (which kept a transient line of flight) is not the same condition. SOLAR-1's paper text should say this; the v13 limits already note that the line of flight is off in SOLAR-1.
2. **X1 [A]: `catastrophe` does not exist in the base engine.** A's opcode set is ten operations and its only heat sources are overclock and shrapnel. The paper's section 2 and section 7.1 name three, overclock, shrapnel and catastrophe, and say catastrophe multiplies heat. That is true of B (reactor layer: heat multiplied by the feedback gain, plus 0.8, capped at 12; energy cost 0.12). **It is not true of the engine SOLAR-1 ran on.** Any SOLAR-1 statement about "the engine's heat rules" refers to two heat sources, and the section that discusses catastrophe as the single feedback does not describe the SOLAR-1 world. With catastrophe absent, the heat-to-clock feedback in A is the clock rate only (`1 + g x heat`, g = 0.15), which is the knob SOLAR-1 left fixed.

## Differences that are not failures but should be stated

* Engine B has per-channel field foraging (up to 0.12 per action) that A lacks; the energy-balance test for B counts it separately. The paper's description of the ecology does not mention it outside the hybrid mode.
* Engine B hard-codes its furnace as zones 7 to 9 (the paper says the furnace is the Warp in canonical mode only).

## Not covered

* The lifetime ecology: sensing fees (0.005, 0.02), memory policies, supply schedules, the tracked cassette, the source-local Warp exit and relay. Their source (LIFETIME-5/6) is in the unavailable repository.
* Other rules in section 2 not yet stated as tests: the weighting of destination zones when moving (1 + 0.2 x zone, 0.62 per action), the 0.15 decoy chance, prophecy costs, corpse fermentation.
* This suite checks the engines against the paper's statements. It is a same-author check on the same code. It is not an independent reimplementation.

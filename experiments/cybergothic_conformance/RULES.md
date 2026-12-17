# Rule statements for the conformance suite

Written 17 December 2026 from section 2 of the paper (Draft 8) and the SOLAR-1 and R6 registrations, **before** the tests were run against the code. Each rule is a claim the paper makes about the ecology; `test_conformance.py` checks the archived engines against it. A rule marked [paper] is as the paper states it, [reg] is as a registration states it.

Engines under test: **A** = the archived base engine used by SOLAR-1 and its extensions (`../cybergothic_solar/engine`, canonical topology); **B** = the archived hybrid reactor/digit engine used by R4 to R7, BIRTH-1 and the intron studies (`../cybergothic_intronmech/engine`, the paper's "original hybrid"). The paper's section 2 describes one ecology; the suite reports separately for A and B.

| id | rule | source |
|---|---|---|
| G1 | The Numogram graph has 29 distinct directed gates over zones 0 to 9: eleven base edges plus the syzygy, current and digital-cumulation gates of each zone; self-loops at 0, 1, 3, 9. | [paper] 2 |
| G2 | No gate leads out of the Warp {3, 6}. | [paper] 2 |
| G3 | An agent changes zone only along a gate (apart from a line of flight if one is active). | [paper] 2 |
| H1 | Heat falls by 0.22 on every action, by 0.08 in the furnace zones, and not below zero. | [paper] 2 |
| H2 | Overclock adds heat; shrapnel adds heat and costs energy; the feedback operation (catastrophe) multiplies heat. | [paper] 2 |
| H3 | An agent whose heat reaches 5 suffers a meltdown and dies. | [paper] 2 |
| H4 | Heat speeds the agent's clock (rate rises with heat) and drains its energy (a heat cost per action). | [paper] 2 |
| E1 | Each action costs a fixed metabolism (0.24), with a surcharge in the furnace zones (0.04) and a heat cost (0.012 per unit of heat). | engine statement, SOLAR-1 8 |
| E2 | Fission passes 42% of the parent's energy to the child; it is a transfer and not a loss. | [paper] 2 |
| E3 | An agent with no energy dies of starvation, and one past 120 actions of senescence. | engine statement |
| F1 | Furnace zones are the Warp {3, 6} in the canonical engine and {7, 8, 9} in the hybrid engine; the paper's furnace is the Warp in canonical mode. | [paper] 2 |
| W1 | In the survival studies the Warp has no exit, and a host with twelve consecutive actions in it leaves by a line of flight to the zone with the largest resource pool. | [paper] 2 |
| I1 | A gene is `80 <zone> <body> 09` and its body executes only in the zone named by its header digit. | [paper] 2 |
| I2 | An intron is `60 <body> 09`. While the pointer is inside it the host takes a neutral action: it still forages, pays metabolism and moves, but the digit's operation is suppressed. | [paper] 2 |
| I3 | The first `09` after a start closes the region; nested starts are body digits; a start with no stop is ordinary code. | [paper] 2 |
| M1 | Point mutation rates per action are 0.035 in non-furnace zones and 0.12 in furnace zones; infection with a peer present occurs with probability 0.6. | engine statement |
| X1 | Every heat-raising operation named in the paper's list of dangerous opcodes (overclock, shrapnel, catastrophe) exists in the engine used by the study that cites it. | [paper] 2 and 4.1; [reg] R4-REP, INTRON-MECH-1 |

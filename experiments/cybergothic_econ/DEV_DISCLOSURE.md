# ECON-RET development disclosure

Development seeds 219099901 to 219099940 (40 seeds per mode, disjoint from the cohort 219000001 to 219001000 and the gate seeds 219090001 to 219090008). Pilot script `dev/pilot.py`, outputs `dev/pilot_hybrid.txt` and `dev/pilot_canonical.txt`. The pilot was run before the registration was written, so the registered claims and readings were written with the pilot numbers in view; the registration was not adjusted to chase them.

What the pilot showed (n = 40, unadjusted intervals, noisy, not evidence):
- The harness reproduces INTRON-SEL-1's bare, silent and active arms exactly, and the payload and host arms behave as designed (same-lineage share: natural 2%, same_fb 18 to 28%, foreign_fb 0%; reinjections within a few percent of natural).
- A (interaction): living-host interaction -11.2 [-32.4, 9.4] hybrid and -1.5 [-24.9, 21.7] canonical; entropy interaction -0.16 [-0.42, 0.11] hybrid and -0.44 [-0.82, -0.05] canonical. The canonical entropy interaction was the one interval excluding zero; the pilot is too small to say more, and no reading was chosen from it.
- B (residue or noise): in hybrid, none of random, scramble, living differs from natural on either outcome; in canonical, random and scramble lower entropy against natural (-0.25 [-0.45, -0.06] and -0.20 [-0.40, -0.01]) with living hosts not different. `random - cut` raised entropy in both modes. At this size these are suggestions, not findings.
- The pilot could therefore go either way for B; a null (noise does as well as the dead's code) is a live outcome and is registered as a result in its own right.

Gate: passes in both modes on the eight gate seeds (`regress_ec.py`). Runtime about 4 seconds per seed (eleven arms). The same analyst developed the registration, the pilot and the analysis.

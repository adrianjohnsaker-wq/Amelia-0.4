# GEO-1 development disclosure (1 January 2027)
Status: DRAFT HARNESS AND PILOT ONLY. Nothing is registered, sealed or run as a cohort. Part B only (memory of a shock); parts A (scar) and C (depth) are not built.

Harness: `geo_world.py` (two random shocks killing a fixed fraction, 0.6, of the living at t=60 and t=150; arms differ only in what is returned between the shocks). Pilot: `dev/pilot.py`, seeds 219199901-219199940 (40), both topology modes, outputs `dev/pilot_hybrid.txt`, `dev/pilot_canonical.txt`. Development seeds are not to be reused in a cohort.

Second pilot (1 January 2027): `cut` now switches the return off at t=60, just after shock 1, so all arms are identical to t=60 (52.5 living hybrid, 43.5 canonical). Kill fractions 0.4 and 0.6, 40 seeds (219199901-219199940), both modes: `dev/pilot_{hybrid,canonical}_f{0.4,0.6}.txt`. The first pilot's files (cut from t=0) were removed; their readings are superseded. Intervals are uncorrected bootstrap over seeds, design use only.

Content arms at t=240 (living hosts / entropy, each against random digits): at 0.4 shock-1 dead -2.8 [-6.7, 0.9] / +0.07 and -0.9 [-4.0, 2.0] / -0.10 (hybrid, canonical); survivor code +1.9 and +2.4 hosts; at 0.6 shock-1 dead -0.05 and -1.6 hosts, entropy +0.10 and -0.07. Every content interval spans zero; no arm beats random digits. Held-then-released dead against natural return: hosts +0.1 and +0.9 at 0.4, -0.1 and +1.4 at 0.6; entropy intervals span zero.

Return against cut at t=240: hosts +2.7 [-2.2, 7.3] and +3.7 [-1.4, 9.2] at 0.4; +5.7 [2.1, 8.9] and +3.8 [0.9, 6.6] at 0.6; entropy +0.65 [0.37, 0.90] and +0.66 [0.42, 0.88] at 0.4, +1.00 [0.83, 1.17] and +0.84 [0.60, 1.06] at 0.6. Extinctions by t=240 without return: 13/40 and 7/40 at 0.4, 18/40 and 13/40 at 0.6; with natural return 0/40 in every cell.
No-shock reference: natural minus noshock living hosts -25 to -29, entropy -0.5 to -0.6 at t=240, so the ecology has not recovered its unshocked state by t=240 (a question for part A).
Choice of fraction is not made here.

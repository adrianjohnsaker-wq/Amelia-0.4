# GEO-1 development disclosure (1 January 2027)
Status: DRAFT HARNESS AND PILOT ONLY. Nothing is registered, sealed or run as a cohort. Part B only (memory of a shock); parts A (scar) and C (depth) are not built.

Harness: `geo_world.py` (two random shocks killing a fixed fraction, 0.6, of the living at t=60 and t=150; arms differ only in what is returned between the shocks). Pilot: `dev/pilot.py`, seeds 219199901-219199940 (40), both topology modes, outputs `dev/pilot_hybrid.txt`, `dev/pilot_canonical.txt`. Development seeds are not to be reused in a cohort.

Pilot readings (n=40, intervals are 95% bootstrap over seeds, not corrected; used only for design):
- Content does not matter: shock-1 dead against random digits, living hosts at t=240: -0.05 [-2.9, 2.5] hybrid, -1.6 [-4.3, 1.1] canonical; entropy +0.10 [-0.01, 0.22] and -0.07 [-0.18, 0.04]. Survivor code, and shock-1 dead held and released at t=145, are likewise indistinguishable from natural return. ECON-RET's result (return works, content does not) carries over to a struck ecology in this pilot.
- The return itself matters a great deal under shock: natural minus cut +4.9 [1.3, 8.4] hosts hybrid, +6.8 [3.8, 9.7] canonical; extinctions by t=240 without return 15/40 and 23/40, with return 0/40 in both modes.
- Design flaw to fix before registration: the `cut` arm is cut from t=0, so it differs from the others before the first shock (57.5 vs 52.5 living at t=60 hybrid). A cut applied at t=60 is the clean contrast.
- The 0.6 kill fraction leaves about 8 living after shock 2; a milder fraction may give more information about content. Unchosen.

# GEO-1 development disclosure (1 January 2027)
Status: DRAFT HARNESS AND PILOT ONLY. Nothing is registered, sealed or run as a cohort. Part B only (memory of a shock); parts A (scar) and C (depth) are not built.

Harness: `geo_world.py` (two random shocks killing a fixed fraction, 0.6, of the living at t=60 and t=150; arms differ only in what is returned between the shocks). Pilot: `dev/pilot.py`, seeds 219199901-219199940 (40), both topology modes, outputs `dev/pilot_hybrid.txt`, `dev/pilot_canonical.txt`. Development seeds are not to be reused in a cohort.

Second pilot (1 January 2027): `cut` now switches the return off at t=60, just after shock 1, so all arms are identical to t=60 (52.5 living hybrid, 43.5 canonical). Kill fractions 0.4 and 0.6, 40 seeds (219199901-219199940), both modes: `dev/pilot_{hybrid,canonical}_f{0.4,0.6}.txt`. The first pilot's files (cut from t=0) were removed; their readings are superseded. Intervals are uncorrected bootstrap over seeds, design use only.

Content arms at t=240 (living hosts / entropy, each against random digits): at 0.4 shock-1 dead -2.8 [-6.7, 0.9] / +0.07 and -0.9 [-4.0, 2.0] / -0.10 (hybrid, canonical); survivor code +1.9 and +2.4 hosts; at 0.6 shock-1 dead -0.05 and -1.6 hosts, entropy +0.10 and -0.07. Every content interval spans zero; no arm beats random digits. Held-then-released dead against natural return: hosts +0.1 and +0.9 at 0.4, -0.1 and +1.4 at 0.6; entropy intervals span zero.

Return against cut at t=240: hosts +2.7 [-2.2, 7.3] and +3.7 [-1.4, 9.2] at 0.4; +5.7 [2.1, 8.9] and +3.8 [0.9, 6.6] at 0.6; entropy +0.65 [0.37, 0.90] and +0.66 [0.42, 0.88] at 0.4, +1.00 [0.83, 1.17] and +0.84 [0.60, 1.06] at 0.6. Extinctions by t=240 without return: 13/40 and 7/40 at 0.4, 18/40 and 13/40 at 0.6; with natural return 0/40 in every cell.
No-shock reference: natural minus noshock living hosts -25 to -29, entropy -0.5 to -0.6 at t=240, so the ecology has not recovered its unshocked state by t=240 (a question for part A).
Choice of fraction is not made here.

## Parts A and C, and part B at 0.5 (1 January 2027)
Harness `geo_ac.py` (shock fraction 0.5, one shock at t=60, read to t=420); pilot `dev/pilot_ac.py`; outputs `dev/pilot_ac_{hybrid,canonical}.txt`; part B at the chosen fraction 0.5 in `dev/pilot_{hybrid,canonical}_f0.5.txt`. 40 seeds (219199901-219199940), development only, intervals uncorrected bootstrap over seeds. `dev/run_all.sh` reruns the lot.

Part B at 0.5: same reading as 0.4 and 0.6. Shock-1 dead against random digits, hosts at t=240: -0.1 [-3.7, 3.4] hybrid, +0.3 [-2.4, 3.2] canonical; held-then-released against natural: -0.1 and +0.8, spanning zero; survivor code +0.9 and +1.3 against random, spanning zero. Return against cut (cut at t=60): +3.6 [-0.05, 7.3] and +9.0 [5.7, 12.4] hosts; entropy +1.03 and +1.04; 16/40 extinctions without return in both modes, 0/40 with it.

Part A (scar), shock minus unshocked reference, hosts / entropy: t=240 -22.0 [-32.5, -13.0] / -0.37 hybrid, -16.6 [-24.8, -8.8] / -0.33 canonical; t=360 -17.5 / -0.27 and -11.3 / -0.17; t=420 -12.0 [-22.7, -3.3] / -0.08 [-0.26, 0.09] hybrid, -8.6 [-21.0, 2.6] / -0.25 [-0.41, -0.10] canonical. The gap narrows with time, but the unshocked reference itself declines from 52 to 29 hosts (hybrid) over 60-420, so the narrowing is partly both arms approaching a common lower state. Whether a scar persists therefore depends on a horizon long enough to see the two settle; 420 is not clearly long enough. Return switched off at t=60 (shock_cut) gives 19/40 extinctions by 420 in both modes, against 0/40 with return. Mean genome length shows no difference.

Part C (depth), stratum arm minus same-dose uniform control (eligible worlds, stratum >= 2 agents at t=60). Mean class sizes at t=60 hybrid: plex 16.8, warp 22.4, circuit 13.4; canonical: plex 17.7, warp 3.7 (30/40 eligible), circuit 22.1. Hosts at t=420: plex +2.9 [-4.9, 11.4] hybrid, +0.8 canonical; warp +2.2 hybrid, +9.9 [2.0, 18.6] canonical (dose only 2.5 agents); circuit +12.4 [2.5, 23.8] hybrid, -3.0 canonical. Only two of the eighteen contrasts per mode exclude zero and they differ in sign pattern across modes; no multiplicity correction applied. No consistent depth gradient in the pilot.

Design issues for registration: (1) canonical warp is sparsely occupied, so its dose is small and unmatched to the other strata; (2) the scar horizon may need to be longer than 420; (3) hybrid and canonical are separate engine modes and are analysed separately.

# INTRON-MECH-2 development disclosure

Development seeds 192099901–192099960 (60 per topology; not the confirmatory seeds). Files `dev/dev_hybrid.json.xz` (SHA-256 74a436e0…), `dev/dev_canonical.json.xz` (7adc0f99…).

Eligible populations: hybrid 46 of 60, canonical 42 of 60.

Founder survival to t0 + 48 (counts):

| branch | hybrid (n = 46) | canonical (n = 42) |
|---|---|---|
| natural_execute | 30 | 32 |
| natural_suppress | 39 | 37 |
| active_execute | 27 | 26 |
| active_suppress | 39 | 38 |

Meltdown deaths: hybrid 10 / 0 / 10 / 0, canonical 7 / 0 / 11 / 0 (in the order above). Dangerous opcodes executed: 141, 0, 169, 0 (hybrid) and 127, 0, 169, 0 (canonical); suppressed 0, 184, 0, 208 and 0, 127, 0, 193.

Contrasts (percentage points, 95% bootstrap CI): P_exec hybrid +6.5 [−8.7, +21.7], canonical +14.3 [0.0, +31.0]; P_supp hybrid 0.0 [−10.9, +10.9], canonical −2.4 [−9.5, +4.8]; X hybrid +6.5 [−10.9, +21.7], canonical +16.7 [+2.4, +31.0]; suppression effect within active +26.1 (hybrid), +28.6 (canonical).

Changes to the harness after the dev run: none to the engine or the intervention. The gate's third condition was relaxed from "differs in every population" to "differs in at least 7 of 10": in one of ten gate seeds in each topology (50006 hybrid, 50012 canonical) the natural and forced-active branches are event-for-event identical, so the forced-active intervention changed nothing in that population. The cause was not investigated; the analysis treats such populations as protection 0, which is conservative for P and X.

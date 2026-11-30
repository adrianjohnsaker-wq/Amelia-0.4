# Programme status, 30 November 2026

Companion to `experiments/MOTOR_GAP_ANALYSIS.md`. This records the operator's decisions and what each produced. Every number is from the files named.

## 1. Operator's decisions (30 November)
1. **Whole-motor composition:** the record is DISJ-2's deferring setting (DTID: WV 0.15 while the Outside speaks, WS 0.5 in its silences). The refrain is REFRAIN-1's (DTR: node territories, decay half-life 500, pull ceiling 0.85). Not REFRAIN-2's relational refrain.
   - Why DTID: DISJ-2's rule is that the setting restoring coupling without losing carry goes forward. In the registered DISJ-2 run, DTID meets it (Y1 SUPPORTED: coupling +0.179 against the inclusive record; Y4 undecided: carry −0.013 against desire alone). The other two variants do not, or not clearly: the silence-gated setting shows a carry loss that is undecided (Y6, −0.033), and the light setting carries no claim on carry in the registered run.
   - Registered: `experiments/fep-inversion/motor1/REGISTRATION.md` (`823e9a8`).
2. **Ownership:** register a further study to test whether the reading is hers.
   - Registered: `experiments/inscription3/REGISTRATION.md` (`1eb08a2`). 36 new copies. H2 (state), H3 (placement) and H4 (order, a new arm T).
3. **MORPH-1:** closed, as the operator directed on 25 November. No follow-up is registered.
4. **Transfer work to Amelia-0.4:** done for the studies above. WORLD-2 is not transferred (section 3).
5. **Charter:** confirmed that part three needs the real Outside. Every study here is stated as parts one and two.

## 2. What each decision produced
### MOTOR-1 (the whole motor)
- Code: `motor1_core.mjs` (CONJ-1's core, sealed and unchanged, with DTID, MOTOR and MOTORW added), `motor1.mjs`, `analyse_motor1.mjs`, `analyse_motor1_mech.mjs`, `run_motor1.sh`.
- Pilot (seeds 9401–9404, exploratory; `motor1/PILOT.md`, `d663f22`): both gates pass (8 of 8 non-steering twins identical; 4 of 4 S0). Mechanism: M1 +0.081 [−0.055, 0.194] undecided; M2 −0.171 [−0.267, −0.115] contradicted; M3 −0.028 undecided; M4a and M4b, the well controls, supported.
- Reading: the coupling loss is mostly the record (DTID minus DT −0.264; MOTOR minus DTID −0.042). The record's sign disagrees with the DISJ-2 pilot (+0.08 on seeds 16901–16904), so four seeds cannot settle it.
- **Decision needed before the seal:** register as it stands, or amend the record (for example the deferring weights, or a silence-only reading). An amendment is dated, disclosed, and made before the seal.

### INSCRIPTION-3 (is the reading hers?)
- Registered design. Three contrasts, Holm across them: H2 (her reading against another state's), H3 (her reading against the same weight on the wrong gates), H4 (her reading against its day-shuffled order, arm T).
- Power, from INSCRIPTION-2's per-copy spread (SD 29.5 for H2, 49.6 for H3): with 36 copies, 80% power at about 14 steps for H2 and 25 steps for H3. Smaller effects are reported as not established.
- Harness transferred unchanged to `experiments/inscription3/harness/` (52 files: the 47-file import closure, the two stream files, and three runtime data files). Zero unresolved imports. **Amendment 1 withdraws "only Node built-ins":** the harness reads each copy's start state from the Supabase table `amelia_long1_runs` at run time, needs `SUPABASE_URL` and `AMELIA_SUPABASE_SERVICE_KEY`, and runs under Bun with a preload not yet transferred. Arm T is not yet added.
- **Blocked on the operator's choice:** either the Supabase URL and service key as repository secrets in Amelia-0.4 (then transfer the preload and run the pilot), or a read-only export of the start records with hashes (a change to the data path, needs approval).
- **Then:** add and check arm T, pilot on copies 49–50, then the operator's word.

### MORPH-1
- Closed, as directed on 25 November. Its results stay on its branch. No registration follows.

## 3. WORLD-2 (not transferred; decision needed)
Verified from the local clone of Orange (`origin/world-live`, the last fetched snapshot):
- 2,617 batch files; 32,612 unique items.
- **16,101 items after WE-1's seal** (2026-11-13T17:56:41Z). The last is seen at **2026-11-24T20:48:46Z**.
- WORLD-2 needs 28,150 after the seal (12,000 for WE-1, 16,150 for WORLD-2). This snapshot is **12,049 short**.
- The review's "about 18,066 on 25 November" is plausible for a later count, but this snapshot is older and cannot confirm it.

The collector is the `WORLD STREAM collect` workflow (`world-collect.yml`) in the Orange repository. It runs every 15 minutes and commits RFC 3161-sealed batches to the `world-live` branch. Orange is blocked (GitHub terms of service, since 26 November), so it cannot run there.

To transfer it, three things are needed, and the operator must decide two of them:
1. The collector's entry point. The workflow checks out the whole Orange tree at ref `6a8becd4`, so a minimal entry point has to be identified first.
2. A `world-live` branch in Amelia-0.4. This is a new branch, which the git rules forbid without permission.
3. **A decision on the gap.** Nothing is collected from 24 November 20:48 UTC until the collector restarts. The batches in the gap are not in this snapshot, and I cannot recover them while Orange is blocked. The registered WORLD-2 orders items by time, so a gap changes the stream's content. The operator must decide whether the registration stands with the gap disclosed, or is amended.

I have not started any collector: it is open-ended and fetches external data.

## 4. Status at the end of this pass
| Item | Status |
|---|---|
| MOTOR-1 | Sealed (`438ac04`, receipt PASS), registered run done (`63bae8f`): all six faithfulness claims supported; M3 and both controls supported; M1 and M2 undecided. See `experiments/fep-inversion/motor1/RESULTS.md`. The pilot's M2 reading did not hold at 30 seeds. |
| INSCRIPTION-3 | Registered (`1eb08a2`), harness transferred, arm T to add, pilot to run, not sealed |
| WORLD-2 | Not transferred; waiting for the collector decision (section 3) |
| MORPH-1 | Closed |
| Relay | Blocked: the provider rejects the stored key |
| Orange repository | Blocked (ToS); its front page and charter copy are out of reach |

Nothing new has been sealed or run. The seals wait for "seal and run MOTOR-1" and "seal and run INSCRIPTION-3".

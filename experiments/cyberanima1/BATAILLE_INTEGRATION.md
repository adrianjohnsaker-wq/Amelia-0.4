# Bataille read against CYBERANIMA-1

Integration note · 3 December 2026 · step B sealed 2 December and run 3 December on the hybrid partition; no engine, sealed or result file changed (updated 4 December; reviewed against the code on 4 December, see §7)

**What was read.** The pasted essay, "To operationalise Georges Bataille's concepts within an Alife substrate built on a Numogram core". The registered engine, `experiments/cybergothic/engine_r7`, which the step B workflow sets as `CYBERANIMA_ENGINE`. The step B result, `run_b/run_stepb.json`. The fractured-time dev probe (`dev_fractured.log`: 20,000 ticks, not registered). File references are to those files.

---

## 1. The reading, philosophy first

**Base matter.** Bataille's *informe* (Documents, 1929–30) is not a substance. It is a term that works against form and brings things down out of the categories that idealism gives them. Base materialism names that operation of degradation. The essay turns it into "agents or perturbations". That turn decides what can be tested: an operation can be written as a rule, but an agent has to be built as a thing.

**Restricted and general economy.** A restricted economy measures energy by use, growth and return. A general economy starts from the surplus that cannot be used and must be spent without return: in luxury, mourning, war, cult, games and art (*The Notion of Expenditure*, 1933; *La part maudite*, 1949). The accursed share is the part of a surplus that a system must lose. The essay asks for the Numogram to be the restricted economy and the substrate to be the general one.

**Expenditure as contagion.** Land's line "Nothing is more infectious than the passion for collapse" appears in the Ted Karchive text of *The Thirst for Annihilation*. I saw it in a search excerpt; I have not read the full text. An academia.edu paper on Land quotes it together with "Expenditure is irreducibly ruinous because it is not merely useless, but also contagious". I have not traced that second line to the primary text.

**Gate and flow.** In Deleuze and Guattari's terms, a zone's gate is a territorial code: a flow crosses only where its signature matches. The essay's contagion is a deterritorialising flow. The engine's `gate(z)` is the valve that decides whether the flow holds. This is a reading, not a measurement.

**Memory.** Deleuze's reading of Bergson keeps the past in itself, beyond what is still present as stock. The fractured-time probe asked whether a deposit's trace persists beyond the stock. It does not.

---

## 2. The registered configuration

- **World.** The step B harness builds each world with `make_world` (`stepb_engine.py:142–147`), which calls `pilot_stop_screen.create_world` (`pilot_stop_screen.py:9–14`) through `runb_engine.py:16`. The class is `runb_engine.ActingWorld` (`runb_engine.py:30–40`), a `DigitWorld` that records each act and changes nothing else. `make_world` sets the living-count ceiling as `max_agents` (`stepb_engine.py:144`). The constructor sets vector shedding on (`vector_mode='intact'`, line 12), cargo chosen by experience and archive policy random with learned forecasts (line 12), portable bets, salvage, a temporal hold of 3 and retention 0.85 (line 13), a recovery floor of 8, pulse renewal 0.6, a steering target and feedback gain 1.8 (line 11), and 36 initial agents with genomes up to 512 digits (line 10). The module's docstring calls it "exploratory screening of natural viral encounters". These settings are part of the registered run.
- **Two zone partitions.** The engine's zone sets default to `hybrid` (`topology.py:11`). The B1 workflow (`cyberanima_stepb.yml`) and run 10b's workflow (`cyberanima10b.yml`) set no `CG_TOPOLOGY`; the later workflows (run 10bc, B2 and the B2 probe) set `canonical`. So the population's furnace is {7, 8, 9}, its recycling zones are {1–6}, and its slow zone is {0} (`topology.py:17`). The harness's Warp {3, 6} and Time-Circuit {1, 2, 4, 5, 7, 8} (`stepb_engine.py:25–26`) are the canonical sets. Amelia and the population therefore run on different partitions. Decided by the operator on 4 December: the population uses the canonical partition too. The sealed run (B1) stands as the run it is, on hybrid. The canonical population is proposed as a second registered run, B2 (`run_b/AMENDMENT_B2_CANONICAL.md`), not sealed or run.
- **Energy per act.** Forage from the field, up to 0.12 (`assemblage.py:153`). Intake from the zone's own pool, up to 0.34, with up to 0.08 moved from the twin zone 9−z (`legacy_engine.py:498–504`). Maintenance of 0.24, plus 0.04 in furnace zones and 0.012 per unit of heat (`legacy_engine.py:508`). Maintenance is destroyed.
- **Reserve.** The reactor's pool is `resources[0]`, which is zone 0's pool. Zone-0 agents draw intake from it (`legacy_engine.py:504–505`). Pulses refill it toward 8.0 (`assemblage.py:80–81`). Every act also renews the acting agent's zone pool toward 8.0, by up to 0.30 per act, in every zone (`legacy_engine.py:506–507`); the engine's own comment calls this renewal an input (`legacy_engine.py:499`). So the pools are not closed: they are refilled from outside on every act. Reconstitution spends 4.0 from zone 0's pool (`assemblage.py:114`; default cost `reactor.py:67`).

---

## 3. The claims, checked

### 3.1 Base matter as active, noisy, non-symbolic agents

*Engine has:*
- A non-symbolic base: the field, 10 zones × 3 channels of real-valued stock.
- Symbolic access to that base. The agent's digit picks its harvest channel (`assemblage.py:133–147`).
- Every act passes the symbolic table: `matrix_address(zone, operand)` and the opcode lookup (`legacy_engine.py:53–55`, `514–515`).
- A corrupting op, `corrupt`, which shifts peers' read pointer by 1 plus the acting digit (`reactor.py:155–161`). It is deterministic, not noise. Under `hybrid` it belongs to the AMPY family, which holds every non-syzygy pair whose larger zone is 7, 8 or 9 (`topology.py:22`). In the initial matrix (`reactor.py:29–37`, used at `reactor.py:56`), `corrupt` can appear only in an AMPY cell. Under `hybrid` the AMPY cells are the non-syzygy pairs whose larger zone is 7, 8 or 9, so the initial placement of `corrupt` is tied to the furnace zones. Under `canonical` the families are set by Time-Circuit membership instead, so this tie holds for `hybrid` only. The drift in §3.2 can move `corrupt` to any cell.
- Silent material. Introns (`60 … 09`) and regulatory regions are carried, copied and mutated, but their digits suppress the operation. The default parser is `self` (`digit_world.py:64`; grammar at `digit_world.py:1–8, 24–58`). Gene bodies are read only in the zone their header names (`digit_world.py:56–57`).
- Noise. Genome mutation at 0.12 per act in furnace zones and 0.035 elsewhere (`legacy_engine.py:529–530`).

*Engine lacks:* agents that are not symbolic. Every agent's act goes through the table.

*Reading.* Bataille's base is an operation of degradation. The engine writes that operation as one entry in the 45-cell table (`corrupt`). The base becomes active in the same move that subsumes it. The essay's requirement is resistance to subsumption, and that needs an act that bypasses the table. Adding an agent type does not do it.

### 3.2 Virulence as contagious expenditure through currents and syzygies

*Engine has (registered run, packets on):*
- Same-zone code infection. An agent with a peer in its zone attempts infection with probability 0.6 per act (`legacy_engine.py:527–528`). It succeeds only if the attacker's signature equals `gate(target.zone) % 9` (`legacy_engine.py:317–319`). A success also moves up to 0.2 energy from the target to the attacker (`legacy_engine.py:326–328`). The registered class does not override this: `Assemblage.infect` calls it and adds only the packet (`assemblage.py:232–236`). So direct infection transfers energy and destroys none.
- Packet contagion. After a successful infection, the attacker sheds a packet with probability 0.35 (`assemblage.py:234`). The cargo is the 4-digit motif with the highest mean harvest among those in its genome (`assemblage.py:244–253`). The packet hops to a random neighbour in the Numogram graph, with a time-to-live of 3 (`assemblage.py:261, 264, 296`). It delivers only while the packet's signature equals `gate(z) % 9` for the zone `z` it is in (`assemblage.py:277`), to a random host in that zone other than its donor (`assemblage.py:276`). The donor pays 0.12 to shed, and that energy is destroyed (`assemblage.py:265`). Delivery moves up to 0.1 energy from the host to the donor, or to the zone-0 pool if the donor is dead (`assemblage.py:284–287`).
- The currents. The graph is `BASE_EDGES` plus the syzygy edges z–(9−z), the edges z–|2z−9| and z–gate(z) (`legacy_engine.py:37–41`).
- Syzygies as the infective family. Under `hybrid`, pairs with a + b = 9 belong to the ZINO family, which contains `infect` (`topology.py:22`; `reactor.py:22`). Under `canonical`, only (0,9) and (3,6) are ZINO; (1,8), (2,7) and (4,5) are CHRONO, so the syzygy reading holds for two of the five syzygies. An agent that reads its own zone digit is addressed to its own syzygy (`legacy_engine.py:53–55`).

*Engine lacks:* any signal that lowers a spending threshold. The thresholds present are constants. Decoy needs energy above 0.4 (`reactor.py:141`). Shedding needs at least 0.37 (`assemblage.py:239`).

*The caveat that changes the reading.* The matrix drifts. Each act rewrites one random cell with probability 0.025 (`legacy_engine.py:531–532`; `reactor.py:114–123`), and the new op is drawn from the fourteen ops other than the cell's current one (`reactor.py:118–119`). The harness performs one action per tick (`stepb_engine.py:297–304`; bookkeeping gate G0 passes in `run_stepb.json`). Over a 120,960-tick run that is 120,960 acts, so about 3,024 rewrites, roughly 67 per cell. The syzygy–infection pairing is an initial condition, and it does not last the run. The matrix's novelty is real, but it runs at a constant rate and does not depend on any excess.

*Reading.* The engine's contagion is a flow that crosses valves, costs its donor, and returns energy to a reserve. Nothing in it lowers anyone's threshold to spend. The essay's contagion needs a threshold that the flow lowers, and that state variable does not exist.

### 3.3 The accursed share: surplus routed to sinks, die-offs, erasure

*Engine has:*
- **Costly expenditures.** Decoy (0.3, `reactor.py:141–146`). Catastrophe, which multiplies heat by the feedback gain of 1.8 and adds 0.8, capped at 12, for 0.12 energy (`reactor.py:147–154`). Shedding (0.12). Maintenance on every act.
- **Burning zones.** Under `hybrid`, the furnace zones 7, 8 and 9 carry an extra energy drain of 0.04, slower heat decay (0.08 against 0.22), more mutation (0.12 against 0.035) and a faster clock (base 2.8, against 1.0 elsewhere and 0.8 in the slow zone; the rate also scales with heat and crowding) (`legacy_engine.py:235, 237, 508–509, 529`).
- **Meltdown.** At heat 5 or more, an agent melts down, leaving a shrapnel corpse and dying (`legacy_engine.py:536–540`). With salvage on, 35% of its remaining energy goes into an `ampy_vault`. The cap of 50 applies to the vault's total, not to each death (`assemblage.py:65`). At each pulse the vault is released to the zone-0 pool, up to the level of 8 (`assemblage.py:73–79`). The release event is `ampy_release`, and its field is `energy_to_cthell`.
- **Corpse sink, not a terminal one.** A corpse is filed in its death zone, except that a death in zone 9 is filed in zone 0 (`legacy_engine.py:257`) and a failed prophecy is filed in zone 0 (`legacy_engine.py:274`). The ferment step moves every corpse to zone 0 (`legacy_engine.py:285–288`), where it is fermented and reinjected into hosts in the recycling zones, which are 1–6 under `hybrid` (`legacy_engine.py:281–314`).
- **Archive.** Every corpse is stored with its genome and its harvest experience (`reactor.py:77–84`; `assemblage.py:53–61`). When the population falls below 8 and the zone-0 pool holds at least 4.0, the archive reconstitutes a dead genome with one digit changed (`assemblage.py:83–127`). I searched `engine_r7` for deletions of archive entries (`del`, `pop`, `clear`, `discard`) and found none.

*Measured in the registered run.* Whole-population extinctions, out of 32 pairs per ceiling (the ceiling is the living-count cap, `max_agents`, set at `stepb_engine.py:144`):

| Ceiling | Live | Shuffled | Unfed |
|---|---|---|---|
| 90 | 0 | 4 | 8 |
| 180 | 2 | 1 | 9 |
| 360 | 2 | 1 | 9 |

Feeding, live or shuffled, lowers extinctions against the unfed arm. The place of the feed matters little (2 against 1 at 180). The timing is in the registered output (`rows[*][ceiling].extinct_at`). At ceiling 180 the live arm's two extinctions fall at ticks 12,494 and 31,931, the shuffled arm's one at tick 4,269, and the unfed arm's nine between ticks 8,144 and 110,856. The 360 ticks match the 180 ticks in every arm; the outputs do not record the living maximum, so I have not checked whether the cap of 180 binds. The primary contrast does not pass at 180: C against shuffled has one-sided p = 0.49, U against shuffled p = 0.68, and the Holm decision is false. The feed cap's refusal, measured in this run, is 0.28% of the live feed (mean over the retained live arms; G4 limit 5%; `run_stepb.json`; cap at `stepb_engine.py:336–341`).

*Measured in the dev probe* (20,000 ticks, 78 pairs, not registered; the probe's log and script are not in the repository, so every figure in this list is unverified here):
- Per run in the live arm, removals total 1,368 and additions 1,351 (feed 887, nourishment 463). The two parts sum to 1,350, so one of the three figures is mistyped. The field's total falls from 30 to about 13.
- The share of a deposit still in the field, counting removals only: 0.98 at lag 0, 0.35 at lag 100, 0.04 at lag 1,000, 0.0002 at lag 5,000. The live and shuffled arms match at every lag (|t| ≤ 1.4).
- Trace beyond the stock (the haunt test): H = −0.0002, t = −0.47, p = 0.68. Not supported.

*Erasure, in two kinds.* The field forgets by consumption, as the figures above show. The corpse field evicts its oldest entry at the 500 cap (`legacy_engine.py:251–255`). Reinjection keeps the first 4 digits of a corpse and deletes the rest (`legacy_engine.py:304, 311`). The archive does not forget.

*Reading.* The engine already has the restricted economy's return circuits (reinjection, vault, archive). The essay's accursed share is the part that does not return. In the engine, what does not return is maintenance, the 65% of meltdown energy outside the vault, the energy destroyed by shedding (0.12 a packet), and the energy paid into forecasts and steering (0.05 each; `assemblage.py:223`, `reactor.py:183`). The feed cap refuses field stock, not energy, so it is not in this sum. Each zone's pool is also renewed from outside (§2), so the sink has an input beside it. The essay's sinks, built as described, would have to remove the return circuits. That is a different design, and it needs its own registration.

### 3.4 Excess as the driver of novelty; mutant zones when digital reduction fails

*Engine has:* `digital_root` is total. Every input returns 0–9 (`legacy_engine.py:29–30`). The zone set is fixed at ten. There is no failure branch, so no zone can come from a failed reduction.
- The novelty sits in the table, not in the zones: the matrix drift in §3.2.
- Genome novelty: necrotic mutation of corpses (`legacy_engine.py:290–297`), and one digit changed in archive reconstitution. The registered world runs Assemblage's version, the reconstitution branch of its `pulse` (`assemblage.py:83–127`). That `pulse` overrides the reactor's (`reactor.py:86–112`; its digit change is at `reactor.py:95–99`), which the registered world does not execute.
- Excess is discarded, not used. The cap refuses surplus feed and does not add it (`assemblage.py:206–208`; `stepb_engine.py:336–341`).

*Engine lacks:* mutant zones, and any link from excess to novelty. The essay's mechanism needs a reduction that can fail, and a null to test it against.

### 3.5 Synthesis: "a digital Cthelll"

The essay's loop (excess, novelty, virulence, collapse, reduction) is not one cycle in the engine. The engine has a loop of return: destruction feeds the zone-0 reserve, which funds restoration. The essay names its synthesis "Cthelll" [flag: the essay is pasted, not in the repository; the name is unchecked here], and the engine's release event carries the field `energy_to_cthell` (`assemblage.py:78`). They point at the same loop from opposite sides. The essay wants it to burn without return. The engine has return circuits for what burns.

---

## 4. Corrections to my earlier notes

1. **Remote transfers are on.** I wrote that portable transfers were off in this run. That was wrong. `pilot_stop_screen.py:13` sets `portable_bets=True`, and the step B harness uses that constructor. The fractured-time probe measures removals as writes to the field, so its figures already include remote transfers. The figures stand.
2. **Packet contagion is on.** I had not established this. `pilot_stop_screen.py:12` sets `vector_mode='intact'`.
3. **The reactor pool is not only spent on reconstitution.** Zone-0 agents draw intake from it too (`legacy_engine.py:504–505`). It is zone 0's pool, and pulses, vault releases and zone-0 renewal all refill it toward 8.0.
4. **The Land sentence.** I said it appears in *The Thirst for Annihilation*. The evidence is a search excerpt of the Ted Karchive text. I have not read the full text.

---

## 5. Findings and decisions for the programme (none drafted)

- **Topology (decided 4 December; updated 4 December).** The population uses the canonical partition, as Amelia does (`run_b/AMENDMENT_B2_CANONICAL.md` §2). B1 used hybrid and stands as it is. B2 is the canonical run (`run_b/AMENDMENT_B2_CANONICAL.md`; `run_b/stepb2_engine.py`; `.github/workflows/cyberanima_stepb2.yml`). Its D1 precondition is met: run 10bc on canonical (`run_b/run10bc_b.json`) records `topology: canonical` and `primary_pass: true`. The B2 seal receipt is PASS (`run_b/seal_stepb2/receipt.json`). The B2 run was triggered on 4 December (`run_b/run.stepb2.trigger`), and its result is not yet in the repository.
- **Accursed-share arm.** A registered arm with the return circuits removed (no reinjection, no vault, no archive reconstitution), measured by die-offs at the registered durations. This would test the essay's claim directly.
- **Expenditure contagion.** Needs a threshold-lowering state variable. Nothing exists to measure yet.
- **Mutant zones.** Needs a reduction that can fail, plus a null.
- **Cheap dev check.** Turn `salvage_feedback` off in a dev probe and count extinctions in the unfed arm. That would show whether the vault funds the rescue that holds off die-offs.

---

## 6. Still open

- The full Land text.
- Meltdown, vault and maintenance-death counts for the registered run. They are not in the outputs (`run_stepb.json` has no such keys).
- The B2 result (workflow run 47449879416, canonical partition, `AMENDMENT_B2_CANONICAL.md` §5d). When it lands, B1 and B2 are reported side by side without pooling (the amendment's §5a), and §5 needs a line.
- The dev probe's log and script, which are not in the repository. Until they are, the dev-probe figures in §3.3 are unverified here.

## 7. Review, 4 December 2026

Checked against the code and the registered outputs. Confirmed without change: the references for `digital_root`, `numogram_graph` and `matrix_address`; the 45 cells (`legacy_engine.py:24`) and the 15 ops with their families (`reactor.py:21–26`); the maintenance, decay and mutation terms (`legacy_engine.py:508–509, 527–532`); the vault and its release (`assemblage.py:63–81`); the decoy, catastrophe and corrupt costs (`reactor.py:141–161`); the archive (`reactor.py:77–84`, `assemblage.py:53–61`), where a search found no deletions; the corpse cap and reinjection (`legacy_engine.py:251–255, 304, 311`); the shed threshold of 0.37 and cost of 0.12 (`assemblage.py:38, 239, 265`); the one action per tick (`stepb_engine.py:297–304`); the registered counts and gates (`run_stepb.json`); and the header's claims that the 52 sources of the B1 seal match HEAD and that the result files are unchanged since they were committed.

Corrected: §2 (the world's constructor, class and ceiling; the workflow settings; the per-act renewal of the reserve); §3.1 (the initial placement of `corrupt`); §3.2 (direct infection moves energy to the attacker; the packet gate; the fourteen ops other than the current one); §3.3 (the slow-zone clock; the vault cap; corpse filing; the sink list, which no longer counts field stock; the 0.28% refusal moved to the registered G4; the dev-probe sum of 1,350 against 1,351; the ceiling; the registered extinction timing); §3.4 (the executed reconstitution is Assemblage's, which overrides the reactor's); §4.3 (the line range); §5 (topology decided and run; the draft file is gone, and the workflow is `.github/workflows/cyberanima_stepb2.yml`); §6 (open items).

Flagged, not rewritten, because they are interpretive: §1, "Gate and flow" and "Memory" (readings of Deleuze and Guattari and of Bergson). §3.1, "Reading" (that resistance to subsumption needs an act outside the table). §3.2, "Reading": the contagion as a flow that costs its donor and returns energy to a reserve is partly superseded by the direct-infection transfer above, which goes from target to attacker, so the author should reword it. §3.4 and §3.5 (the essay's mechanism and the two loops). §5, the accursed-share and expenditure proposals.

Not verifiable in this repository: the dev-probe figures (1,368, 1,351, 887, 463, 78 pairs, the decay table, and the haunt test, H = −0.0002); the Land quotations in §1, which the note already flags; the essay's name "Cthelll"; and the Bataille dates in §1 (1929–30, 1933, 1949), which are the standard dates but were not checked against a bibliography here.

The sealed amendment (`AMENDMENT_B2_CANONICAL.md`, in the B2 bundle) cites §3.1 and §3.2 for the statement that the family readings hold for `hybrid`. That remains accurate after these corrections. The amendment has not been edited, since the bundle is sealed.

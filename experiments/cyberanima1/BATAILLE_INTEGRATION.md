# Bataille read against CYBERANIMA-1

Integration note · 3 December 2026 · step B sealed 2 December and run 3 December on the hybrid partition; no engine, sealed or result file changed (updated 4 December)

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

- **World.** The step B harness builds its world with `pilot_stop_screen.create_world` (`pilot_stop_screen.py:9–13`; reached through `runb_engine.py:16` and `stepb_engine.py:428–429`). It sets vector shedding on (`vector_mode='intact'`, line 12), cargo chosen by experience (line 12), portable bets on (line 13), salvage on (line 13), a recovery floor of 8 and pulse renewal 0.6 (line 11), and genomes up to 512 digits (line 10). The module's docstring calls it "exploratory screening of natural viral encounters". These settings are part of the registered run.
- **Two zone partitions.** The engine's zone sets default to `hybrid` (`topology.py:11`), and no workflow sets `CG_TOPOLOGY`. So the population's furnace is {7, 8, 9}, its recycling zones are {1–6}, and its slow zone is {0} (`topology.py:17`). The harness's Warp {3, 6} and Time-Circuit {1, 2, 4, 5, 7, 8} (`stepb_engine.py:25–26`) are the canonical sets. Amelia and the population therefore run on different partitions. Decided by the operator on 4 December: the population uses the canonical partition too. The sealed run (B1) stands as the run it is, on hybrid. The canonical population is proposed as a second registered run, B2 (`run_b/AMENDMENT_B2_CANONICAL.md`), not sealed or run.
- **Energy per act.** Forage from the field, up to 0.12 (`assemblage.py:153`). Intake from the zone's own pool, up to 0.34, with up to 0.08 moved from the twin zone 9−z (`legacy_engine.py:498–504`). Maintenance of 0.24, plus 0.04 in furnace zones and 0.012 per unit of heat (`legacy_engine.py:508`). Maintenance is destroyed.
- **Reserve.** The reactor's pool is `resources[0]`, which is zone 0's pool. Zone-0 agents draw intake from it (`legacy_engine.py:504`). Pulses refill it toward 8.0 (`assemblage.py:80–81`). Reconstitution spends 4.0 from it (`assemblage.py:114`).

---

## 3. The claims, checked

### 3.1 Base matter as active, noisy, non-symbolic agents

*Engine has:*
- A non-symbolic base: the field, 10 zones × 3 channels of real-valued stock.
- Symbolic access to that base. The agent's digit picks its harvest channel (`assemblage.py:133–147`).
- Every act passes the symbolic table: `matrix_address(zone, operand)` and the opcode lookup (`legacy_engine.py:53–55`, `514–515`).
- A corrupting op, `corrupt`, which shifts peers' read pointer by 1 plus the acting digit (`reactor.py:155–161`). It is deterministic, not noise. Under `hybrid` it belongs to the AMPY family, which holds every non-syzygy pair whose larger zone is 7, 8 or 9 (`topology.py:22`). So the corrupting op is tied to the furnace zones. Under `canonical` the families are set by Time-Circuit membership instead, so this tie holds for `hybrid` only.
- Silent material. Introns (`60 … 09`) and regulatory regions are carried, copied and mutated, but their digits suppress the operation. The default parser is `self` (`digit_world.py:64`; grammar at `digit_world.py:1–8, 24–58`). Gene bodies are read only in the zone their header names (`digit_world.py:56–57`).
- Noise. Genome mutation at 0.12 per act in furnace zones and 0.035 elsewhere (`legacy_engine.py:529–530`).

*Engine lacks:* agents that are not symbolic. Every agent's act goes through the table.

*Reading.* Bataille's base is an operation of degradation. The engine writes that operation as one entry in the 45-cell table (`corrupt`). The base becomes active in the same move that subsumes it. The essay's requirement is resistance to subsumption, and that needs an act that bypasses the table. Adding an agent type does not do it.

### 3.2 Virulence as contagious expenditure through currents and syzygies

*Engine has (registered run, packets on):*
- Same-zone code infection. An agent with a peer in its zone attempts infection with probability 0.6 per act (`legacy_engine.py:527–528`). It succeeds only if the attacker's signature equals `gate(target.zone) % 9` (`legacy_engine.py:317–319`).
- Packet contagion. After a successful infection, the attacker sheds a packet with probability 0.35 (`assemblage.py:234`). The cargo is the 4-digit motif with the highest mean harvest among those in its genome (`assemblage.py:244–253`). The packet hops to a random neighbour in the Numogram graph, with a time-to-live of 3 (`assemblage.py:261, 264, 296`). It delivers only to a host in its zone whose gate matches (`assemblage.py:275–277`). The donor pays 0.12 to shed, and that energy is destroyed (`assemblage.py:265`). Delivery moves up to 0.1 energy from the host to the donor, or to the zone-0 pool if the donor is dead (`assemblage.py:284–287`).
- The currents. The graph is `BASE_EDGES` plus the syzygy edges z–(9−z), the edges z–|2z−9| and z–gate(z) (`legacy_engine.py:37–41`).
- Syzygies as the infective family. Under `hybrid`, pairs with a + b = 9 belong to the ZINO family, which contains `infect` (`topology.py:22`; `reactor.py:22`). Under `canonical`, only (0,9) and (3,6) are ZINO; (1,8), (2,7) and (4,5) are CHRONO, so the syzygy reading holds for two of the five syzygies. An agent that reads its own zone digit is addressed to its own syzygy (`legacy_engine.py:53–55`).

*Engine lacks:* any signal that lowers a spending threshold. The thresholds present are constants. Decoy needs energy above 0.4 (`reactor.py:141`). Shedding needs at least 0.37 (`assemblage.py:239`).

*The caveat that changes the reading.* The matrix drifts. Each act rewrites one random cell with probability 0.025 (`legacy_engine.py:531–532`; `reactor.py:114–123`), and the new op is drawn from all fifteen. Over a 120,960-tick run with one act per tick, that is about 3,000 rewrites, roughly 67 per cell. The syzygy–infection pairing is an initial condition, and it does not last the run. The matrix's novelty is real, but it runs at a constant rate and does not depend on any excess.

*Reading.* The engine's contagion is a flow that crosses valves, costs its donor, and returns energy to a reserve. Nothing in it lowers anyone's threshold to spend. The essay's contagion needs a threshold that the flow lowers, and that state variable does not exist.

### 3.3 The accursed share: surplus routed to sinks, die-offs, erasure

*Engine has:*
- **Costly expenditures.** Decoy (0.3, `reactor.py:141–146`). Catastrophe, which multiplies heat by the feedback gain of 1.8 and adds 0.8, capped at 12, for 0.12 energy (`reactor.py:147–154`). Shedding (0.12). Maintenance on every act.
- **Burning zones.** Under `hybrid`, the furnace zones 7, 8 and 9 carry an extra energy drain of 0.04, slower heat decay (0.08 against 0.22), more mutation (0.12 against 0.035) and a faster clock (base 2.8 against 1.0) (`legacy_engine.py:235, 508–509, 529`).
- **Meltdown.** At heat 5 or more, an agent melts down, leaving a shrapnel corpse and dying (`legacy_engine.py:536–540`). With salvage on, 35% of its remaining energy goes into an `ampy_vault`, capped at 50 (`assemblage.py:63–70`). At each pulse the vault is released to the zone-0 pool, up to the level of 8 (`assemblage.py:73–79`). The release event is `ampy_release`, and its field is `energy_to_cthell`.
- **Corpse sink, not a terminal one.** Corpses collect in zone 0 (`legacy_engine.py:257, 274, 286`), are fermented, and are reinjected into hosts in zones 1–6 (`legacy_engine.py:281–314`).
- **Archive.** Every corpse is stored with its genome and its harvest experience (`reactor.py:77–84`; `assemblage.py:53–61`). When the population falls below 8 and the zone-0 pool holds at least 4.0, the archive reconstitutes a dead genome with one digit changed (`assemblage.py:83–127`). I searched `engine_r7` for deletions of archive entries (`del`, `pop`, `clear`, `discard`) and found none.

*Measured in the registered run.* Whole-population extinctions, out of 32 pairs per ceiling:

| Ceiling | Live | Shuffled | Unfed |
|---|---|---|---|
| 90 | 0 | 4 | 8 |
| 180 | 2 | 1 | 9 |
| 360 | 2 | 1 | 9 |

Feeding, live or shuffled, lowers extinctions against the unfed arm. The place of the feed matters little (2 against 1 at 180). These are the summary counts; I have not checked the timing of each extinction. The primary contrast does not pass at 180: C against shuffled has one-sided p = 0.49, U against shuffled p = 0.68, and the Holm decision is false.

*Measured in the dev probe* (20,000 ticks, 78 pairs, not registered):
- Per run in the live arm, removals total 1,368 and additions 1,351 (feed 887, nourishment 463). The field's total falls from 30 to about 13.
- The feed's cap refuses 0.28% of the live feed (`stepb_engine.py:336–341`; the registered G4 mean, against a limit of 5%).
- The share of a deposit still in the field, counting removals only: 0.98 at lag 0, 0.35 at lag 100, 0.04 at lag 1,000, 0.0002 at lag 5,000. The live and shuffled arms match at every lag (|t| ≤ 1.4).
- Trace beyond the stock (the haunt test): H = −0.0002, t = −0.47, p = 0.68. Not supported.

*Erasure, in two kinds.* The field forgets by consumption, as the figures above show. The corpse field evicts its oldest entry at the 500 cap (`legacy_engine.py:251–255`). Reinjection keeps the first 4 digits of a corpse and deletes the rest (`legacy_engine.py:304, 311`). The archive does not forget.

*Reading.* The engine already has the restricted economy's return circuits (reinjection, vault, archive). The essay's accursed share is the part that does not return. In the engine, what does not return is maintenance, the 65% of meltdown energy outside the vault, the refused cap, and the energy destroyed by shedding. The essay's sinks, built as described, would have to remove the return circuits. That is a different design, and it needs its own registration.

### 3.4 Excess as the driver of novelty; mutant zones when digital reduction fails

*Engine has:* `digital_root` is total. Every input returns 0–9 (`legacy_engine.py:29–30`). The zone set is fixed at ten. There is no failure branch, so no zone can come from a failed reduction.
- The novelty sits in the table, not in the zones: the matrix drift in §3.2.
- Genome novelty: necrotic mutation of corpses (`legacy_engine.py:290–297`), and one digit changed in archive reconstitution (`reactor.py:95–99`, with the same rule in Assemblage's pulse, `assemblage.py:83–127`).
- Excess is discarded, not used. The cap refuses surplus feed and does not add it (`assemblage.py:206–208`; `stepb_engine.py:336–341`).

*Engine lacks:* mutant zones, and any link from excess to novelty. The essay's mechanism needs a reduction that can fail, and a null to test it against.

### 3.5 Synthesis: "a digital Cthelll"

The essay's loop (excess, novelty, virulence, collapse, reduction) is not one cycle in the engine. The engine has a loop of return: destruction feeds the zone-0 reserve, which funds restoration. The essay names its synthesis "Cthelll", and the engine's release event carries the field `energy_to_cthell`. They point at the same loop from opposite sides. The essay wants it to burn without return. The engine has return circuits for what burns.

---

## 4. Corrections to my earlier notes

1. **Remote transfers are on.** I wrote that portable transfers were off in this run. That was wrong. `pilot_stop_screen.py:13` sets `portable_bets=True`, and the step B harness uses that constructor. The fractured-time probe measures removals as writes to the field, so its figures already include remote transfers. The figures stand.
2. **Packet contagion is on.** I had not established this. `pilot_stop_screen.py:12` sets `vector_mode='intact'`.
3. **The reactor pool is not only spent on reconstitution.** Zone-0 agents draw intake from it too (`legacy_engine.py:504`). It is zone 0's pool, and pulses, vault releases and zone-0 renewal all refill it toward 8.0.
4. **The Land sentence.** I said it appears in *The Thirst for Annihilation*. The evidence is a search excerpt of the Ted Karchive text. I have not read the full text.

---

## 5. Findings and decisions for the programme (none drafted)

- **Topology (decided 4 December).** The population uses the canonical partition, as Amelia does. B1 (sealed and run) used hybrid and stands as it is. B2 is the canonical run, proposed in `run_b/AMENDMENT_B2_CANONICAL.md` with drafts `run_b/stepb2_engine.py` and `run_b/DRAFT_cyberanima_stepb2.yml`. Not sealed, not run. Open for the operator: the D1 precondition on the canonical partition, and whether the hybrid dev evidence is re-measured first.
- **Accursed-share arm.** A registered arm with the return circuits removed (no reinjection, no vault, no archive reconstitution), measured by die-offs at the registered durations. This would test the essay's claim directly.
- **Expenditure contagion.** Needs a threshold-lowering state variable. Nothing exists to measure yet.
- **Mutant zones.** Needs a reduction that can fail, plus a null.
- **Cheap dev check.** Turn `salvage_feedback` off in a dev probe and count extinctions in the unfed arm. That would show whether the vault funds the rescue that holds off die-offs.

---

## 6. Still open

- The full Land text.
- Meltdown, vault and maintenance-death counts for the registered run. They are not in the outputs.
- Per-pair extinction timing.
- The B2 decisions in `AMENDMENT_B2_CANONICAL.md` §5.

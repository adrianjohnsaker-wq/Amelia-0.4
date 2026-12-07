# A1–A4 retrospective replay registry — 7 December 2026
The four studies and their outcomes predate this entry. The original plans were locally fixed, not independently publicly preregistered. This record cannot make their prior outcomes prospectively registered. A plan for this same-code verification was saved before the full 120-seed replay, after four disclosed feasibility replays.
## Reproduction result
All 120 regenerated seed-summary JSON files were byte-identical to their respective archived files: A1 30/30, A2 30/30, A3 30/30 and A4 30/30. This is same-code reproducibility of saved summaries, not a second implementation or a complete event-ledger replay. The environments are separate from live tablet Amelia and use the older hybrid rules.
Replay evidence archive SHA-256: `1634c0f7dd53e9737fe6742ba12e38a396fe4fd408eff99526ae282055d5efa7`. The archive is preserved with the project owner; it is not represented as publicly downloadable by this registry.
## Plan
# CyberGothic A1–A4 replay plan

Prepared 2026-12-07T23:22:32.532997+00:00 before the full replay.

The four original studies are already observed; this is a prospective verification plan, not prospective registration of their outcomes. One archived seed per study was rerun successfully as a disclosed feasibility check before this plan.

Execute the unchanged archived runner with PYTHONHASHSEED=0 and Python 3.12.16. Replay all original seeds, with no replacements, then compare each regenerated seed file byte-for-byte and as parsed JSON against the retained result. Report missing, failed and unequal seeds; no aggregate success unless all expected files match.

| Study | Runner | Fixed replay seeds |
| --- | --- | --- |
| A1 | first_pass/experiment.py | 25001–25030 |
| A2 | second_pass/performance.py | 27001–27030 |
| A3 | current/temporal_study.py | 28001–28030 |
| A4 | current/portable_study.py | 30001–30030 |

The source manifest was checked with 70/70 matching files. The LIFETIME-6 source seal was checked with 69/69 matching files. These archived programs are independent of tablet Amelia; results cannot be described as live tablet runs.

Input archive SHA-256:
- AMELIA_CYBERGOTHIC_ASSEMBLAGE_CODE_2026-11-14.zip: 9a125777fae8ca91e8136540d63b81438346dd1ab901f6fa223499dd1fd931b7
- AMELIA_CYBERGOTHIC_ASSEMBLAGE_EVIDENCE_2026-11-14.zip: 6ee562286ec143f897610c416bea2ff2e0918a3bfdeed5f92c523b48162516e0
- LIFETIME6_COMPACT_EVIDENCE_2026-11-24.zip: e4daf1f3a9f8de707953dcad1e4860b64187274c48e1538d1bd567fdf0b43cbf

## Aggregate results
```json
[
  {
    "study": "A1",
    "expected": 30,
    "byte_identical": 30,
    "failures": []
  },
  {
    "study": "A2",
    "expected": 30,
    "byte_identical": 30,
    "failures": []
  },
  {
    "study": "A3",
    "expected": 30,
    "byte_identical": 30,
    "failures": []
  },
  {
    "study": "A4",
    "expected": 30,
    "byte_identical": 30,
    "failures": []
  }
]

```
## Original locally fixed plans

### A1: archived plan, SHA-256 b53793755c64f98c6c64152b5103016987acf988b7b05780f65fe152e53fe080

# Cybergothic assemblage: fixed fresh-seed study

The aim is to develop necrotic recovery, viral circulation, temporal attraction and runaway feedback as interacting ecological processes. This is a separate Python prototype and does not connect to Amelia Orange or her live database. Six exploratory seeds (24001–24006) were inspected before fixing this study; outcome seeds 25001–25030 have not been examined. This is a locally time-stamped plan, not independent public preregistration, and it follows model development informed by the exploratory runs.

## Environment and agents

The prior 29-gate reactor, 45 mutable matrix addresses, local clocks, Θ = 12 transient flight and genome execution remain. In addition, every agent's currently executed digit controls an embodied three-channel nutrient focus: instructions can retain or rotate focus, sense local supplies at a cost, or recall a previously productive focus. The same digit also participates in the existing matrix interpreter. Nutrient stocks are finite and renewed by an exogenous changing environment; agents compete for them. The external environmental random generator is separate from agent RNG and its state is checkpointed. Its channel transitions are directionally correlated and reverse at environment epoch 20. The future is generated only at the scheduled reveal; agent policies consult current and previously observed states, not the environment RNG.

Added mechanisms are: (1) reconstitution chooses the most productive recorded source among three randomly sampled corpse records, where past productivity means realized nutrient harvested per forage; the control selects the first of the same kind of sample; (2) a successful direct infection can shed an energy-costed code packet that travels along existing gates and, on matching a host gate, inserts its code at the host's instruction pointer; (3) a local observed-transition history commits a paid forecast of the next nutrient regime, scored against the last observed signal in the same windows; (4) a portion of a meltdown victim's remaining energy goes into a bounded Cthell vault and may later fund reconstitution, reducing the need for external reactor renewal. None of these choices is treated as evidence of literal foreknowledge or independent intelligence.

## Design

Thirty fresh seeds, 25001–25030, begin with 36 founders and a 30-model-time-unit warm-up. The warm-up retains all material under a million-digit guard; the study aborts if any active, historical or archival genome exceeds the post-fork 512-digit cap. The living-ecology study applies the same partial shock to every root by killing alternating agents in sorted-ID order, then forks the entire state and RNG into seven 180-unit branches:

| Branch | Archive selection | Forecast | Travelling vectors | Meltdown salvage |
| --- | --- | --- | --- |
| Full assemblage | guided | learned | intact | on |
| No vector | guided | learned | off | on |
| No salvage | guided | learned | intact | off |
| Neither | guided | learned | off | off |
| Shuffled vector | guided | learned | shuffled | on |
| Last-signal forecast | guided | persistence | intact | on |
| Earlier-policy control | random | persistence | off | off |

All branches retain direct local infection, ordinary splicing, corpse recycling and internal local-sum bets; "earlier-policy" runs in the new changing environment and is not the exact previous model. Vector shuffling preserves the digits and their ancestry tags but changes their order before emission. The same energetic rules apply, although interventions change later encounter opportunities and realized costs. The four on/off vector/salvage branches permit an exploratory interaction contrast.

In a separate set of branches from the same pre-shock roots, every living agent is killed. Compare random archive selection, guided selection, guided selection with each recalled genome's order shuffled, and deletion of both accessible archive and active corpse banks. Shuffling preserves the digit multiset and its ancestry tags before the same one-digit mutation. All three archive conditions use the same eight-host recovery floor, initial pool, external renewal rule, forecast and vector settings. The event ledger is not erased. Retained material, food availability, external input and reactor energy are reported.

## Measures fixed before fresh outcomes

The six paired contrasts below use 10,000 seed-level bootstrap resamples and 99.1667% percentile intervals, allocating a 5% family-wise error budget by Bonferroni across six comparisons:

1. Living ecology: full minus earlier-policy agent-time.
2. Complete-loss recovery: guided minus random archive, total nutrient harvested.
3. Living ecology: full minus no-vector, total nutrient harvested.
4. Living ecology: full minus no-salvage agent-time.
5. In full branches, learned minus last-signal forecast accuracy over the same prospectively committed, completed observation windows, calculated per seed.
6. Complete-loss recovery: guided minus order-shuffled archive, total nutrient harvested.

Also report seed-level action-normalized nutrient intake, final population, occupied time and zone coverage; costs and energy transfers; numbers of packets, infected hosts and first subsequent host digit executions; archive sources, reconstitutions and natural fissions; events before and after the environmental reversal; and the vector-by-salvage interaction. These secondary outcomes and comparisons are exploratory. Zero-population arms contribute zero resource harvest and agent-time. Forecasts whose window extends beyond the observation horizon are censored. Forecast success is not a retrocausality test.

All branches in a seed experience the same proposed exogenous environmental sequence, but accepted nutrient input differs with unoccupied stock capacity and uptake. Reconstitutions pay four virtual units each; forecast commitments and vector shedding also cost energy. Field uptake and birth counts need not be matched after a branch diverges. The setup is explicitly designed to determine what these particular modeled mechanisms do, not to establish the metaphysical status of esoteric concepts. Independently regenerate selected event and state histories and audit archive provenance, code insertion, energy movement and commitment-before-reveal.

## Fixed code SHA-256

```
e7514c3fb71e6fd231926c0c1de1dbc488b04bd2808b5a7dd0db95e57a88bfec  legacy_engine.py
4b5ce68032f7fdf8bcb3675d10fe4fb4b1b825443494a44c87555eb0e0849eb7  reactor.py
5a1641b831826ced59d710fc9bb3efe95053770a9e735bbf909d9ed38864963c  storage.py
812a689f0b7e75933e5f716b12479eb950e524b7c368c057de17e6748e9e1cff  study.py
2845e584b8080e88dceef26d2fbf29350178bb4503962fb49ecf5ae806eb0cd0  assemblage.py
9010b854a5b11c82f29e379e287a15c13126f1a958c05d44db309d6ec064ebf1  experiment.py
d444f44882af000c30f44d6bbbdbeb564a273c6774926f7b2ee95ef7b9c27d39  test_assemblage.py
d62ddd8ffd2f53653a77a9fc069ff310eeff514fdf8a769503ce66cdac6de140  cli.py
1391c0d21d4cac87fad3f7c5d800358ca8918c377f42a5a7ee0a78d25352a8c5  cloud_sync.py
9a2caa1178472c12ce0f8b63af7dd501ce3851378351c2ee3a87fa0b5f65125d  isolated_supabase_setup.sql
```


### A2: archived plan, SHA-256 66cd6bcf2d85d2f1cd816b6e1b5b00408d97927be2bb09473f69946fc08fa404

# Second pass: living code, anticipatory orientation and the necrotic portfolio

The first fresh-seed study showed that the learned environmental forecast surpassed a last-signal forecast in the modeled environment, while neither archive productivity ranking nor travelling code packets had a clear primary effect on population-wide nutrient uptake. It also showed that meltdown energy could be diverted to the Cthell vault. In response, this version develops three mechanisms before testing them again:

- A host records short executable fragments alongside the nourishment obtained while they were active. A packet may carry a fragment with a high recorded past yield, selected from the donor's **current** genome; the pointer control uses the fragment at the current instruction pointer. A shuffled-cargo control preserves that selected fragment's digit and ancestry multiset.
- A remembered forecast can orient its living host for three subsequent forage actions after the future environmental event is revealed; each oriented action costs 0.01 energy. Both learned and last-signal arms receive the same rule. The commitment still precedes the reveal and has no future input.
- A necrotic portfolio samples five archived code records and scores their past channel-specific forage against current local stock and the living population's channel coverage. Random, simple productivity-ranked, and portfolio-selected but order-shuffled controls retain the same archive and energy rules.

The first pass used 30 seeds 25001–25030. Six further development seeds 26001–26006 were inspected before this plan; outcome seeds 27001–27030 have not been examined. This is a locally fixed fresh-seed follow-up, not an independently witnessed preregistration. Parameter selection is informed by the exploratory results, and all claims remain about this implemented model. All research remains separate from Amelia and her live database.

## Shared setup

Thirty fresh populations warm for 30 model-time units, retaining the 29-gate graph, Θ = 12 flight, asynchronous clocks and finite three-channel environment. All subsequent branches share each root's complete state and RNG; retained material must fit the 512-digit cap before it is applied after the fork. For the living-ecology comparison, alternating sorted living IDs are killed as the same shock before branching, and each branch runs 180 further model-time units. The correlated environmental signal reverses direction at epoch 20; its private RNG is not read by the agents' forecast routine. Earlier commitments pending at the fork remain pending.

The seven living arms are: advanced (portfolio archive, learned forecast, experienced vectors, salvage, three-action orientation); pointer-cargo only; shuffled-cargo only; last-signal forecast only; no orientation only; no salvage only; and an earlier-policy control (random archive, last signal, no vectors or salvage, no orientation). Direct infection, ordinary splice, active corpse recycling, local-sum bets and the same upper limits remain in every branch. Comparisons include the intervention's effect on future population and opportunities; realized actions, costs and inputs can diverge.

For complete-loss recovery, all living agents are killed in each matched branch, then the archive policies are portfolio, random, productivity-ranked, portfolio with recalled digit order shuffled, and an emptied archive/corpse bank. Other mechanisms use advanced settings, the same eight-host recovery floor, same starting resources and same renewal rules. Archive shuffling occurs before the usual one-digit mutation and keeps digit counts and ancestry together. The empty bank retains the event record, but no recoverable archive material.

## Fixed contrasts

The following six paired-seed contrasts use 10,000 bootstrap resamples and Bonferroni 99.1667% percentile intervals (0.05 divided across six tests):

1. Living ecology: advanced minus pointer-cargo control, total nutrient harvested.
2. Living ecology: advanced minus shuffled-cargo control, total nutrient harvested.
3. Complete-loss recovery: portfolio minus random archive, total nutrient harvested.
4. Complete-loss recovery: portfolio minus shuffled-portfolio archive, total nutrient harvested.
5. Living ecology: learned minus last-signal forecast, total nutrient harvested.
6. Living ecology: external reactor renewal in the no-salvage arm minus that in the advanced arm; positive means less external renewal when salvage is enabled.

Pre-specified secondary descriptions include agent-time, final living agents, extinctions, consumed versus proposed resources, archive births and ordinary fissions, total and action-normalized intake, recovered and released meltdown energy, vector infections and their per-seed mean intake at the next observed host action, number of eligible or missing observations, and learned versus last-signal hits over the same completed windows. The recipient-action analysis conditions on contact and survival and is not a randomized host-level trial. The advanced-versus-earlier-policy total effect and prediction-controlled environmental performance are exploratory. Intervals do not establish equivalence when they cross zero. All external and endogenous energy inputs are reported separately; lower external reactor renewal may reflect differing downstream demand.

Three selected fresh branches and their available logs will be independently regenerated, with code provenance and energy paths audited. SQLite restart and local simulated cloud-contract tests must pass. The supplied Supabase adapter remains untested against a live isolated project and never points at Amelia's project in this study.

```
e7514c3fb71e6fd231926c0c1de1dbc488b04bd2808b5a7dd0db95e57a88bfec  legacy_engine.py
4b5ce68032f7fdf8bcb3675d10fe4fb4b1b825443494a44c87555eb0e0849eb7  reactor.py
5a1641b831826ced59d710fc9bb3efe95053770a9e735bbf909d9ed38864963c  storage.py
812a689f0b7e75933e5f716b12479eb950e524b7c368c057de17e6748e9e1cff  study.py
1f05b457416853fd2461675763fa7cb90cccb96dce8ccbaf0ad1fa5a3676f37d  assemblage.py
c141b4db4147ca8d2545fa2b12cb543ca78053dbedc73197ab7b12565da21cea  experiment.py
70a6f2afbb1dcefc7967048f21df12319c2442344cf371938e86acfe46f31d2a  performance.py
d444f44882af000c30f44d6bbbdbeb564a273c6774926f7b2ee95ef7b9c27d39  test_assemblage.py
87e681307191f16593fa75cde8c1e7e54546e4c301da3a892b351f18323226bb  test_extended.py
0e87510cbd7af379972055348cee19cdf412a483e8252899c2ee940dcf8b4f81  cli.py
1391c0d21d4cac87fad3f7c5d800358ca8918c377f42a5a7ee0a78d25352a8c5  cloud_sync.py
9a2caa1178472c12ce0f8b63af7dd501ce3851378351c2ee3a87fa0b5f65125d  isolated_supabase_setup.sql
```


### A3: archived plan, SHA-256 b68d0ce4cbc31ec98c757a72268818fdda639af56d160544f9c2f877866841f9

# Temporal trace adaptation after environmental reversal

The preceding fresh 30-seed trial found that an accumulated observed-transition trace predicted the original environmental rhythm better than last-signal persistence, but its advantage diminished after the programmed reversal. This follow-up tests whether a fading trace adapts more quickly, and what it sacrifices before the reversal. It is a locally fixed fresh-seed study prompted by observed results, not independently preregistered confirmation. One code smoke seed (27991) was run; outcome seeds 28001–28030 have not been examined.

The previous assemblage is extended with a retention coefficient applied to its observed transition counts before each new environment update. Retention 1.0 keeps all past weight; 0.85 and 0.70 gradually reduce it. The counts are based on the same previously revealed environmental signals. Agents have no access to the independent environment RNG or future values. More rapid forgetting can improve adjustment to a new rhythm while losing useful longer history; that trade-off is part of the test.

Each of 30 fresh seeds begins with 36 agents. Founders warm for 30 model-time units with the accumulating trace and the previously developed experienced-cargo, random-archive, three-action orientation and meltdown-salvage policies. A common alternating-ID shock is applied and the complete state is forked. In three 180-unit branches, retention becomes 1.0, 0.85 or 0.70 after the fork. The exogenous environment is identical across these branches for a given seed. The programmed directional reversal is first revealed at environment epoch 21.

The primary accuracy measure is a **shadow evaluation on identical environmental opportunities**. For every zone and environment reveal after the fork, reconstruct each trace's prediction from observations already available at the preceding reveal; score all 10 zones whether or not an agent currently inhabits them. Warm-up is accumulating in every arm. The two pre-specified paired contrasts are post-reversal correct-prediction fraction for retention 0.85 minus 1.0, and for retention 0.70 minus 1.0. Use 10,000 seed-level bootstrap resamples and 97.5% percentile intervals (Bonferroni across two contrasts). The evaluator must agree with every logged living-agent forecast where the observation windows overlap. These are forecasts of a modeled environment with a deliberately learnable structure, not a test of information from a physically unknown future.

Report the pre-reversal accuracy trade-off, last-signal persistence reference, actual living-agent forecast windows, ecological agent-time and nutrient intake, energetic costs and deaths as secondary measures. The shadow evaluation isolates identical opportunities; living ecological comparisons may diverge in occupancy and costs. Reconstruct selected histories, check identical environmental traces, and verify checkpoint restoration.

```
e7514c3fb71e6fd231926c0c1de1dbc488b04bd2808b5a7dd0db95e57a88bfec  legacy_engine.py
4b5ce68032f7fdf8bcb3675d10fe4fb4b1b825443494a44c87555eb0e0849eb7  reactor.py
5a1641b831826ced59d710fc9bb3efe95053770a9e735bbf909d9ed38864963c  storage.py
812a689f0b7e75933e5f716b12479eb950e524b7c368c057de17e6748e9e1cff  study.py
1f05b457416853fd2461675763fa7cb90cccb96dce8ccbaf0ad1fa5a3676f37d  assemblage.py
c141b4db4147ca8d2545fa2b12cb543ca78053dbedc73197ab7b12565da21cea  experiment.py
02c0988415b4cba48f80b1c6e569b66b77c22cff087f9d5893984826d49058b4  adaptive.py
b0a8e8212dd442a2c02d165a469b3795b1433889f25f7e8002e808236320befc  temporal_study.py
5ae8b6a0aaeff5adee36d96dd5d146dfcc8ddae04ee9814f189e8e8ddbd715dc  test_adaptive.py
```


### A4: archived plan, SHA-256 46063c5eabd7643a6019a4aa6db74ef2dd15ec5342f27aab03723df88f43b0a6

# Portable prediction claims in the cybergothic ecology

The earlier experiments found that many prediction claims paid their cost but expired after their owner had moved away from the zone. This follow-up develops a portable claim: when the committed target arrives and the owner is still alive, the owner can receive the same capped field reward from the original zone even if it is elsewhere. In both arms a correct eligible claim may also levy up to 0.10 energy from each other resident of the original zone, capped at 1.5 total per claim. The field and residents are debited for every payment. This implements predatory redistribution in the virtual ecology; it does not make a forecast causally affect future external data.

This locally fixed fresh-seed plan follows two inspected four-seed exploratory variants (29991–29994 for field-only portability and 29995–29998 for the levy version). Outcome seeds 30001–30030 have not been examined. It is not independently registered and follows development informed by prior results. No live Amelia state or database is involved.

Each fresh population begins with 36 founders and warms for 30 model-time units with temporal retention 0.85, random archive reseeding, experienced viral fragments, meltdown salvage and local-only claims. After the same alternating-ID partial shock, each root forks into 180-unit local-claim and portable-claim branches with identical starting genomes, resources, event queue and RNG. The same independent exogenous environmental process, energy budget and per-commitment cost apply. Both pay the same levy when a correct owner is eligible; portability extends eligibility to owners that moved. A dead owner cannot collect. Population trajectories, the number of commitments and total costs can differ after the fork.

Two pre-specified paired contrasts use 10,000 seed-level bootstrap resamples with Bonferroni 97.5% percentile intervals:

1. **Net claim energy**: portable minus local, where the branch total of prediction rewards minus the branch total of commitment costs excludes the extra per-action orientation cost. It is a population aggregate, not a tracked lifetime profit for an individual claimant.
2. **Ecological nutrient intake**: portable minus local total field-harvest energy over the same 180 model-time units.

Report rewards, commitment costs, remote field payments, levies, the number of levied hosts, agent-time, final population and extinction. Other ecological changes are exploratory. Independently regenerate selected event histories, check that each payment was debited from its source, and verify the prediction commitment precedes the external reveal. Positive redistribution can increase claim returns while harming residents; costs and nonclaimants' experience must not be omitted from interpretation. Forecasts are about an explicitly correlated, generated environment, not physical foreknowledge.

```
e7514c3fb71e6fd231926c0c1de1dbc488b04bd2808b5a7dd0db95e57a88bfec  legacy_engine.py
4b5ce68032f7fdf8bcb3675d10fe4fb4b1b825443494a44c87555eb0e0849eb7  reactor.py
5a1641b831826ced59d710fc9bb3efe95053770a9e735bbf909d9ed38864963c  storage.py
812a689f0b7e75933e5f716b12479eb950e524b7c368c057de17e6748e9e1cff  study.py
1f05b457416853fd2461675763fa7cb90cccb96dce8ccbaf0ad1fa5a3676f37d  assemblage.py
c141b4db4147ca8d2545fa2b12cb543ca78053dbedc73197ab7b12565da21cea  experiment.py
02c0988415b4cba48f80b1c6e569b66b77c22cff087f9d5893984826d49058b4  adaptive.py
ee3aca9bbb31d2f4078798ba64825158a42c6616912aafe2445a1be54bac27d2  portable.py
ac8e19a2609c1eda4b2ada4c1c8a34815d3d7060a58f747024416792f19e8203  portable_study.py
874699b444ae0219c1ed22344527c49fde4e4a49db551f045fcaf59ec30b4b48  test_portable.py
```


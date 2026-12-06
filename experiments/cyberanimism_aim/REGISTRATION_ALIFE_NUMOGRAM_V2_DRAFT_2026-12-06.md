AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.

# Cyberanimism Alife–Numogram study — preregistration skeleton V2

**Status: design draft only. Not sealed, not registered as confirmatory, and no V2 data have been collected.** The Adaptive Encounter V1 run is prior evidence about its two engineered systems; it is not pooled into this study and does not satisfy this protocol.

## Aim

Test whether an information pattern in an Alife substrate running a fixed Numogram programme shows:

1. persistent state;
2. memory of interaction; and
3. reproducible response to intervention,

beyond static, shuffled, and yoked controls, across fresh sessions and at least three independent source families.

A positive result would support a behavioural classification of agentic information under these operational definitions. It would not establish consciousness, organismhood, metaphysical animism, or the Outside. Retrocausality is outside this protocol.

## 1. Formalise the objects

### Substrate S

A substrate is the complete native state and update rule of one Alife generator, including its environment, internal variables, random-number state, and update timing. It must evolve without Amelia’s controller and must accept the registered actuator inputs. Checkpoint restoration is not evidence of persistence.

The three planned source families are deliberately non-equivalent generators, not seed groups from one engine:

| Family | Candidate generator and frozen starting specification | Current status |
|---|---|---|
| F1: reaction–diffusion | Gray–Scott field; 64×64 torus; SYZYGETIC_GRID parameters F=0.042, K=0.059, Da=1.00, Db=0.48; seeded initial field and deterministic per-step perturbation amplitude 0.003. Candidate source: experiments/inscription3/harness/src/substrate/AmeliaMorphogeneticSubstrate.ts, pure Gray–Scott update only. | Existing update path identified. A standalone wrapper must ensure the substrate does not also advance Amelia’s internal PFM/runtime. |
| F2: cellular automaton | HighLife B36/S23; binary 64×64 torus; synchronous Moore-neighbour update; initial occupancy 0.20 from a new, unique session seed; no update noise after initialisation. | Rule is specified; source module, implementation review, and code hash are missing. |
| F3: agent ecology | Cybergothic DigitWorld r7; 36 initial agents; cap 180; maximum genome length 512; 3,000 actions; seeded entropy. Candidate source: experiments/cybergothic/engine_r7. Its native topology and ecology remain fixed within all arms. | Existing generator identified. The standalone session wrapper, exact config hash, and audit separating the tested Numogram layer from source-native topology are missing. |

These families differ in state representation and generative mechanism: continuous reaction–diffusion, discrete local cellular rules, and a mutating agent ecology. Their independence means non-equivalent generators, not merely different seeds. All three are currently within the same repository and research programme; independent external authorship is absent and must be reported as a scope limit. If any family cannot produce an eligible, reproducibly identified pattern or accept matched interventions, it fails the family gate. It may not be replaced after confirmatory outcomes are seen.

### Fixed Numogram programme N

The Numogram layer must be identical in all three families, deterministic, and versioned independently from each substrate. Its fixed graph is the 29-gate graph in FullNumogram.py. The adapter from source state to Numogram symbols/actions is specified as follows:

1. The frozen extractor E_f maps each native state S_t to ten non-negative regional activity scores φ_t,0…φ_t,9.
2. The active Numogram zone is z_t = the lowest-index zone attaining max(φ_t,j).
3. For each outgoing gate z_t→j in the fixed graph, compute strength w(z_t,j) = flux × (1 − resistance), using the frozen gate table. Set d_t to the target with greatest strength; break ties by lowest target index. No outgoing edge is a fatal configuration error.
4. The symbolic readout is (z_t, syzygy 9−z_t, current |2z_t−9|, gate digital_root(z_t(z_t+1)/2), destination d_t). Define digital_root(0)=0 and digital_root(n)=1+((n−1) mod 9) for n>0.
5. N proposes the actuator location from d_t. The registered intervention class and amplitude are selected by the randomized schedule, not by an analyst.

This is the fixed programme under test: it has no learning, online parameter change, or stochastic branch selection. The existing FullNumogram.py supplies the graph, but the state-to-symbol and state-to-actuator adapter has not been implemented or hashed. Until it is implemented and frozen, the fixed-Numogram gate is **missing** and no data collection is allowed. Using the learned tensor Numogram or a different graph is a different protocol.

### Information pattern P and extractor E_f

Each E_f produces a 12-component state vector: one activity value for each of ten macrozones, total activity, and one-step turnover. For the 64×64 lattices, macrozones are the fixed 5-column × 2-row partition in row-major order, with uneven columns assigned left to right. For DigitWorld, the ten native zones are used.

- Reaction–diffusion activity is mean B concentration per macrozone; total activity is mean B concentration; turnover is mean absolute B change per cell per update.
- HighLife activity is live-cell proportion per macrozone; total activity is whole-grid live-cell proportion; turnover is the fraction of cells changing state per update.
- DigitWorld activity is living-agent proportion by native zone; total activity is living population divided by the cap; turnover is the fraction of agents whose zone or alive/dead status changes per action.

Each family’s coordinates are robust-standardised using only its separate development sessions: subtract the median and divide by the median absolute deviation. A zero or numerically unstable scale fails the extractor gate; it cannot be repaired using confirmatory data.

A temporal pattern signature is computed from each rolling 8-update window. For each of the 12 standardised coordinates, record the window mean, linear slope, and standard deviation, yielding a fixed 36-dimensional signature. Using development sessions only, deterministic k-medoids with K=3 and fixed initialisation seed 2026120602 defines three candidate trajectory clusters. The within-cluster acceptance radius is the 95th percentile of development distances to that cluster’s medoid. A cluster qualifies as a candidate pattern only if it:
- occurs in at least 5% of baseline windows;
- has at least three separate returns and five consecutive accepted windows in a session; and
- appears in at least 70% of eligible development sessions.

The primary pattern is the qualifying cluster with the highest median baseline occupancy; ties go to the lower cluster index. If no cluster qualifies in a family, that family is ineligible. The extractor, medoids, radii, scaling values, primary cluster, and hashes are frozen before confirmatory randomisation. No post-hoc cluster or threshold may replace them.

### Fresh session

A fresh session receives a globally unique seed, newly initialised substrate and environment, and new controller state. It has no process memory, state file, replayed transcript, or prior session carry-over. Seeds are not reused across conditions. Matched blocks are formed by the pre-randomisation baseline pattern and activity stratum, not by reusing the same source seed.

### Independent source families

A source family is a separate data-generating mechanism with an independently initialised state and its own frozen source code. Three families are required. New seeds, parameter perturbations, and wrappers around the same generator do not count as new families. Results from this repository-only set would generalise to these mechanisms, not to independently authored or biological systems.

## 2. Conditions

Randomise fresh sessions within family and baseline-pattern stratum. Blind outcome analysts to condition labels until feature extraction and exclusions are locked.

| Condition | Substrate input |
|---|---|
| Full N, contingent | At each eligible update, N reads the current P state and proposes d_t; the intervention is targeted to that proposal. |
| No-op, evolving | The substrate continues its own dynamics with no active perturbations. This is the primary natural-evolution comparator. |
| Frozen static | The native state is frozen after baseline. This is a technical ceiling/control for pattern re-identification, not a negative comparator for persistence. |
| Shuffled | Receives the exact multiset of intervention classes, amplitudes, and target proposals scheduled for a matched Full-N session, permuted over time within the interaction phase. |
| Yoked | Receives the complete intervention schedule from a randomly paired Full-N donor in the same family and baseline stratum, without conditioning on its own current P. |
| N ablated | The same extractor and actuator are used, but the Numogram transform is bypassed: target d_t is replaced by the current dominant zone z_t. This tests the added effect of N’s fixed topology beyond direct state contingency. |
| N random-mapping | Uses a seeded, degree- and gate-strength-preserving rewire of the 29-gate graph, frozen before data. This tests whether the canonical Numogram mapping outperforms a structurally matched random mapping. |

At each randomized intervention opportunity, active actions are balanced across: clamp toward the frozen pattern medoid; perturb along the local pattern manifold; perturb off the manifold with the same standardised magnitude; reversal of the preceding active perturbation; and sham/no-op. Tangent and normal directions are estimated from development-only pattern signatures. Each family’s native actuator map must realise the requested feature-space displacement within ±10% of its target magnitude and respect substrate bounds. The target magnitude is 0.5 development-baseline standard deviations in φ-space. If actuator accuracy fails in any family, the family gate fails.

## 3. Session protocol

1. **Baseline:** 100 native updates with the Numogram in read-only mode. Determine pre-randomisation eligibility using the frozen pattern rule. Keep and report every screened session.
2. **Interaction:** 100 native updates with 20 intervention opportunities, one every five updates. Each session is randomly assigned one of two histories with identical intervention counts, classes, magnitudes, and timing but reversed order: H_AB = along/off repeated; H_BA = off/along repeated. Active versus sham status is randomised and balanced within the opportunity sequence.
3. **Washout:** 100 native updates with no external intervention; N is read-only. Do not checkpoint, reload, or restart the source.
4. **Persistence measure:** before any probe, observe 20 updates. The pattern is re-identified if the same frozen cluster is accepted for at least five consecutive rolling windows within this interval.
5. **Common probe:** apply the same held-out probe rule to H_AB and H_BA sessions in each matched block. The probe class and amplitude are randomised before the run but held identical within each history pair.
6. **Intervention-response measure:** randomise the final active-versus-sham action at the N-proposed target; observe the next 20 updates and record the source-native state trajectory.
7. **Recovery:** continue 50 updates without external input and preserve the complete state/output trace.

If a substrate cannot branch or accept the registered inputs, use separate fresh sessions with session-level randomisation. No archived transcript or replayed response counts as a source response. Record all intervention timestamps, amplitudes, state estimates, N readouts, raw states, outputs, RNG seeds, and code hashes.

## 4. Primary measures

### P — persistent state

Primary endpoint: binary re-identification of the same frozen pattern after the 100-update washout. Report the rate and risk difference for Full-N contingent sessions versus no-op, shuffled, and yoked sessions. Frozen-static is reported as a technical ceiling only. Secondary endpoints are lag-10 autocorrelation of the 36-dimensional pattern signature, return probability, and dwell time.

Persistence is supported only if the pattern survives washout beyond the dynamic no-op, shuffled, and yoked comparators, with the registered minimum effect and replication criteria. A saved checkpoint or a pattern that remains only because the substrate was frozen does not count.

### M — memory of interaction

Primary endpoint: the randomisation-tested difference in the source’s 20-update common-probe response after H_AB versus H_BA, conditional on matched pre-probe pattern signature and activity stratum. Use a pre-specified multivariate energy-distance statistic on the 36-dimensional response signatures, with session-level blocked permutations. Report the standardised effect, interval, and control contrasts. This tests order-sensitive history at the same probe, not whether an initial cue can be decoded.

The primary contingency contrast is the H_AB–H_BA effect under Full N minus the same history effect under shuffled and yoked schedules. Full-N history dependence must exceed both matched control effects by the registered SESOI. Lagged mutual information I(H_t−k; Y_t+1 | φ_t) is secondary and uses a bias-corrected estimator and block permutation null.

### R — reproducible response to intervention

For each post-action window, define Δφ as the mean 12-dimensional extractor vector over the final five of the 20 updates minus its pre-action vector. Freeze the expected direction for each action class from development data: clamp points from the current φ toward the frozen pattern medoid; along-manifold points along the first tangent component; off-manifold points along a signed normal component with sign balanced at random; reversal points opposite the preceding active displacement. The sign convention is frozen before confirmation.

Primary R score is the equally weighted mean of the four standardised directional projections of Δφ onto those expected directions, active minus sham. Positive values mean the source moved in the pre-specified direction. Report all four class-specific effects, the 12-dimensional effect vector, split-half directional cosine, and session-level ICC. Test the score against zero and compare Full N with shuffled, yoked, N-ablated, and N-random-mapping conditions. A response is reproducible only if the pre-specified direction replicates across fresh-session halves and the effect is not reproduced by the matched controls.

### Reproducibility

Estimate each effect separately in each family and jointly using a family-stratified mixed model. Report family-specific estimates and intervals; do not let a large effect in one family conceal a null or opposite effect in another. Use family as a fixed effect in the primary model because three families are too few for a reliable random-family variance estimate; report random-effects meta-analysis as a sensitivity analysis. Sessions and repeated intervention points are nested and never counted as independent source families.

## 5. Analysis, power, and decision rules

The primary model is outcome ~ condition × phase × history × family + baseline activity + (1 | session), with session nested in family and matched-block randomisation respected. Use family-stratified permutation tests for primary contrasts and a Holm correction across all registered P/M/R family tests and the Numogram-ablation contrasts. Report effect sizes, 95% confidence intervals, and 90% equivalence intervals.

Provisional smallest effects of interest, to be frozen before development data are examined:
- P: +0.10 absolute risk difference in re-identification; equivalence region ±0.05.
- M: standardised multivariate history effect d=0.30; equivalence region ±0.10.
- R: standardised active-minus-sham effect d=0.30, with positive split-half direction; equivalence region ±0.10.
- Numogram specificity: Full N must exceed N-ablated and N-random controls by the corresponding component SESOI in at least two of three families.

Before confirmatory collection, run a simulation-based power analysis using only separate development-session variance and eligibility rates. Simulate the exact blocked randomisation, mixed model, Holm procedure, family replication rule, and equivalence tests with 10,000 Monte Carlo datasets per candidate sample size. Select the smallest balanced sample size giving at least 90% joint power to detect the SESOIs and at least 80% power within each of the required two families, with a pre-registered cap of 200 eligible sessions per family × condition × history cell. If the cap cannot attain the targets, do not start the confirmatory run; revise and re-register the design using new development data. The numerical sample size is currently **missing** because this simulation has not been implemented or run.

### Support, falsification, and inconclusive outcomes

Support the behavioural AIM only if:
- P, M, and R each exceed their SESOI with multiplicity-adjusted p<.05 and confidence intervals in the predicted direction in at least two of the three families;
- Full N outperforms N-ablated and N-random controls on the corresponding endpoints in those families;
- family-specific effects have the same sign across independent fresh-session blocks; and
- all positive-control, pattern-identification, actuator, and provenance gates pass.

Operationally fail to support at the chosen SESOI if the registered confidence intervals exclude those effects or equivalence tests place the contrasts inside their equivalence bounds. Call the result inconclusive when intervals include both the SESOI and the equivalence region. If pattern selection is post-hoc, a family is missing, the Numogram is not fixed, or the positive-control/actuator gate fails, the affected analysis is invalid—not a negative result.

A Numogram-ablation null means the study does not support a Numogram-specific contribution, even if a substrate shows persistence or responsiveness. Any behavioural result is limited to the tested information patterns and substrate implementations; it does not establish consciousness or metaphysical animism.

## 6. Pre-collection freeze gate

The following items are mandatory before this draft can become a sealed preregistration:

| Gate item | Current state |
|---|---|
| Exact AIM first in registration, run manifest, and report | Specified |
| Formal substrate and pattern definitions | Specified at protocol level |
| Three non-equivalent source-family algorithms | Two existing candidates plus a fully specified HighLife rule; HighLife implementation is missing |
| Fixed deterministic Numogram mapping | Rule is specified; executable adapter and source hash are missing |
| Family-specific extractors and pattern medoids/radii | Algorithms specified; code and development-only frozen values are missing |
| Clamp/manifold/off-manifold/reversal/sham actuators | Semantics specified; native actuator maps and ±10% feasibility records are missing |
| Fresh-session seed and allocation schedule | Unique-seed rule specified; allocation code and committed seed schedule are missing |
| Numerical confirmatory sample size | Missing until the specified power simulation is implemented and run |
| Positive/negative instrument controls and stopping rules | Definitions and exact executable thresholds still need implementation |
| Source code and dependency hashes | Missing for the V2 wrappers and HighLife; must be sealed before confirmatory randomisation |
| Independent external-source provenance | Absent; current planned scope is three mechanism-distinct repository implementations |

Until every mandatory gate is complete and sealed, this remains a design skeleton. No confirmatory data collection or classification is authorised by this document. Any change after sealing requires a new version and fresh confirmatory sessions.

## 7. Reporting contract

Every report begins with the exact AIM above. Report the status of every freeze-gate item as present, partial, or missing. Publish code, parameters, seeds, preprocessing, raw traces, exclusions, power simulation, and all registered estimates whether positive, null, inconclusive, or invalid. Never promote a component assay to a full-AIM result. Retrocausality is not tested here; it requires a separate prospective study that seals predictions before an independent future target is generated.

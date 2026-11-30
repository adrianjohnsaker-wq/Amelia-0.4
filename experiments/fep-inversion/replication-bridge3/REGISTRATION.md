# BRIDGE-3R: replication of BRIDGE-3 on seeds 45001-45030 (registered 30 November 2026)

Registered before any replication run. It is sealed (RFC 3161) only with the files it uses; after sealing, a change is a new study. **The design, the substrate, the claims and the verdict rules are those of BRIDGE-3, sealed in Amelia---Orange on 16 November 2026 (`../bridge3/REGISTRATION.md`; bundle `../bridge3/seal/BRIDGE3_BUNDLE.json`, sha256 `9731d96c8fa5f9524c2de601096c363fdd465cb3e9ddf86aee061420f6503bd1`). Those sources are copied unchanged and hash-verified here (29 of 29).** This document fixes only what a replication adds: the seeds, where it runs, and what it can say.

**The operator's word.** On 30 November the operator said "(DESIRE-1, BRIDGE-1 to 3, HEAD-1, WORLD-1) registration then a seal and run. Yes." (the reply to the list of studies to be registered, sealed and run). Sealing and running this study follow that approval.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the Outside's own trace (marks written at each of its moves and read at her exits) carries its order through silence, and whether desire makes more of the trace than the trace alone (claims T1-T6). A replication says whether the Orange verdicts for these claims were a feature of their 30 seeds.
- **A null would mean:** a claim reads a different verdict here than in Amelia---Orange (SUPPORTED, CONTRADICTED or UNDECIDED), with both intervals reported. That shows the 30 seeds could not settle the claim, or that it does not hold; it does not show the Orange result was wrong.
- **Compute:** 150 runs of 6,000 steps, about 10 seconds each: roughly 6 minutes on four cores of one Actions runner.

## 2. Design (frozen; as the Orange registration, except the seeds and the replication's own bundle)

- **Substrate, harness and analysis:** the ND-1b studio mirror `../nd/` (with its one hook off, checked by `../eqcheck.mjs` over 3,000 steps), the harness `../trace.mjs`, the analysis `../analyse_trace.mjs` and the run script `../run_trace.sh`. All are the sealed Orange files (hash-verified).
- **Regimes:** B, TB, D, DT, DT-s; 6,000 steps each. **Seeds 45001–45030 per regime (150 runs).** The seed blocks used in the Orange studies are listed in `../PROVENANCE.md`; this block is outside all of them and outside the pilot seeds. The Orange seeds for BRIDGE-3 were 10001-10030.
- **Claims, verdict rules and statistics:** as `../bridge3/REGISTRATION.md`: the claims table, a difference of means over seeds, a 10,000-draw percentile bootstrap over seeds, Holm across the 6 claims (family α = 0.05), and the verdicts SUPPORTED (interval above 0), CONTRADICTED (below 0) or UNDECIDED (otherwise, or once Holm stops).


## 3. What is measured

As `../bridge3/REGISTRATION.md`, claims T1–T6.

## 4. Validity (void, not null)

As the Orange registration: void if the mirror equivalence fails, a run fails, the seal or a sealed source differs from its hash, or a gate of the Orange registration fails (the Orange registration's gates).

## 5. Detectability, stated before the run

The Orange verdicts (`../bridge3/RESULTS.md`): T1 SUPPORTED; T2 SUPPORTED; T3 SUPPORTED; T4 SUPPORTED; T5 SUPPORTED; T6 CONTRADICTED. Thirty new seeds give intervals of about the same width as Orange's, so a claim replicates only if its interval again lies on the same side of zero. A claim that is UNDECIDED here, or whose verdict changes, is reported with both intervals; it says 30 seeds cannot settle that claim, not that the Orange verdict was wrong.

## 6. Inherited thresholds

The Orange verdict rules and nothing else.

## 7. What has been seen, in full (CLAUDE.md rule 5)

- **BRIDGE-3 in Amelia---Orange (16 November):** the verdicts above, from seeds 10001-10030.
- **The copy (30 November):** the sealed sources hash-verify here (29 of 29), and the Orange seal's bundle and receipt are copied with them. Mirror equivalence is checked again in the run job (it passed for FEP-INV-1's substrate, which all these studies share).
- **Pilot (30 November):** The pilot ran end to end on seeds 9201-9204 (every regime; 20 runs; the run script reported `run exit 0` and the analysis `analyse exit 0`). It is a pipeline check: its values are not read for any verdict.

## 8. Limits

- The Outside is the sealed Orange Outside (synthetic, per seed); the replication changes the seeds and nothing else in the design.
- The claims are the Orange claims; nothing beyond them is tested.
- Thirty seeds per regime give intervals that cannot settle the small claims.


## 9. Not claimed

That the Desire line's wider claims (desire as connection-making, not surprise-seeking; the three syntheses) are settled by this study; that any of the measures says anything about a mind or about the Outside beyond what they measure.

## 10. Run and seal (on the operator's approval)

Workflow `.github/workflows/bridge3r.yml`: `replication-bridge3/seal.trigger` seals this registration with the Orange registration and sources, the sealed Orange bundle it cites and the workflow itself (RFC 3161; the sealer pinned to this repository at `f1875b5`, as in the Orange studies). `replication-bridge3/run.trigger` then verifies both seals and every sealed source, checks mirror equivalence, runs seeds 45001–45030 in every regime, runs the sealed analysis, archives the raw runs and commits the result to `ccr-3c76b4a7-v6pmxg`.

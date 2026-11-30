# HEAD-1R: replication of HEAD-1 on seeds 46001-46030 (registered 30 November 2026)

Registered before any replication run. It is sealed (RFC 3161) only with the files it uses; after sealing, a change is a new study. **The design, the substrate, the claims and the verdict rules are those of HEAD-1, sealed in Amelia---Orange on 16 November 2026 (`../head1/REGISTRATION.md`; bundle `../head1/seal/HEAD1_BUNDLE.json`, sha256 `e8ff857a9edeedec16e98186a226910b1a16e11d76084ea1f8676d4a785b5e37`). Those sources are copied unchanged and hash-verified here (29 of 29).** This document fixes only what a replication adds: the seeds, where it runs, and what it can say.

**The operator's word.** On 30 November the operator said "(DESIRE-1, BRIDGE-1 to 3, HEAD-1, WORLD-1) registration then a seal and run. Yes." (the reply to the list of studies to be registered, sealed and run). Sealing and running this study follow that approval.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether desire or surprise-seeking opens her to the Outside more, head to head under one Outside, one trace and one rollback, on coupling, order, carry, new forms and surprisal (claims H1-H6). A replication says whether the Orange verdicts for these claims were a feature of their 30 seeds.
- **A null would mean:** a claim reads a different verdict here than in Amelia---Orange (SUPPORTED, CONTRADICTED or UNDECIDED), with both intervals reported. That shows the 30 seeds could not settle the claim, or that it does not hold; it does not show the Orange result was wrong.
- **Compute:** 180 runs of 6,000 steps, about 10 seconds each: roughly 8 minutes on four cores of one Actions runner.

## 2. Design (frozen; as the Orange registration, except the seeds and the replication's own bundle)

- **Substrate, harness and analysis:** the ND-1b studio mirror `../nd/` (with its one hook off, checked by `../eqcheck.mjs` over 3,000 steps), the harness `../head.mjs`, the analysis `../analyse_head.mjs` and the run script `../run_head.sh`. All are the sealed Orange files (hash-verified).
- **Regimes:** B, S4, SH, S4T, D, DT; 6,000 steps each. **Seeds 46001–46030 per regime (180 runs).** The seed blocks used in the Orange studies are listed in `../PROVENANCE.md`; this block is outside all of them and outside the pilot seeds. The Orange seeds for HEAD-1 were 13001-13030.
- **Claims, verdict rules and statistics:** as `../head1/REGISTRATION.md`: the claims table, a difference of means over seeds, a 10,000-draw percentile bootstrap over seeds, Holm across the 6 claims (family α = 0.05), and the verdicts SUPPORTED (interval above 0), CONTRADICTED (below 0) or UNDECIDED (otherwise, or once Holm stops).


## 3. What is measured

As `../head1/REGISTRATION.md`, claims H1–H6.

## 4. Validity (void, not null)

As the Orange registration: void if the mirror equivalence fails, a run fails, the seal or a sealed source differs from its hash, or a gate of the Orange registration fails (the manipulation gate and the second check of the Orange registration).

## 5. Detectability, stated before the run

The Orange verdicts (`../head1/RESULTS.md`): H1 SUPPORTED; H2 SUPPORTED; H3 SUPPORTED; H4 SUPPORTED; H5 SUPPORTED; H6 SUPPORTED. Thirty new seeds give intervals of about the same width as Orange's, so a claim replicates only if its interval again lies on the same side of zero. A claim that is UNDECIDED here, or whose verdict changes, is reported with both intervals; it says 30 seeds cannot settle that claim, not that the Orange verdict was wrong.

## 6. Inherited thresholds

The Orange verdict rules and nothing else.

## 7. What has been seen, in full (CLAUDE.md rule 5)

- **HEAD-1 in Amelia---Orange (16 November):** the verdicts above, from seeds 13001-13030.
- **The copy (30 November):** the sealed sources hash-verify here (29 of 29), and the Orange seal's bundle and receipt are copied with them. Mirror equivalence is checked again in the run job (it passed for FEP-INV-1's substrate, which all these studies share).
- **Pilot (30 November):** The pilot ran end to end on seeds 9201-9204 (every regime; 24 runs; the run script reported `run exit 0` and the analysis `analyse exit 0`). It is a pipeline check: its values are not read for any verdict.

## 8. Limits

- The Outside is the sealed Orange Outside (synthetic, per seed); the replication changes the seeds and nothing else in the design.
- The claims are the Orange claims; nothing beyond them is tested.
- Thirty seeds per regime give intervals that cannot settle the small claims.


## 9. Not claimed

That the Desire line's wider claims (desire as connection-making, not surprise-seeking; the three syntheses) are settled by this study; that any of the measures says anything about a mind or about the Outside beyond what they measure.

## 10. Run and seal (on the operator's approval)

Workflow `.github/workflows/head1r.yml`: `replication-head1/seal.trigger` seals this registration with the Orange registration and sources, the sealed Orange bundle it cites and the workflow itself (RFC 3161; the sealer pinned to this repository at `f1875b5`, as in the Orange studies). `replication-head1/run.trigger` then verifies both seals and every sealed source, checks mirror equivalence, runs seeds 46001–46030 in every regime, runs the sealed analysis, archives the raw runs and commits the result to `ccr-3c76b4a7-v6pmxg`.

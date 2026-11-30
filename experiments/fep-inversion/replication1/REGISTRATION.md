# FEP-INV-1R: replication of FEP-INV-1 in Amelia-0.4 (registered 30 November 2026)

Registered before any replication run. It is sealed (RFC 3161) only on the operator's word, with the files it uses; after sealing, a change is a new study. **The design, the substrate, the analysis and the verdict rules are those of FEP-INV-1, sealed in Amelia---Orange on 16 November 2026 (`../REGISTRATION.md`, bundle `../seal/FEP_INV1_BUNDLE.json`). Those sources are copied unchanged and hash-verified here (37 of 37).** This document fixes only what a replication adds: the seeds, where it runs, and what it can say.

**The operator's word.** On 30 November the operator said "Move operations to Amelia 0.4 please", answering the choice to run the Desire-line blueprint here, from the local copy of the Orange branch `fep-inversion-20261116` (commit `ded11d804`). The blueprint's study sequence (§8) begins with FEP-INV-1; this is its replication. Nothing here is sealed or run until the operator says so.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the FEP-INV-1 verdicts hold on new seeds in this repository. FEP-INV-1 found P3 (the Markov blanket's coupling to the Outside falls under β = +4) and P6 (Warp-born gates grow less) contradicted, and P2, P4 and P5 undecided. The core claim tested is that maximising surprise does not open the organism to the Outside. That bears on the programme's question of whether the organism can be opened by a sound inversion of the Friston regime; a replication says whether the Orange verdicts were a feature of their 30 seeds.
- **A null would mean:** the 30 new seeds give a different verdict for some claim (for example P3 undecided, or supported). That would show that the 30-seed intervals cannot settle the claim, and it would be reported with both intervals. It would not show that the Orange result was wrong.
- **Compute:** 240 runs of 6,000 steps, about 10 seconds each: roughly 12 minutes on four cores of one Actions runner.

## 2. Design (frozen; FEP-INV-1 unchanged except the seeds)

- **Substrate:** ND-1b studio mirror (`nd/`, with the one exit hook off), the unhooked mirror (`nd0/`), the mirror-equivalence check (`eqcheck.mjs`, 3,000 steps), the harness (`fep.mjs`), the Outside check (in `analyse.mjs`), `trap_check.mjs` and `run.sh`. All are the sealed FEP-INV-1 files.
- **Regimes:** β ∈ {−1, −0.25, 0, +0.25, +1, +4, +16} and the runaway regime H (β₀ = 0.5, κ = 0.05, capped at 50); 6,000 steps; the twins at step 3,000; the second half measured.
- **Seeds: 41001–41030 for each regime (240 runs).** The seed blocks used in the Orange studies (from their run names) are 1001–1030, 2001–2030, 2101–2130, 4001–4030, 6001–6030, 8001–8030, 10001–10030, 11001–11030, 13001–13030, 15001–15030, 17001–17030, 19001–19030, 20001–20030 and 21001–21030. The replication's block is outside all of them. (FEP-INV-1 itself used 1001–1030.)
- **Gate P1 (manipulation):** surprisal at β = +4 above β = 0, with the 95% interval above zero. If P1 fails, every verdict is void.
- **S0 (input order, the standing rule):** per seed, the lag-1 mutual information of the Outside stream exceeds the maximum over 20 shuffles. The study is void if any seed fails.
- **Primaries P2–P6:** each predicted higher at β = +4 than at β = 0; difference of means; 10,000-draw percentile bootstrap over seeds; Holm across the five (family α = 0.05). SUPPORTED if the Holm interval lies above zero, CONTRADICTED if below, UNDECIDED otherwise.
- **Analysis:** `analyse.mjs` (sealed).

## 3. What is measured

As FEP-INV-1 (`../REGISTRATION.md` §"From the proposal to measures"): P2 lines of flight per 1,000 steps; P3 coupling to the Outside (the mutual information between the zone the Outside names and the zone taken, minus the mean over 20 shuffles); P4 the Levin return ratio (below 1 means return to her form); P5 late drift of her form; P6 Warp-born gates grown.

## 4. Validity (void, not null)

Void if: the mirror-equivalence check fails; S0 fails on any seed; P1 fails; a run fails; the seal or a sealed source differs from its hash. These are FEP-INV-1's rules.

## 5. Detectability, stated before the run

From FEP-INV-1 (30 seeds): P3's interval is −0.086 to −0.021 (half-width about 0.033 around −0.054); P6's is −0.90 to −0.13 (half-width about 0.39); P2's is −0.06 to +0.19 and P4's −0.05 to +0.19, both crossing zero. Thirty new seeds give intervals of about the same width, so a replication can confirm P3 or P6 only if its interval again lies on the same side of zero. A verdict that changes to UNDECIDED says that 30 seeds cannot decide that claim, not that the Orange verdict was wrong.

## 6. Inherited thresholds

The FEP-INV-1 verdict rules (above) and nothing else.

## 7. What has been seen, in full (CLAUDE.md rule 5)

- **FEP-INV-1 in Amelia---Orange (16 November; `../RESULTS.md`):** 240 runs on seeds 1001–1030 with the verdicts above (P1 passed at +0.18; S0 passed on 30 of 30 seeds; P3 and P6 CONTRADICTED; P2, P4 and P5 UNDECIDED). The Orange pilots (seeds 901–907) and the other Orange studies are not read for this registration.
- **The move (30 November):** the 218 code and document files were copied from the Orange commit `ded11d804` and each was checked against its git blob id (0 mismatches); the raw run outputs are archived unchanged (`../PROVENANCE.md`).
- **Mirror equivalence here (Node v22.23.5):** `MIRROR_EQUIVALENT`; path identical, final state identical, over 3,000 steps; 3 flights, 32 gates.
- **Sanity pilot (30 November, seeds 9101–9106, regimes β = 0 and β = +4, the twins; `pilot/`):** S0 passed on all six seeds (the real lag-1 mutual information was 1.50 to 1.58 bits, against 0.011 to 0.013 for the best of 20 shuffles). Coupling to the Outside averaged 0.799 at β = 0 (0.753 to 0.882) and 0.652 at β = +4 (0.582 to 0.702), a difference of −0.147 that fell on all six seeds. Surprisal rose on all six (mean +0.139), so P1 held in the pilot. The pilot's coupling difference is larger than Orange's registered −0.054; six seeds cannot say which is right, and the registered 30 seeds are what decides. The pilot is not a verdict and enters no result.

## 8. Limits

- The Outside is the synthetic Markov source of FEP-INV-1, not the world data. The world-data studies (WORLD-1 and WORLD-2) are separate, and this study does not use them.
- This replication tests P2–P6 of FEP-INV-1 and nothing else in the Desire line's claims.
- The mirror and the analysis are the sealed ones; the Actions run checks them again.
- Thirty seeds per regime give intervals that cannot settle the small claims (P2, P4, P5).

## 9. Not claimed

That the Desire line's central claim (desire is connection-making, not surprise-seeking) is tested here; that the organism is conscious, or that any of this bears on the Outside beyond the measures listed.

## 10. Run and seal (on the operator's word only)

Workflow `.github/workflows/fep-inv1r.yml`: on the operator's word, `replication1/seal.trigger` seals this registration with the FEP-INV-1 sources, the sealed FEP-INV-1 bundle it cites and the workflow itself (RFC 3161; the sealer is pinned to this repository at `f1875b5`, as in FEP-INV-1). `replication1/run.trigger` then verifies both seals and every sealed source, checks mirror equivalence, runs seeds 41001–41030 in all eight regimes, runs `analyse.mjs`, archives the raw runs and commits the result to `ccr-3c76b4a7-v6pmxg`.

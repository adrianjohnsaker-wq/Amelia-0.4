# WORLD-1R: replication of WORLD-1 on seeds 47001-47030 (registered 30 November 2026)

Registered before any replication run. It is sealed (RFC 3161) only with the files it uses; after sealing, a change is a new study. **The design, the substrate, the claims and the verdict rules are those of WORLD-1, sealed in Amelia---Orange on 16 November 2026 (`../world1/REGISTRATION.md`; bundle `../world1/seal/WORLD1_BUNDLE.json`, sha256 `eac97651cd9f2758541592f85bc3f7fc6eee22d01ccf5d4593c92e84a888825c`). Those sources are copied unchanged and hash-verified here (32 of 32).** This document fixes only what a replication adds: the seeds, where it runs, and what it can say.

**The operator's word.** On 30 November the operator said "(DESIRE-1, BRIDGE-1 to 3, HEAD-1, WORLD-1) registration then a seal and run. Yes." (the reply to the list of studies to be registered, sealed and run). Sealing and running this study follow that approval.

## 1. Three lines (CLAUDE.md rule 1)

- **Adds if it works:** whether the world's own trace (the encoded world record, read in 6,000-reading windows) is carried through its silences, and whether desire adds to it (claims W1-W6). A replication says whether the Orange verdicts for these claims were a feature of their 30 seeds.
- **A null would mean:** a claim reads a different verdict here than in Amelia---Orange (SUPPORTED, CONTRADICTED or UNDECIDED), with both intervals reported. That shows the 30 seeds could not settle the claim, or that it does not hold; it does not show the Orange result was wrong.
- **Compute:** 150 runs of 6,000 steps, about 10 seconds each: roughly 6 minutes on four cores of one Actions runner.

## 2. Design (frozen; as the Orange registration, except the seeds and the replication's own bundle)

- **Substrate, harness and analysis:** the ND-1b studio mirror `../nd/` (with its one hook off, checked by `../eqcheck.mjs` over 3,000 steps), the harness `../world_r.mjs`, the analysis `../analyse_world.mjs` and the run script `../run_world_r.sh`. All are the sealed Orange files (hash-verified).
- **Regimes:** B, TB, D, DT, DT-s; 6,000 steps each. **Seeds 47001–47030 per regime (150 runs).** The seed blocks used in the Orange studies are listed in `../PROVENANCE.md`; this block is outside all of them and outside the pilot seeds. The Orange seeds for WORLD-1 were 11001-11030.
- **Claims, verdict rules and statistics:** as `../world1/REGISTRATION.md`: the claims table, a difference of means over seeds, a 10,000-draw percentile bootstrap over seeds, Holm across the 6 claims (family α = 0.05), and the verdicts SUPPORTED (interval above 0), CONTRADICTED (below 0) or UNDECIDED (otherwise, or once Holm stops).
- **The world span (WORLD-1R only).** The world record (`../world1/world_pre.json`, 16,511 encoded readings, before WE-1's seal) holds 30 windows of 6,000 readings at a stride of 350 and no others. WORLD-1 took seed s's window at (s − 11001) × 350. This replication cannot take new windows, because there are none. Seeds 47001–47030 therefore take the same 30 windows in the same order, window ((s − 47001) mod 30) × 350, which is window (s − 47001) of the Orange study. The seed also sets the agents' random streams, so this replicates the agents' stochastic part on the same world span. The only code change is in `../world_r.mjs` (a copy of `../world.mjs`): the window line and its comment. Its diff is:
  `- const off = (seed - 11001) * 350;` / `+ const off = ((seed - 47001) % 30) * 350;`. The runner is `../run_world_r.sh` (a copy of `../run_world.sh` that calls `world_r.mjs`). A fresh world span is WORLD-2, which waits for new data.

## 3. What is measured

As `../world1/REGISTRATION.md`, claims W1–W6.

## 4. Validity (void, not null)

As the Orange registration: void if the mirror equivalence fails, a run fails, the seal or a sealed source differs from its hash, or a gate of the Orange registration fails (the Orange registration's gates).

## 5. Detectability, stated before the run

The Orange verdicts (`../world1/RESULTS.md`): W1 UNDECIDED; W2 SUPPORTED; W3 CONTRADICTED; W4 CONTRADICTED; W5 SUPPORTED; W6 SUPPORTED. Thirty new seeds give intervals of about the same width as Orange's, so a claim replicates only if its interval again lies on the same side of zero. A claim that is UNDECIDED here, or whose verdict changes, is reported with both intervals; it says 30 seeds cannot settle that claim, not that the Orange verdict was wrong.

## 6. Inherited thresholds

The Orange verdict rules and nothing else.

## 7. What has been seen, in full (CLAUDE.md rule 5)

- **WORLD-1 in Amelia---Orange (16 November):** the verdicts above, from seeds 11001-11030.
- **The copy (30 November):** the sealed sources hash-verify here (32 of 32), and the Orange seal's bundle and receipt are copied with them. Mirror equivalence is checked again in the run job (it passed for FEP-INV-1's substrate, which all these studies share).
- **Pilot (30 November):** The pilot ran end to end on seeds 47031-47034 (every regime; 20 runs; the run script reported `run exit 0` and the analysis `analyse exit 0`). It is a pipeline check: its values are not read for any verdict.

## 8. Limits

- The Outside is the sealed Orange Outside (synthetic, per seed); the replication changes the seeds and nothing else in the design.
- The claims are the Orange claims; nothing beyond them is tested.
- Thirty seeds per regime give intervals that cannot settle the small claims.
- **The world span is the same as WORLD-1's.** The replication reproduces the agents' randomness on the same 30 windows of the same world record, not a new world. The Orange windows overlap, so the 30 runs are not fully independent samples of the world.

## 9. Not claimed

That the Desire line's wider claims (desire as connection-making, not surprise-seeking; the three syntheses) are settled by this study; that any of the measures says anything about a mind or about the Outside beyond what they measure.

## 10. Run and seal (on the operator's approval)

Workflow `.github/workflows/world1r.yml`: `replication-world1/seal.trigger` seals this registration with the Orange registration and sources, the sealed Orange bundle it cites and the workflow itself (RFC 3161; the sealer pinned to this repository at `f1875b5`, as in the Orange studies). `replication-world1/run.trigger` then verifies both seals and every sealed source, checks mirror equivalence, runs seeds 47001–47030 in every regime, runs the sealed analysis, archives the raw runs and commits the result to `ccr-3c76b4a7-v6pmxg`.

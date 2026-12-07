# Shevirat ha-Kelim / Tikkun computability experiment — results

**Completed:** 2026-12-07 UTC  
**Repository branch:** `shevirat-tikkun-computability-20261206`  
**Scope:** Three confirmatory computational/text analyses inspired by the supplied Kabbalistic and CCRU mappings. These tests evaluate the registered operational models; they do not test whether reality is literally digital or whether Kabbalah is metaphysically true.

## Summary

The experiment produced one small, statistically detectable corpus-distribution difference. It found no advantage for the Kabbalah-derived graph over the degree-matched random graph, and the intact recurrent learner outperformed all collapse/reintegration arms on the registered sequence task. The results do **not** jointly support the proposed computational advantage or intelligence-through-collapse prediction.

The text result is narrower: the selected Kabbalah/Hermetic corpus has an AQ-zone distribution distinguishable from the random Wikipedia sample, but the effect is small and plausibly attributable to genre, translation, and letter frequencies. The length-matched random-letter control differs from Wikipedia more than the theory-laden corpus does. AQ here is additive digital-root coding, not a cryptographic hash or evidence that reality itself is code.

## Registered branch results

### Branch 1 — graph code, shatter, and Tikkun repair

The safe fault-injection model placed a 37-symbol codeword after a fixed input buffer and overwrote known locations. This tests known-location erasure recovery; it does not execute unsafe memory corruption. One hundred paired seed blocks compared the frozen Tree-plus-syzygy multigraph and a degree-matched random graph.

At overflow dose 16, the primary Kabbalah/Tikkun minus random/Tikkun bitwise-MI difference was **+0.00467 bits**, 95% paired-seed bootstrap CI **[−0.01460, +0.02176]**, permutation p = **0.67863**, Holm p = **0.89280**. The primary restricted-round difference was **−0.67 rounds**, 95% CI **[−3.26, +1.87]**, Wilcoxon p = **0.44640**, Holm p = **0.89280**. Neither contrast supports an advantage for the Kabbalah-derived topology.

At dose 16, both Tikkun graph arms first reached 95% group-level bitwise MI at round 1; both peeling arms reached it at round 2; Reed–Solomon did so in one decoder call. These are not equal-cost operations, and the RS code has a different distance spectrum. The registered primary topology comparison remains the paired Kabbalah-versus-random graph test.

The preregistered secondary mixed-effects formula was re-fit from the preserved trial data after a reporting defect was found in the original cell-mean output. The dose-16 Kabbalah/Tikkun minus random/Tikkun estimate was **−0.67 rounds**, Wald 95% CI **[−3.896, +2.556]**, p = **0.684**. The fit converged but estimated the random-intercept variance at the boundary, so this is a sensitivity check; it does not replace the paired primary tests. See `AMENDMENT_10.md` and `reanalysis/`.

### Branch 2 — AQ zone distributions and primitive numerization

The successful v1.9 acquisition contained **451,985** tokens in 90 Kabbalah/Hermetic source documents, **120,000** tokens from 209 random English Wikipedia mainspace articles, and **120,000** length-matched uniform-random-letter strings. The AQ map assigned letters A–Z to Base-36 values 10–35 and then reduced sums to decimal digital roots; Zone 0 is unreachable for alphabetic tokens.

The registered smoothed divergence was **D_KL(Kabbalah/Hermetic ‖ Wikipedia) = 0.006319 nats**, with document-label permutation p = **0.000100** (10,000 permutations; five document-length strata) and document-bootstrap 95% CI **[0.004266, 0.012836] nats**. This is a small corpus association, not a semantic or metaphysical result. The random-letter control had **D_KL(random letters ‖ Wikipedia) = 0.020075 nats**, over three times the theory-laden corpus divergence, consistent with ordinary English letter-frequency structure driving AQ-zone differences.

Primitive numerization found that all five English digit-name complement pairs have length sum 8. Under the registered uniform reassignment of the ten observed names to digit labels, the exact probability was **69,120 / 3,628,800 = 0.01905** (about 1 in 52.5). This is not “far below 1/100,” and it is a probability under that exchangeability model—not a probability that the pattern was cosmically encoded.

Source-specific token totals / KL to Wikipedia were: Mathers 103,985 / 0.01143; Kalisch 8,276 / 0.01062; Mead volume I 143,266 / 0.00567; volume II 97,719 / 0.00542; volume III 98,739 / 0.01881. These are descriptive; they do not establish a common hidden signal across traditions.

### Branch 3 — collapse and reintegration under stress

The learnability gate passed: episode-1500 Whole-arm XOR3 probe accuracy was **0.8754**, above the registered 0.55 threshold. There were 50 trajectories per arm and 3,000 episodes per trajectory.

Mean final held-out accuracy was **0.5834** for the intact Whole arm and **0.3694** for local-spark reintegration. The registered Whole-minus-local-sparks comparison was **+0.2140**, independent-trajectory bootstrap 95% CI **[+0.1363, +0.2898]**, Mann–Whitney U = **2036**, p = **5.88×10⁻⁸**, Holm p = **3.53×10⁻⁷**, Cliff’s δ = **0.6288**. Whole also exceeded random-spark and global-reintegration controls; local sparks did not outperform those repair controls after correction.

Functional collapse was detected in 33 Whole, 29 local-spark, 31 random-spark, and 35 global-reintegration trajectories. AQ shifts from episode 1500 to final were descriptive only; no registered test established that they were specific to collapse or predictive of performance. This is counterevidence to the registered collapse-reintegration advantage on this small sequence-prediction task, not a refutation of a general philosophical thesis about intelligence.

## Combined interpretation

The strongest registered claims were not supported: the Kabbalah-derived graph did not recover better than a topology-matched random graph, and repeated collapse/reintegration did not improve the agent’s task performance. Branch 2 detected a corpus difference, but its magnitude and the larger random-letter divergence make corpus composition and English letter statistics the parsimonious interpretation. These results do not show a cryptographic function, causal coupling between Kabbalistic structure and computation, or that reality is malleable because it is code.

Operationally, the study did test three precise translations: (1) graph constraints as parity checks and Tikkun as erasure decoding, (2) AQ as a word-to-zone transform, and (3) shatter/reintegration as controlled parameter deletion and restart. The results delimit those translations rather than resolving the metaphysics.

## Societal follow-up

This experiment collected no public-opinion, institutional, policy, or adoption data, so it cannot establish societal change. A follow-up should track whether these ideas alter public and technical practice, separately from whether the computational analogies work:

1. Freeze a baseline corpus of scholarly/preprint records, public technical documents and repositories, policy/press texts, and openly archived public discussion through 2026 Q4. Pre-register a term lexicon and matched comparison motifs before collecting the post-baseline wave.
2. Collect quarterly through 2027 Q4. Report normalized rates and co-occurrence for “Kabbalah/Numogram as code,” “Tikkun/repair in AI,” and “collapse/reboot as intelligence,” alongside matched control motifs. Count implementation evidence separately from metaphor or metaphysical assertion.
3. Have two blinded coders classify substantive cases; report agreement and adjudication. Link claims of adoption to dated code, design documents, or deployments.
4. Treat time-series growth as diffusion, not causation. To estimate effects of exposure to these results, add a preregistered practitioner panel or randomized reading study with matched controls and measure both stated interpretation and actual design choices.

The operational protocol, codebook, timing, and causal limits are specified separately in `SOCIETAL_FOLLOWUP_PROTOCOL.md`. It is a prospective follow-up; no societal-change observations were collected for this report. It should not be folded into the present computational result.

## Provenance and limits

Branches 1 and 3 ran under protocol v1.4 from commit `62dce31afd9372ff4b8f7690d4e438457088729d`; Branch 2’s successful corpus run used v1.9, preregistration SHA-256 `33afd0fd2af1d7dc61a7069bacf40e4dea43f13bdb849e3d2c4068664a127b6d`, commit `febdb682cc077f970d32daf1b395821ae00e2b14`. All Branch 2 acquisition failures before the successful v1.9 run are recorded in Amendments 5–9; none of their pages or partial corpora entered the successful analysis.

The completed artifacts are checksummed and linked in `results_index.json`. The exact original ZIP archives from all three GitHub Actions runs are also committed under `artifact_archives/`; their SHA-256 digests match GitHub's artifact digests. This preserves Branch 2's raw corpus/source snapshots and Branch 3's 267 MB uncompressed episode log inside the original archives. The Actions copies expire on **2027-03-06 23:29:07 UTC** for Branches 1 and 3 and **2027-03-07 00:14:14 UTC** for Branch 2; the committed copies remain in the repository after those workflow artifacts expire.

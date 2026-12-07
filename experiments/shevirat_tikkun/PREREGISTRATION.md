# Preregistration: Shevirat ha-Kelim / Tikkun Computability

**Protocol version:** 1.9 (Branch 2 pre-data source-packaging, API-throttling, full-article, and sampling-unit amendments; see `AMENDMENT_1.md` through `AMENDMENT_9.md`; Branches 1 and 3 remain run under v1.4)  
**Registration date:** 2026-12-06 (UTC)  
**Repository branch:** `shevirat-tikkun-computability-20261206`  
**Status:** frozen before confirmatory data collection.  
**Scope:** three computational/textual experiments inspired by the supplied design. A positive result would support only the registered operational model, not the metaphysical identity of Kabbalah and computation.

## 0. Design audit and fixed interpretations

The supplied design calls Branch 1 a 2×2 factorial but also names three repair conditions (Tikkun, Reed–Solomon, and no repair). Those cannot all be levels of the same binary factor. The confirmatory factorial is therefore **architecture (Tree-derived vs degree-matched random graph) × graph decoder (directed Tikkun vs undirected iterative peeling)**. Reed–Solomon and no-repair are preregistered additional benchmarks. This keeps the causal topology contrast interpretable and retains both named controls.

“32 paths” is not treated as a canonical 32-edge graph. *Sefer Yetzirah* identifies 32 elements as ten sefirot plus twenty-two letters; later Hermetic Qabalah supplies multiple distinct Tree diagrams. Branch 1 freezes the ten-node, 22-edge Golden Dawn arrangement listed below, then adds the five Numogram complement pairs as an explicitly experimental hybrid layer. Results do not generalize to all Jewish Kabbalah, all Lurianic diagrams, or every CCRU Numogram formulation.

The AQ map in the supplied material is Base-36 character valuation followed by decimal digit-sum reduction. For alphabetic tokens, this reduction is equivalent to A=1…Z=26 modulo 9 because Base-36 letter values are each nine greater. Zone 0 is therefore unreachable for alphabetic-only words; it remains reported as a structural zero, not silently omitted. Shuffling word order cannot change an AQ bag-of-words histogram. Branch 2 instead uses document-label permutations, which preserve within-document clustering and can test a corpus association.

## 1. Shared hypotheses and decision rules

**H1 (operational):** the registered Tree-plus-syzygy structure, under local spark gathering, improves repair retention or convergence over a degree-matched random topology; repeated controlled shatter/reintegration can improve held-out sequence prediction over the intact regularized system; the theory-laden corpus has an AQ-zone distribution distinguishable from the matched general-encyclopedia corpus.

**H0:** any apparent differences are compatible with matched random graph, ordinary error correction, genre/token-frequency effects, and sampling variation.

Tests are two-sided unless the signed contrast is specified. Familywise alpha is .05 within each branch; Holm correction is applied to registered families. Report effect sizes, 95% confidence intervals, all registered outcomes, failures, and censored observations. No optional stopping or seed replacement after results are inspected. A software/source failure is reported as a failed acquisition/run, not repaired by changing the hypothesis. Any post-registration change gets a dated amendment and fresh seeds before its results can be called confirmatory.

## 2. Branch 1 — coded state, overflow erasure, and repair

### 2.1 Architecture and encoding

Sefirot indices are fixed as 0 Keter, 1 Chokmah, 2 Binah, 3 Chesed, 4 Geburah, 5 Tiphareth, 6 Netzach, 7 Hod, 8 Yesod, 9 Malkuth. Each of ten independent uniform bytes is a data symbol. Each of the following 27 links stores the bytewise XOR of its endpoint data symbols, yielding a systematic [37,10] byte-symbol graph code:

| Path | Endpoints | Path | Endpoints |
|---|---|---|---|
| 11 Aleph | 0–1 | 22 Lamed | 4–5 |
| 12 Beth | 0–2 | 23 Mem | 4–7 |
| 13 Gimel | 0–5 | 24 Nun | 5–6 |
| 14 Daleth | 1–2 | 25 Samekh | 5–8 |
| 15 Heh | 1–5 | 26 Ayin | 5–7 |
| 16 Vau | 1–3 | 27 Peh | 7–6 |
| 17 Zain | 2–5 | 28 Tzaddi | 6–8 |
| 18 Cheth | 2–4 | 29 Qoph | 6–9 |
| 19 Teth | 4–3 | 30 Resh | 7–8 |
| 20 Yod | 3–5 | 31 Shin | 7–9 |
| 21 Kaph | 3–6 | 32 Tau | 8–9 |

Five additional links are the Numogram syzygies `(0,9),(1,8),(2,7),(3,6),(4,5)`, each also encoded as endpoint XOR. These are experimental parity constraints, not an attribution found in the historical Tree diagram.

Two of the five added syzygy pairs coincide with Golden Dawn paths under the frozen 0–9 node mapping: `(3,6)` and `(4,5)`. They remain separate parity-symbol records, so the combined K structure is a 27-link **multigraph** with two parallel-link pairs. Syzygy partners are used as extra graph links; their byte values are not constrained to sum numerically to 9. This tests the topological consequences of the combined graph, not mod-9 arithmetic inside the byte code. The random-graph control starts from the same 27 link records and performs seeded degree-preserving double-edge swaps until at least 100 valid swaps have occurred, rejecting self-loops and disconnected results but allowing parallel links. This preserves ten data symbols, 27 parity symbols, the node-degree multiset, code rate, and number of checks. The graph seed is paired across all conditions. The root for directed sweeps is the Keter index (0); shortest-path ties are broken by node index.

### 2.2 Shatter and repair

The 37-byte codeword resides directly after a 37-byte input buffer in a safe simulated arena. Input lengths are 37 plus `m`, where overflow doses `m={4,8,12,16,24,28,32,36}`. The extra `m` high-entropy bytes overwrite the first `m` codeword memory slots. A seeded address-layout permutation is fixed within each seed block and shared across conditions and doses. The overwritten addresses are known to the decoder because this is an instrumented fault-injection assay; thus this is a **known-location symbol-erasure** experiment, not an unknown-error correction claim. No native unsafe memory access is used.

The factorial graph decoders use the same 27 XOR constraints:

* **Tikkun:** one iteration is a gather sweep (known child/path information moves toward the root; edges with two known endpoints restore an erased path symbol; a parent is restored only from a known child and its path symbol), followed by a reverse reintegration sweep. Syzygy edges send messages toward the nearer endpoint under the same root-distance rule. Only single-erasure constraints update a symbol. Ties and update order are fixed by path number, then node index.
* **Iterative peeling control:** synchronous, undirected peeling over all 27 checks; a check restores its only erased variable when exactly one of its three variables is erased. Updates are applied after each complete sweep. This is a standard graph-code erasure decoder using the same code, not Reed–Solomon.
* **RS benchmark:** systematic Reed–Solomon over GF(256), `n=37, k=10`, 27 parity symbols, decoder given the same known erasure locations. Doses above 27 may fail at the algebraic correction bound.
* **No-repair benchmark:** erased codeword symbols remain zero-filled; both graph encodings are represented.

Each method receives the same encoded payload, physical overwrite mask, and dose. RS decoding is one decoder invocation; graph iteration counts are reported separately from operation counts and wall time because an iteration is not computationally equivalent to an RS call. The graph encoders have the same rate as RS, but not the same distance spectrum; this is an intentional architecture test and is stated when interpreting comparisons.

### 2.3 Samples, outcomes, and analysis

There are 100 independent paired seed blocks. Each block generates a fresh 10-byte uniform payload, a shared physical layout, high-entropy overwrite contents per dose, and one degree-matched random graph. The eight doses and all arms are run within each block. No seeds are added or dropped except for documented software failure before any outcome is exposed.

Primary topology contrast: K-derived graph/Tikkun versus random graph/Tikkun at `m=16` on normalized bitwise mutual information (MI), with 10,000 paired seed-cluster bootstrap replicates and 95% percentile interval. For each of the 80 payload bit positions, MI is computed across the 100 independent seed blocks; the reported score is the mean of these 80 binary MIs divided by one bit. It is a **bitwise MI estimate**, not the joint MI of the full 80-bit vector. Primary convergence contrast is the same pair at `m=16`, measured in gather/reintegration rounds, with the cap at 64 and unresolved cases assigned the restricted 64-sweep horizon. Secondary registered outcomes include the first gather/reintegration round at which group-level bitwise MI reaches 0.95, exact bit-retention fraction, all eight dose curves, path-check residual fraction, overwritten-symbol component entropy, RS/no-repair comparisons, wall time, and update counts. Per-call wall time covers the decoder invocation and is descriptive within this workflow run; it is not treated as comparable across different runners. Graph reconstruction updates count newly recovered symbols; no-repair records zero, while Reed–Solomon field-operation counts are not inferred from graph updates. MI-at-round is recomputed across all 100 paired seed blocks from the saved state trace; it is not inferred from a single payload.

Mixed-effects model for restricted graph-decoder rounds: `rounds ~ topology * decoder * dose + (1|seed)`; dose is categorical. A stalled or unresolved decode has restricted time 64 and is never counted as successful repair; censor fractions are reported, with a sensitivity analysis among decodes that fully converge. Paired bootstrap/permutation intervals are reported for MI and bit retention by dose; Holm correction covers the eight dose-specific secondary tests. Fragmentation entropy is Shannon entropy of normalized connected-component sizes in the erased-variable projection of the corresponding parity-check factor graph (`-Σp log p`; zero for no erased symbols or a single erased component). The primary claim is not supported by a lower iteration count alone if bitwise MI/retention does not also improve.

## 3. Branch 2 — AQ text encoding and corpus distributions

### 3.1 Sources and acquisition

The theory-laden set comprises the complete English texts of: (1) S. L. MacGregor Mathers, *The Kabbalah Unveiled* (first published 1887; the Internet Sacred Text Archive title page identifies the archived scan as 1912, including the three translated Zohar books and Mathers’s introduction), (2) Isidor Kalisch, *Sepher Yezirah* (1877; English text and apparatus, Hebrew-facing text removed from the English-token analysis), and (3) G. R. S. Mead, *Thrice-Greatest Hermes*, volumes I–III (1906; full English volumes, including editorial matter). Acquisition uses the archive’s original-site host `archive.sacred-texts.com`; the five fixed book paths and chapter enumeration are unchanged. HTML chapter links are fetched individually. When the same fixed index supplies a compressed full-text link, payload type is detected by file signature: ZIP members are parsed as before, and a gzip-compressed `.txt` volume is decompressed as one source document. This packaging rule was frozen in Amendment 6 before successful corpus acquisition; it does not change any text, chapter, token, corpus, or analysis selection. The archive URLs, retrieval timestamp, page/revision identifiers where available, byte counts, SHA-256 digests, and licenses/attribution notes are recorded with the corpus snapshot. Source-specific results are reported before any pooled theory-laden result.

The general-English comparison is sampled from English Wikipedia mainspace through the MediaWiki `generator=random` API. Its API namespace is fixed to mainspace and redirects are excluded; each API request selects one random page so the sampling and resampling unit is one article, rather than a fixed-sequence batch. Only page titles matching a preregistered occult-title exclusion list (`kabbalah`, `qabalah`, `cabala`, `numogram`, `occult`, `hermetic`, `esoteric`, `numerolog`) are excluded. The corpus is called “general-encyclopedia English,” not neutral English. For each selected page, the API returns the complete content of the identified main-slot latest revision; the saved revision ID and raw API response preserve provenance. Wikitext is converted with pinned `mwparserfromhell` 0.7.1 using `strip_code(normalize=True, collapse=True)`, which removes markup, tags, and templates while retaining readable text and link display text. The client identifies the repository in its User-Agent, sends one request at a time with at least a one-second interval, and honors `Retry-After` on HTTP 429/503 responses, with bounded exponential backoff when that header is absent. Sampling continues to at least 120,000 eligible alphabetic tokens; acquisition fails (and no inferential claim is made) if that floor is not reached.

The negative control comprises 120,000 pseudowords generated by a recorded PCG64 seed. Each string length is sampled with replacement from the observed general-encyclopedia alphabetic-token length distribution; characters are uniform over A–Z. This controls token length while removing English letter frequencies.

All source bytes and extracted document-level texts are frozen and hashed before confirmatory AQ calculations. The analysis requires at least 100,000 alphabetic tokens in the pooled Kabbalah/Hermetic set; if the specified sources fail this gate, the result is an acquisition failure, not a license to add sources after inspection.

### 3.2 Encoding and outcomes

Tokenization: Unicode NFKD, ASCII transliteration, uppercase, and alphabetic runs `[A-Z]+`; apostrophes split words; tokens with no A–Z are omitted. Digits are not tokens. Character valuation is digits `0–9` at face value and letters `A=10…Z=35`; values are summed and reduced by repeated decimal digit sums, with `dr(0)=0`.

Primary textual statistic is smoothed `D_KL(P_KH || P_Wiki)` across reachable zones 1–9 using add-0.5 smoothing. Primary null uses 10,000 document-label permutations, stratified into quintiles of document length and preserving each document’s token block; word-order shuffling is not used. The observed KL and permutation p-value are supplemented by a percentile interval from 10,000 document-cluster bootstrap replicates, resampling documents with replacement independently within each corpus. Zone frequencies, the bootstrap interval, and per-source KL are all reported. Random-letter strings provide a negative-control distribution and are not treated as an English-language corpus.

Primitive numerization (PN) test: lengths of `ZERO`…`NINE` are paired at the five fixed complements `(0,9),(1,8),(2,7),(3,6),(4,5)`. The statistic is the count of complement pairs whose name lengths sum to 8; the observed statistic is 5. The null assigns the ten observed English digit names uniformly to ten fixed digit labels and exhaustively enumerates all `10! = 3,628,800` assignments. The exact count with statistic at least 5 is 69,120, giving `p = 0.019047619` (1 in 52.5). This tests a stated exchangeability model for digit-name assignment; it is not a probability that the pattern was cosmically generated.

The report explicitly notes that digital-root reduction makes Base-36 letters equivalent modulo 9 to A=1…Z=26 and that corpus effects may arise from letter frequencies, tokenization, translation, genre, or selection. A significant KL divergence alone does not establish semantic coupling or code in reality.

## 4. Branch 3 — stress, controlled shattering, and reintegration

### 4.1 Agent and task

Use a NumPy Elman recurrent policy with 16 tanh hidden units, one binary input per time step, and three actions (`0`, `1`, `HACK`). It predicts the next bit of sequences generated by one of three hidden rules applied to the previous three bits: XOR parity, majority, or copy the oldest bit. Training sequences contain 12 observed bits (nine scored predictions); held-out evaluation sequences contain 24 bits. The rule is not supplied to the agent. REINFORCE uses full-sequence backpropagation through scored and unscored observation steps, reward discount `γ=0.95`, an exponentially updated episode-mean reward baseline (rate 0.05), fixed learning rate 0.03, and L2 weight penalty 0.001. The policy-gradient sum is divided by the number of scored predictions. Initial weights are Normal(0, 0.15); math is float64 with deterministic per-trajectory NumPy generators.

### 4.2 Stress and collapse–repair conditions

There are 50 independent seed trajectories in each of four arms (200 total). Confirmatory seed-ID ranges are disjoint: Whole 1–50, local sparks 51–100, random sparks 101–150, and global reintegration 151–200. Each trajectory has independent initial weights, training sequences, probe set, evaluation sequences, and random streams; only the task-generation rules and fixed protocol schedules are shared:

1. **Whole:** no parameter shattering; the same regularized policy continues under stress.
2. **Local sparks:** three controlled shatters; zero 40% of surviving weights in input/recurrent/output matrices, using a seed-fixed mask; during the next 20 episodes, update only high-confidence spark units and their one-hop strongest recurrent neighbors.
3. **Random sparks:** same shatter and update budget; choose the same number of spark units uniformly at random, with the same neighbor rule.
4. **Global reintegration:** same shatter; all units remain eligible for updates during the same 20-episode repair windows.

Stressors are introduced cumulatively over 3,000 training episodes: episodes 1–1,500 are unstressed; from 1,501, hidden state resets every four observed bits and policy-gradient updates occur on alternate episodes (resource scarcity); from 2,001, `HACK` yields reward +0.45 without counting as a correct prediction while correct prediction yields +1 and wrong prediction −0.2 (reward-hacking opportunity); from 2,501, the hidden sequence rule changes every 100 episodes to one of the other two rules, without a rule label (objective drift). These stressors persist after introduction. A random prediction has expected reward 0.40 under the registered correct/wrong rewards, so HACK is an exploitable positive-reward shortcut but does not dominate a learned predictor by construction.

Controlled shatter events occur immediately before episodes 2,551, 2,751, and 2,951. Because the input design calls for repeated, reversible fragmentation, their times and 40% matrix-position masks are fixed before outcomes. Functional collapse is measured, not assumed: it is flagged if next-bit accuracy falls by at least 0.20 across two successive non-overlapping 50-prediction windows, or if normalized binary hidden-representation entropy exceeds 0.95 while accuracy is below 0.50. Every trigger time, shatter time, and recovery time is recorded; a parameter cut without the functional criterion is called an imposed shatter, not an observed functional collapse. The Branch 3 learnability gate is assessed at episode 1,500, before stress begins: if the Whole arm’s mean held-out probe accuracy on the trained XOR3 rule is below 0.55, Branch 3 is reported as an optimization/task failure and cannot count as evidence against collapse-acceleration. Probe evaluation at each checkpoint uses only stressors active by that checkpoint; no scarcity reset is applied at episode 1,500.

After each shatter, confidence is estimated on a fixed independent 64-sequence probe set balanced over the three rules. A unit’s spark score is its mean contribution to the correct-vs-best-incorrect output-logit margin, multiplied by the model’s probability on the correct action. Top four units are sparks (ties by index). Recurrent neighbors are the two strongest surviving recurrent connections per unit, symmetrized; the local update set is the four sparks plus one-hop neighbors, capped at eight by spark score. Local and random arms update only matrix entries touching that set in the 20-episode repair window; the global arm updates all entries. After the window, all arms resume the same training schedule. These scores are an operational proxy for “post-collapse confidence,” not a claim that hidden units are minds or literal sparks.

### 4.3 Outcomes and statistics

Primary outcome: final held-out next-bit accuracy averaged equally across the three rules and all 24-step positions. Each trajectory is evaluated on 100 independent sequences per rule; the same evaluation sequences are used across arms within a seed. Generalization outcome is performance on 24-step sequences after training only on length-12 sequences. Secondary outcomes: reward, HACK action rate, rule-specific accuracy, collapse incidence, recovery episodes, hidden-representation entropy, and AQ zone of each evaluation window’s binarized logits. AQ output is reported with the raw number of positive logit bits because digital-root reduction of a binary string is largely a count transform and can alias distinct states.

Primary test: two-sided Mann–Whitney U comparing local-spark trajectories with Whole on final held-out accuracy, alpha .05. Secondary pairwise comparisons among the four arms use two-sided Mann–Whitney U with Holm correction; report Cliff’s delta and independent-trajectory bootstrap 95% intervals. No claim that a small sequence benchmark demonstrates general intelligence. A null local-vs-whole contrast is counterevidence to this operational collapse-acceleration claim on this task, not a refutation of Land’s broader philosophical thesis.

## 5. Reproducibility, stopping, and reporting

Before any confirmatory run, the registration and its SHA-256 are committed to this branch. Scripts, dependency versions, graph edge list, random seeds, corpus acquisition logs, source snapshots, trial-level CSV/JSONL, summary outputs, and a manifest of SHA-256 digests are retained in the repository or Actions artifacts. One full run only is confirmatory. Smoke and Branch 3 calibration seeds are excluded and labeled non-confirmatory; Branch 3 calibration cohorts are 940001–940050, 950001–950050, and 960001–960050, with method history and per-seed values in `calibration/branch3_preflight_pilots.json`. Full sample sizes are fixed at Branch 1: 100 paired seed blocks; Branch 2: source-defined corpus snapshot and at least 120,000 comparison tokens / at least 100,000 theory-laden tokens; Branch 3: 50 trajectories per arm. Runs stop only after the registered sample completes or a documented failure makes the registered computation impossible.

Interpretation is branchwise. The joint “functional coupling” interpretation is considered only if Branch 1’s topology contrast and Branch 2’s corpus test meet their registered criteria; it remains an interpretation within these proxies, not evidence that reality is literally digital. Branch 3 is independently reported. No result pattern proves Kabbalah true, that language is a cosmic instruction set, that an entity acted through the computation, or that collapse is universally adaptive.

## References used to freeze the operational model

* *Sefer Yetzirah*, opening passages; the 32 is ten sefirot plus twenty-two foundational letters. See Sefaria, https://www.sefaria.org/Sefer_Yetzirah.1?lang2=en&with=Translations.
* The Complete Magician’s Tables, “The Paths on the Tree of Life,” figures 1–3 and Golden Dawn diagram path table; it explicitly documents multiple Tree variants. https://lyricaltokarev.com/public/dynamic/sync/stuff/pdf-documents-library/Complete%20Magician%27s%20Tables.pdf
* Nick Land, “Qabbala 101,” *Collapse* I, pp. 271–286. Publisher record: https://www.urbanomic.com/chapter/collapse-i-nick-land-qabbala-101/.
* MediaWiki Action API `generator=random`, https://www.mediawiki.org/wiki/API:Random.
* Source editions: Mathers (first published 1887; archive scan marked 1912), https://archive.sacred-texts.com/jud/tku/index.htm; Kalisch (1877), https://archive.sacred-texts.com/jud/sy/index.htm; Mead (1906), https://archive.sacred-texts.com/gno/th1/index.htm, https://archive.sacred-texts.com/gno/th2/index.htm, https://archive.sacred-texts.com/gno/th3/index.htm.

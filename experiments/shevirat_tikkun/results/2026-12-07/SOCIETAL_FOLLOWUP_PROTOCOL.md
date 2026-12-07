# Societal change follow-up protocol

**Status:** prospective protocol; no follow-up observations collected yet.  
**Registration point:** this file is committed alongside the completed experiment report, before the follow-up corpus is assembled.  
**Purpose:** measure whether the Kabbalah/Numogram-to-computation framing changes public discourse or technical practice, separately from whether the computational hypotheses in the completed experiment were supported.

## Question and estimands

Does public availability of this research coincide with increased use of (a) the Kabbalah/Numogram-as-computation motif and (b) collapse/reintegration as an AI design practice? If so, is the change limited to metaphor and discussion, or does it reach reproducible implementations and evaluated systems?

The primary descriptive estimand is the quarterly rate of independently verifiable implementation or evaluation artifacts per 100,000 relevant public technical documents. Secondary estimands are rates of discourse and research use, and the difference in their trajectories from matched comparison motifs. These are diffusion measures. They do not by themselves identify a causal effect of this project.

## Observation periods

- **Retrospective reference:** 2025 Q4–2026 Q3.
- **Transition period:** 2026 Q4. Treat this as a launch/contamination interval, not as a clean baseline, because the project and experiment materials became public during this period.
- **Prospective follow-up:** 2027 Q1–Q4, sampled once per quarter using the same queries and source rules.

For each capture, retain the query, source, collection timestamp, time window, document identifier, retrieval URL, and a content hash. Archive only public, permitted material. Keep a machine-readable inclusion/exclusion log and version the codebook before each wave. If a source does not permit archival, retain its public identifier, metadata, and derived count rather than its full text.

## Source strata and search motifs

Sample four strata independently: scholarly/preprint records; public technical repositories and design documents; policy, press, and professional publications; and public discussion spaces whose terms permit research use. Do not scrape private groups, collect personal messages, or publish personal identifiers.

Before the first follow-up wave, freeze exact query strings and matched controls. Candidate focal motifs are:

1. Kabbalah, Qabbala, or Numogram described as code, computation, information architecture, or a software system.
2. Tikkun, repair, or reintegration described as an AI error-correction or recovery procedure.
3. Collapse, fragmentation, or reboot described as a route to machine intelligence or adaptive improvement.

Matched controls should include generic error-correcting codes in AI, non-Kabbalistic reboot/recovery metaphors, and other esoteric-to-computational analogies. Final terms and controls must be frozen before examining prospective counts; exploratory terms are reported separately.

## Coding and outcomes

Deduplicate reposts and near-identical records. Two coders, blind to the quarter where feasible, classify each eligible record:

| Level | Classification | Evidence required |
|---|---|---|
| 0 | Incidental mention | A term occurs without the focal computational relation |
| 1 | Metaphorical claim | A relation is asserted but no executable method is specified |
| 2 | Operational proposal | A procedure, state representation, or measurable prediction is specified |
| 3 | Reproducible implementation | Public code or a complete executable specification is available |
| 4 | Evaluated adoption | An implementation is run against a stated comparator and reports outcomes |

Primary outcome: unique Level 3–4 artifacts per 100,000 relevant technical documents. Secondary outcomes: Levels 1–4 by stratum; the share of focal records that reach Levels 3–4; and normalized rates for each matched control. Report coder agreement (Cohen’s kappa), disagreements, and adjudications. Preserve links and hashes for every Level 3–4 classification.

## Analysis and interpretation

Publish quarterly counts, denominators, rates, uncertainty intervals, source coverage, and missingness. Compare focal and matched-control trajectories with a preregistered interrupted time-series model only if there are enough pre- and post-period observations and stable denominators; otherwise report descriptive changes. Adjust for source volume and major indexing or platform changes. Do not interpret keyword growth as belief, implementation quality, or causal influence.

To test whether exposure to this work changes practitioner behavior, run a separate, preregistered randomized study with informed participants and matched reading controls. Measure both stated interpretation and an observable design choice. Do not infer that effect from the public-discourse time series.

## Ethics and governance

Use public documents under their source terms, minimize retained text, and avoid individual-level profiling. Seek institutional ethics review before participant recruitment or analysis of sensitive public discussion. Publish the codebook, queries, aggregate data, and analysis code; withhold material when licensing, privacy, or platform terms require it. Record any changes to collection rules as dated amendments before analyzing the affected wave.

## Decision rule

Evidence of societal uptake requires more than increased mentions: the focal motif must show a sustained rise in verified Level 3–4 artifacts, survive comparison with matched controls, and include independently checkable code or evaluation. A discourse-only increase is reported as diffusion of language. Neither outcome would validate the metaphysical claim that reality is literally coded.

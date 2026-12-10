# PHASE 1 — Gate 1 for the germinality work plan (A1, A2, A4)

**Registration status:** sealed by the commit that first adds this file. Confirmatory execution is triggered only by the later commit that adds `SEALED_REGISTRATION_SHA.txt`.

## Registered question

**Do the two strongest sealed history-dependent results in Amelia-0.4 replicate on fresh seed blocks with unchanged code, and is the instrument that evaluates them calibrated?**

This is Gate 1 of the work plan for the paper on informational germinality. It exists because the Phase 5 consolidation and Movement III results cannot be run through Amelia-0.4: no procedure for either exists in any branch of this repository. The Python dynamic Numogram with ProcessFieldMemory (P3.16 onward) is the substrate of record. A replication failure is a finding and removes the corresponding claim from the paper.

A result describes the implemented substrate. It does not establish an external source, a mind, or a Platonic ontology.

## Frozen code

Nothing below is edited by this phase.

- `FullNumogram.py` SHA-256 `b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8`
- `experiments/p316/DynamicNumogram.py` SHA-256 `ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6`
- `experiments/p317/run.py` SHA-256 `1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3`
- `experiments/p320/run.py` SHA-256 `1a9fd4c751dfb0188149a6adf241a993ddad9bb70a0b97a7ebba1965fdf4cb26`
- `experiments/warp_t1/run.py` SHA-256 `e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819`
- `experiments/warp_t2/run.py` SHA-256 `39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd`

The wrapper `experiments/phase1/run.py` loads each frozen runner and changes only its module-level seed constants. It changes no function, criterion, threshold, draw count or arm.

## A1 — Replication of P3.20 (accessibility geometry and mature-PFM transfer)

The full P3.20 design is reproduced unchanged: 96 lineages, 128 developmental steps, the P3.17 shock, 48 probes of 32 symbols split into halves A and B, five focal arms, 24 degree-preserving rewires, 50,000 sign-flip draws.

Fresh seed blocks (replacing 3210000, 3214000, 3215000, 3216000, 3217000):

| Constant | P3.20 | A1 |
|---|---|---|
| LINEAGE_BASE | 3210000 | 3910000 |
| DONOR_SEED | 3214000 | 3914000 |
| PROBE_BASE | 3215000 | 3915000 |
| REWIRE_BASE | 3216000 | 3916000 |
| PERM_BASE | 3217000 | 3917000 |

Claims, evaluated by the frozen runner exactly as in P3.20:

1. **Developmental geometry reconfigured** (`primary_geometry.held`): full-library multivariate p <= 0.01, one Holm survivor at 0.05, same direction in halves A and B.
2. **Transferable mature-PFM geometry** (`pfm_transfer.held`): DONOR_PFM closer to FULL_OWN than to BLANK in both halves, paired p <= 0.01 in each.
3. **Canonical address-privilege** (`canonical_efficacy.held`): descriptive here. P3.20 returned FAIL; this phase does not require a pass.

**A1 verdict.** PASS if claims 1 and 2 both hold. PARTIAL if exactly one holds. FAIL if neither holds.

## A2 — Replication of WARP-T2 (portable Warp-passage trace)

The full WARP-T2 design is reproduced unchanged: 192 lineages, first natural Warp entry from outside {3,6}, five-event passage, common-state release into WARP_OPEN, 64-symbol release probe, ten-component response vector, 50,000 sign-flip draws.

| Constant | WARP-T2 | A2 |
|---|---|---|
| SEED_BASE | 3220000 | 3920000 |
| PROBE_BASE | 3225000 | 3925000 |
| PERM_BASE | 3227000 | 3927000 |

Claims, evaluated by the frozen runner exactly as in WARP-T2:

1. **Portable transformation** (`portable.held`).
2. **PFM carriage** (`carriage.pfm.held`).
3. **Passage beyond entry** (`passage_beyond_entry.held`): reported, not required.
4. **Tensor carriage** (`carriage.tensor.held`): reported, not required. WARP-T2 returned FAIL.
5. **Topology-only validity** (`topology_validity.valid`): required. If false, release normalisation has failed and the A2 verdict is INVALID.

**A2 verdict.** INVALID if topology-only validity fails. PASS if claims 1 and 2 hold. PARTIAL if claim 1 holds without claim 2. FAIL otherwise.

## A4 — Instrument audit

All four checks run in the same workflow. Thresholds are fixed here.

1. **Frozen hashes.** Every file in the Frozen code list matches its hash at execution time.
2. **Replay.** The original P3.20 and WARP-T2 runners are re-run on their original seeds in a clean directory. The canonical JSON of each summary, excluding the `provenance` object, is identical to the committed `results/summary.json`.
3. **Null calibration.** The paired multivariate sign-flip test from P3.20 (`multivar`), run with 999 draws on 300 synthetic datasets of 96 pairs and four correlated components (shared-factor correlation 0.5) with no true difference, rejects at p <= 0.01 in at most 3.0% of datasets, and the registered conjunction (p <= 0.01 and a Holm-adjusted component <= 0.05) holds in at most 3.0%.
4. **Planted detection.** On 100 datasets with a planted shift of 0.3 standard deviations in all four components, the registered conjunction holds in at least 80%.

Synthetic seeds start at 3930000. Checks 3 and 4 test the test, not the substrate.

**A4 verdict.** PASS only if all four checks pass.

## A3 — Withdrawn

The coefficient-hysteresis loop named in the work plan belongs to the TypeScript Governor lineage and has no counterpart in the Python substrate. In this substrate the metastable structure is 3::6 Warp capture, which Block B studies directly through passage length. A3 is not run.

## Gate 1

- **Block B** (germination, with the Warp passage as germ) may proceed only if A4 PASS and A2 PASS.
- **C3** (PFM transplant and ablation) additionally requires A1 PASS.
- Otherwise the unreplicated claim is removed from the paper and the outcome is reported as a finding. No result in this phase is repaired by a second run with different seeds.

## Execution and stopping rules

- Registered seeds are never run before the sealed workflow. Smoke tests use seeds from 3999000 upwards and reduced sizes, and are not data.
- The first complete valid run of each test is the result. A run that fails before any registered lineage completes may be repeated once.
- The workflow runs on GitHub Actions with Python 3.12. Local runs use a different Python minor version; A4 check 2 is the cross-version determinism test.
- The report states the verdict for each test, the claims behind it, the replication-versus-original comparison, and the SHA-256 of every input and output.
- Interpretation uses the register convention: measurement is Register 1, inference from it is Register 2, philosophical reading is Register 3. This phase asserts only Register 1.

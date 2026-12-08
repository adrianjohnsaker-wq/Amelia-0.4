# Review index: repository, commits, data, scripts

Use this file to locate everything needed to check a figure in the manuscript. Commit hashes are full SHA-1 values. Paths are relative to the repository root `Amelia-0.4/`, with the experiment directory `experiments/desire_flow_v5/`.

## Repository

- URL: https://github.com/adrianjohnsaker-wq/Amelia-0.4
- Working branch at this revision: `ccr-83ef0e91-9ph8x3`
- Visibility and archive: **[to be confirmed by the authors before submission]**
- Persistent archive DOI: **[not yet minted — to be created at deposit, e.g. Zenodo, and inserted here]**

## Model and code

| File | Purpose | Pinned or tracked |
|---|---|---|
| `experiments/desire_flow_v5/Numogram.py` | processing system | SHA-256 `2e341b4a…8cdfdf83` (pinned) |
| `experiments/desire_flow_v5/FullNumogram.py` | pinned source | SHA-256 `b6edbe76…fb8fbebdf8` (pinned) |
| `flow5.py` | model, parameters, runner | tracked |
| `flow6.py`, `flow7.py`, `flow8.py` | open, complete and gate-cost variants | tracked |
| `flow9.py` | rewiring path `rewire:β` | tracked |
| `flow10.py` | degree-matched random controls | tracked |
| `flow11.py` | single-swap ablation `single:k` | tracked, `bf192e8a` |
| `IMPLEMENTATION.md` | full implementation specification | tracked |
| `METHODS_STATISTICS.md` | statistical rules and reporting | tracked |
| `SEED_SET_FIGURES.md` | per-register figures on their own seed sets | tracked |
| `config/parameters.json` | v5 parameters | tracked |
| `config/canonical_edges.json`, `config/open_edges.json`, `config/complete_edges.json` | exact directed edge lists | tracked |

## Registers: registrations (seals), analysers, results and data

| Register | Seeds | Registration (seal) | Analyser | Result document and commit | Per-seed data |
|---|---|---|---|---|---|
| R1 complete-graph control | 8570–8689 | `a4e6a9c0b7939f12128e193c4fc82f001f128f97` | `analyze_register1.py` (`5421271262adb77b46bdc20ddd770b09c6028da1`) | `REGISTER_1_RESULT.md` `f807e5095581508ef030858a492586be8782ff1a` | `register1_8570-8689.jsonl` |
| R1 topology test (H2) | 8330–8389 | `136b990f7386a9b3c874798a4b6898046ea9822f` | `analyze_topology_test.py` | `TOPOLOGY_TEST_RESULT.md` `849e74c652c91caa41aafd6650c12b53aefc9c12` | `topology_test_8330-8389.jsonl` (analysis: `topology_test_analysis.txt`; both committed in `849e74c652c91caa41aafd6650c12b53aefc9c12`) |
| Open-topology test (H-open) | 8390–8449 | `97488d49e912c25cb1c8fc676d6c1a424770fac0` | `analyze_open_test.py` | `TOPOLOGY_OPEN_TEST_RESULT.md` `4a5e559115d488eddf0c5c18698f78050e32e3c8` | `open_test_8390-8449.jsonl` |
| R2 topological mechanism | 8690–8809 | `be2e92b880c861b9c2c920b069a44d69010f962d` | `analyze_register2.py` (`4fc20b506ffe98e49ed0de4a7950dd9ac990b971`) | `REGISTER_2_RESULT.md` `c34485cff2941e1ee35f1b287ffa1dc772462bec` | `register2_8690-8809.jsonl` |
| R3 rewiring sweep | 8810–9209 | `c700bef305f257ebdc28e470fa2c31a42a3333e9` | `analyze_register3.py` | `REGISTER_3_RESULT.md` `23852b0260253ef9d4a867fb651fffc6ab02368a` | `register3_8810-9209.jsonl` |
| R4 cost of processing | 9210–9809 | `ba489191bdc5d7188d8a977416c6b91c8e2d6460` | `analyze_register4.py` | `REGISTER_4_RESULT.md` `159566e58ee063878a9c961a05b320b48c684d85` | `register4_9210-9809.jsonl` |
| R5 fan-out-only controls | 9810–10209 | `b5a374915efa3788b2c5f2a9cfe67a0e81c0c656` | `analyze_register5.py` | `REGISTER_5_RESULT.md` `0f6eb0f7a23f22d75d41d76788f6e62fda2ac6a8` | `register5_9810-10209.jsonl` |
| R6 break-point test | 10210–11009 | `be30cde4c8b1fafd5ccf4c78673f5d5d303694b3` | `analyze_register6.py` | `REGISTER_6_RESULT.md` `d748f6608df242f34a96bde016a0c0427a758a1b` | `register6_10210-11009.jsonl` |
| R7 first-swap ablation | 11010–11409 | `bf192e8ae4b49e8f2a88efb961eb1e710b18fdef` | `analyze_register7.py` | `REGISTER_7_RESULT.md` `4f87773f4a583f62f3bf9c1f98850fea683a4192` | `register7_11010-11409.jsonl` (merged); raw 50-seed chunks `register7_11010-11059.jsonl` through `register7_11360-11409.jsonl` (committed in `777362c005c7293e8fa935502b7040306f03a036`) |
| R8 positive-flow features | 11410–11609 | `255d3cc5` (programme, with `flow12.py`, `run13.py`, `analyze_register8_13.py`) | `analyze_register8_13.py` | `REGISTER_8_13_RESULT.md` `f574421f383499e7e3368279538bf17384b8f6d6` | `register8_11410-11609.jsonl` (chunks `chunk_R8_*`) |
| R9 density family | 11610–11909 | `255d3cc5` | `analyze_register8_13.py` | `f574421f383499e7e3368279538bf17384b8f6d6` | `register9_11610-11909.jsonl` (chunks `chunk_R9_*`) |
| R10 recording | 11910–12209 | `255d3cc5` | `analyze_register8_13.py` | `f574421f383499e7e3368279538bf17384b8f6d6` | `register10_11910-12209.jsonl` (chunks `chunk_R10_*`) |
| R11 refrain | 12210–12509 | `255d3cc5` | `analyze_register8_13.py` | `f574421f383499e7e3368279538bf17384b8f6d6` | `register11_12210-12509.jsonl` (chunks `chunk_R11_*`) |
| R12 residual subject | 12510–12809 | `255d3cc5` | `analyze_register8_13.py` | `f574421f383499e7e3368279538bf17384b8f6d6` | `register12_12510-12809.jsonl` (chunks `chunk_R12_*`) |
| R13 in-degree control | 12810–13109 | `255d3cc5` | `analyze_register8_13.py` | `f574421f383499e7e3368279538bf17384b8f6d6` | `register13_12810-13109.jsonl` (chunks `chunk_R13_*`) |
| R14 external stream read back at exits | 13110–13409 | `4c4c0e67` (`REGISTER_14_EXTERNAL_STREAM.md`, with `flow14.py`, `run14.py`, `analyze_register14.py`) | `analyze_register14.py` | `REGISTER_14_RESULT.md` (data and analysis `09f07ca5`) | `register14_13110-13409.jsonl` (chunks `chunk_R14_*`) |

Register 14 runs in six 50-seed chunks (`run14.py`, run in sequence). Its analysis is `analysis_register14.txt`.

Programme 8–13 runs in 50-seed chunks (`run13_chunk.py`, `run_programme_chain.sh`; `run_programme_resume.sh` after the container restart). Its analysis is `analysis_register8_13.txt`.

Analysis outputs are in `analysis_register*.txt` (R1–R7 as applicable). The R7 output is `analysis_register7_11010-11409.txt`.

Earlier pilot and confirmatory material (not used for R1–R7 results): `confirmatory_8200-8249.jsonl`, `pilot_v5_8142-8161.jsonl`, `balance_coarse_8450-8569.jsonl`, `CONFIRMATORY_REPORT.md`, `analysis_confirm_v5.py`.

## Documents and manuscript

| Document | Commit | Role |
|---|---|---|
| `PAPER_BLUEPRINT_CORRECTED.md` | `79105b773290f1707d4680fb4f820efaf11aa50a` (updated later in R5–R7 commits) | authority for empirical claims |
| `FINDINGS_CLAIMS_AUDIT.md` | `70e1cb1339a09a121cfde31cb209cae6d787d67c` | audit of earlier overreaching claims |
| `MANUSCRIPT_DRAFT.md` | v0.3 at `e187679944d959f5bb6c2022817f2ee79924739e` | manuscript text |
| `library/MANUSCRIPT_DRAFT_v0.3.docx` | `e187679944d959f5bb6c2022817f2ee79924739e` | Word version of v0.3 |

## Pre-registration and seal discipline

Every register's seal is the commit of its registration file, made before any run on the registered seeds. The commit history can be checked with `git log -- <registration file>`. Consumed seed ranges are listed in each registration. The R7 structural checks (validity by k, first-swap placement) were run on seeds 8810–9209, which were consumed by R3; they used no outcome data. One smoke test of the single-swap code path ran on seed 8200 (a consumed seed) before R7's seal; its printed counts were not analysed and are not used (disclosed in `REGISTER_7_SINGLE_SWAP.md`).

## Reproduction

1. Check out the commit that holds the result document for the register of interest.
2. Install the versions in `IMPLEMENTATION.md` §1.
3. Run the register's runner with its seed range, or use the per-seed data file directly.
4. Run the register's analyser on the per-seed file. It regenerates the figures in the result document.

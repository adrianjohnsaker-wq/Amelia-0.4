# Supplementary additions to "Silent code protects" (Draft 9)

*Policy (author, 26 December 2026): a study enters the main paper only if it amplifies the philosophical basis or reveals something interesting and original. Otherwise it is reported here. Every registered study is listed, so nothing is dropped silently.*

## S1. BASE-4: does the engine respond to how the heat's energy arrives, or only to its sum?
Registered and sealed by public commit 86097b83b4d24b7db736a0d7f2f5f05e52369302 (26 December 2026); results at 44bf50caa1a3f49953872ee3d2ccef80337855cc; result files SHA-256 a5bfe0772e7e76b2f605b58df36b96ec8c0fd3b35908787019b8a28ce81e0785 (hybrid) and c77e23021c78a7e814e5e1e6b6699087153c485d8bab6b1a89ac2adf12ebdf89 (canonical). Seeds 218000001 to 218001000 per topology (development seeds 218099901 to 218099940). Gates passed in both topologies before and after the cohort; replay of 48 seeds per topology, 0 mismatches. Code and registration: `experiments/cybergothic_lumpy/`.

**Design.** BASE-3's ecology; in six arms a melting host gives up 35% of its energy: to all other hosts at once (smooth), to one random host (rand1), to the poorest (poor1), to the richest (rich1), or accumulated and delivered as a lump every 20 units to all hosts (burst_all) or to one random host (burst_one). Natural and heat-none arms as before. Holm over twelve claims per topology; equivalence margins ±5 hosts and ±0.15 nats.

**Results (hybrid / canonical).**
* All hosts against one random host: +0.2 hosts [−3.1, +3.4] / −1.0 [−3.8, +1.7]; entropy +0.03 [−0.01, +0.08] / +0.00 [−0.05, +0.05]. Inside both margins.
* Lumps to all hosts against continuous delivery: hosts −2.1 [−5.3, +1.2] / +1.0 [−1.7, +3.7]; entropy −0.05 [−0.09, −0.00] / −0.02 [−0.06, +0.03]. Not supported after Holm.
* Lumps to one host against a random host: entropy −0.10 [−0.14, −0.05] / −0.12 [−0.17, −0.07] (supported); hosts −3.5 / −0.7 (not supported).
* Richest against random host: entropy −0.18 [−0.22, −0.13] / −0.21 [−0.26, −0.16] (supported); poorest against richest: entropy +0.15 [+0.11, +0.20] / +0.19 [+0.14, +0.24] (supported); poorest against random host: hosts −4.6 [−7.7, −1.4] (supported) / −2.7 [−5.4, +0.1].
* Gains over no return: +11.8 to +16.6 hosts (hybrid), +11.2 to +13.9 (canonical); hosts per 100 energy units delivered 12.5 to 18.2 and 11.0 to 14.8.

**Reading.** The engine adds the energy up and is indifferent to where and when it lands when the recipient is random. It is not indifferent to who receives it: concentrating it on the richest host narrows the lineages the living are spread over, and flattening beats steepening on diversity. This does not support reading the dose as an intensity that drives difference (the registered Deleuzian reading predicted steepening to win), so the main paper (section 5.5) describes the dose as a quantity and claims nothing about intensity. The one possibly original point is a cost of concentration on the strong, a Matthew-effect in reverse for lineage diversity; it is a single-engine result and the model does not say why it arises.

**Limits.** Delivered totals differ across arms (burst arms about 0.9 of smooth's). The development run overstated the lump effect in canonical (+12.1 hosts against +1.0 in the cohort). One engine family, 36 founders, no tail, one horizon.

**Why it is here.** It refines a reading the main paper does not rest on, and it adds no support to the philosophical basis. It is kept as a sealed, replayed study and is listed in the paper's data section.

## S2. ECON-RET (silence x return; residue or noise)
Sealed 5899244b99a4c9bc5127a7616f95abcc874724f0; 1,000 seeds per mode (219000001 to 219001000); results SHA-256 hybrid 88436c21...98d7, canonical 26d83987...b8d63 (full hashes in `experiments/cybergothic_econ/results_run.log`). Gate passed before and after in both modes; replay audit 48 seeds, 0 mismatches each.
Summary at 240 units (hybrid / canonical; Holm over 22 per mode): see `experiments/cybergothic_econ/RESULTS.md`.

# Per-register figures on their own seed sets

Recomputed from the per-seed data files by direct summation over runs (mean over seeds of novel viable / events and viable / events). Seed sets are not pooled. Do not average values across rows of this table; each row is one register's estimate on one seed set.

| Register | Seeds | n | Cell | nvp | Viable per event |
|---|---|---|---|---|---|
| R1 | 8570–8689 | 120 | C1 canonical | 0.00397 | 0.5177 |
| R1 | 8570–8689 | 120 | C2 flow alone | 0.00139 | 0.4967 |
| R1 | 8570–8689 | 120 | C5 shuffled | 0.00452 | 0.4492 |
| R1 | 8570–8689 | 120 | C7 open | 0.01582 | 0.5269 |
| R1 | 8570–8689 | 120 | CC complete | 0.07951 | 0.1632 |
| R2 | 8690–8809 | 120 | C1 canonical | 0.00394 | 0.5163 |
| R2 | 8690–8809 | 120 | C2 flow alone | 0.00152 | 0.4911 |
| R2 | 8690–8809 | 120 | C5 shuffled | 0.00445 | 0.4534 |
| R2 | 8690–8809 | 120 | C7 open | 0.01555 | 0.5195 |
| R2 | 8690–8809 | 120 | CC complete | 0.07963 | 0.1636 |
| R3 | 8810–9209 | 400 | W00 canonical (β = 0) | 0.00403 | 0.5169 |
| R3 | 8810–9209 | 400 | W25 (β = 0.25) | 0.00455 | 0.4621 |
| R3 | 8810–9209 | 400 | W50 (β = 0.5) | 0.00459 | 0.4562 |
| R3 | 8810–9209 | 400 | W75 (β = 0.75) | 0.00444 | 0.4493 |
| R3 | 8810–9209 | 400 | W100 shuffled (β = 1) | 0.00457 | 0.4620 |
| R4 | 9210–9809 | 600 | C1 canonical | 0.00398 | 0.5163 |
| R4 | 9210–9809 | 600 | C2 flow alone | 0.00137 | 0.5043 |
| R4 | 9210–9809 | 600 | C5 shuffled | 0.00462 | 0.4612 |
| R4 | 9210–9809 | 600 | C7 open | 0.01549 | 0.5227 |
| R4 | 9210–9809 | 600 | CC complete | 0.07963 | 0.1631 |
| R5 | 9810–10209 | 400 | C1 canonical | 0.00405 | 0.5205 |
| R5 | 9810–10209 | 400 | C5 shuffled | 0.00448 | 0.4595 |
| R5 | 9810–10209 | 400 | C7 open | 0.01538 | 0.5205 |
| R5 | 9810–10209 | 400 | RC canonical out-degree random | 0.00395 | 0.5511 |
| R5 | 9810–10209 | 400 | RO open out-degree random | 0.01580 | 0.4865 |
| R6 | 10210–11009 | 800 | B00 (β = 0) | 0.00400 | 0.5183 |
| R6 | 10210–11009 | 800 | B02 (β = 0.02) | 0.00417 | 0.4722 |
| R6 | 10210–11009 | 800 | B05 (β = 0.05) | 0.00434 | 0.4597 |
| R6 | 10210–11009 | 800 | B10 (β = 0.10) | 0.00446 | 0.4576 |
| R6 | 10210–11009 | 800 | B15 (β = 0.15) | 0.00452 | 0.4586 |
| R6 | 10210–11009 | 800 | B20 (β = 0.20) | 0.00449 | 0.4587 |
| R6 | 10210–11009 | 800 | B25 (β = 0.25) | 0.00443 | 0.4549 |
| R6 | 10210–11009 | 800 | B100 (β = 1, shuffled) | 0.00448 | 0.4558 |
| R7 | 11010–11409 | 400 | C1 canonical | 0.00398 | 0.5196 |
| R7 | 11010–11409 | 400 | B02 (β = 0.02 prefix) | 0.00422 | 0.4778 |
| R7 | 11010–11409 | 400 | S1 (first swap alone) | 0.00408 | 0.5030 |
| R7 | 11010–11409 | 400 | S2 (valid seeds only, n = 352) | 0.00411 | 0.5001 |
| R7 | 11010–11409 | 400 | S3 (valid seeds only, n = 321) | 0.00419 | 0.5022 |
| R7 | 11010–11409 | 400 | S4 (valid seeds only, n = 294) | 0.00413 | 0.5044 |
| R7 | 11010–11409 | 400 | S5 (valid seeds only, n = 274) | 0.00418 | 0.5049 |
| R7 | 11010–11409 | 400 | S6 (valid seeds only, n = 279) | 0.00410 | 0.5062 |

R7 means over runs on the seeds indicated. Cells C1 and B02 are on all 400 seeds. S1 is valid on all 400 seeds. The R7 contrasts are paired, so these cell means are not themselves the registered estimands; the estimands are in `REGISTER_7_RESULT.md`.

## Reconciliation of earlier figures

- **Canonical and open viability 0.518 / 0.527.** These are R1's viable values on seeds 8570–8689 (0.5177 and 0.5269), rounded. They are not R4 values.
- **Open minus canonical nvp = +0.0112.** This matches the open-topology test on seeds 8390–8449 (`TOPOLOGY_OPEN_TEST_RESULT.md`, commit `4a5e559115d488eddf0c5c18698f78050e32e3c8`): C7 nvp 0.01523 minus C1 nvp 0.00405 = +0.01118. The viable values for that seed set are 0.5223 (C1) and 0.5232 (C7), not 0.518 and 0.527. Earlier summaries combined the open-test nvp difference with R1's viability, which is not a valid pairing.
- **Open minus canonical nvp, R4 (seeds 9210–9809) = +0.01151.** nvp 0.00398 → 0.01549; viable 0.5163 → 0.5227.
- **Open minus canonical nvp, R1 (seeds 8570–8689) = +0.01185.** nvp 0.00397 → 0.01582.
- **Open minus canonical nvp, R2 (seeds 8690–8809) = +0.01161.** nvp 0.00394 → 0.01555.

The differences differ across seed sets. Each should be quoted with its register and seed range, and none should be pooled.

## Canonical viability across registers (not averaged)

| Register | Seeds | Canonical viable per event |
|---|---|---|
| R1 | 8570–8689 | 0.5177 |
| R2 | 8690–8809 | 0.5163 |
| R3 | 8810–9209 | 0.5169 |
| R4 | 9210–9809 | 0.5163 |
| R5 | 9810–10209 | 0.5205 |
| R6 | 10210–11009 | 0.5183 |

The range across registers is 0.516 to 0.521. The earlier phrase "0.516–0.517 in each register" was incorrect and has been withdrawn.

## Shuffled viability across registers (not averaged)

| Register | Seeds | Shuffled viable per event |
|---|---|---|
| R1 | 8570–8689 | 0.4492 |
| R2 | 8690–8809 | 0.4534 |
| R3 | 8810–9209 | 0.4620 (β = 1) |
| R4 | 9210–9809 | 0.4612 |
| R5 | 9810–10209 | 0.4595 |
| R6 | 10210–11009 | 0.4558 (β = 1) |

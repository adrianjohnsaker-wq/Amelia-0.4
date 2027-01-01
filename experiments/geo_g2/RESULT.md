# GEO-G2 result: PASS, narrowly

Registered at commit 73bfe48, run once. Numbers in `results/summary.json`.

| host given | rupture arm | canonical arm |
|---|---:|---:|
| nothing | 0.153 | 0.267 |
| own wound | 0.275 | 0.326 |
| another lineage's wound | 0.218 | 0.326 |
| own wound, shuffled | 0.224 | 0.336 |
| own passages, no scars | 0.260 | (none) |

- OWN - SHUFFLED = +0.0515 (95% CI 0.043 to 0.060). Passes the 0.05 minimum by
  0.0015; the interval extends below it.
- OWN - OTHER = +0.057 (95% CI 0.047 to 0.067). G1 failed this test.
- Donor Warp occupancy fell from 98% to 19%. 232 distinct passage sets among 240.
- Most of the gain is in the passages: 0.260 without scars, 0.275 with them.
- The canonical arm (G1's design on new seeds and probe) gives OWN - SHUFFLED =
  -0.010. G1's +0.122 did not recur, so it depended on G1's seeds or probe.

## Limits
One probe tape. Passages open toward the input zone, so they record history by
design. Fidelity is low in absolute terms: the wound carries little of the
donor's behaviour.

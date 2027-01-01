# GEO-G1 result: FAIL

Registered at commit c5d8b31, run once. Numbers in `results/summary.json`.

| host given | fidelity to donor |
|---|---:|
| nothing | 0.622 |
| own scars | 0.605 |
| another lineage's scars | 0.604 |
| own scars, shuffled | 0.483 |

- OWN - SHUFFLED = +0.122 (95% CI 0.110 to 0.135): passes.
- OWN - OTHER = +0.001 (95% CI -0.011 to 0.014): **fails**.
- Where scars sit matters, but every lineage's scars sit in much the same place.
  Donors spent 98% of the probe in {3,6}, and 83% of all scar is on the 3<->6
  and self gates.
- Existing strain memory under the same measure: OWN - SHUFFLED = +0.088.

Per the registration, demons and stakes are not registered on this result.

# GEO-G6 result: control PASS, G5 rerun PASS

Registered at commit 45d4109, run once. Numbers in `results/control.json` and
`results/summary.json`.

## Positive control (steps lived of 256)
Wired for own world 246, blank 97, wired for another world 61.
OWN_HAND - OTHER_HAND = +185 (177 to 193).

## G5 in distinct worlds
| agent | steps lived | survived all |
|---|---:|---:|
| canonical | 48 | 0% |
| own wound, shuffled | 80 | 13% |
| blank | 88 | 13% |
| another lineage's wound | 92 | 18% |
| random-rupture wound | 102 | 15% |
| own wound | 189 | 55% |
| outcome-blind | 223 | 73% |

All five gate tests pass: OWN - OTHER = +97 (87 to 108), OWN - RANDOM_RUPTURE =
+87 (76 to 97), OWN - SHUFFLED = +109, OWN - BLANK = +101.

## Against expectation
OUTCOME_BLIND beats OWN by 34 steps (23 to 46). In G5's similar niches it was
63 steps worse. "Blind" applies only to the scars: its passages still open toward
sensed food and survive only if meals refill them. It holds 4.8 passages against
2.3. Its own-against-other specificity has not been tested.

## Limits
These worlds are strongly structured (three favoured zones, 90% route). Meals
after the change of world are confounded with survival to that point. Passages
open toward sensed food by design.

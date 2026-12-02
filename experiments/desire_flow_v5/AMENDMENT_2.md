# Amendment 2 to v5 — processing-only confirmatory licence

Sealed before the confirmatory run. Amends the licence rule in `REGISTRATION.md` (sealed at `6b98b023`). The model, conditions, and hypotheses' definitions are unchanged.

## Operator decision

G-B (topology detectable) failed on the v5 pilot (8142–8161) and on the topology pilot (8270–8329, `TOPOLOGY_PILOT_REPORT.md`). The operator has decided to leave G-B as a fail and to move on to the confirmatory run on the processing-and-flow claims only.

## Licence

The confirmatory run on **8200–8249** is licensed on **G-A, G-C and G-D**, which pass on the v5 pilot (8142–8161) and the topology pilot. G-B is not a licence condition under this amendment.

## Confirmatory hypotheses (licensed)

- **H0 (flow productivity).** Novel viable amalgamations per 10⁵ steps from flow alone (C2) are greater than 0, one-sample. Desire, as a flow, produces novel viable amalgamations.
- **H1 (processing effect, primary).** C1 − C2 > 0 on novel viable per 10⁵ steps. Processing adds novel viable amalgamations to the flow.

Holm correction across H0 and H1. A hypothesis is supported only if its CI excludes 0 in the predicted direction after correction.

Descriptive, reported and not tested: events per 10⁵ steps for desire on (the flow's connection rate), viable per event, distinct outputs, and the means for C1–C6 and D1.

## Not licensed (reported as not resolvable)

- **H2 (topology specificity, C1 − C5).** Not resolvable at this design's precision. G-B failed on both v5 pilots. Any confirmatory contrast on C5 is reported descriptively, not as a hypothesis test.
- **H3 (beyond random, C1 − C6).** Not licensed. Its interpretation depends on the same precision question as H2, so it is reported descriptively only.
- **H4 and H5.** Zero by construction (C3, C4). Reported descriptively only.

## Why this is not a gate change

The sealed gate values (G-A to G-D) are unchanged, and the pilots that license this run are the same ones recorded in their reports. What changes is which hypotheses the confirmatory run tests. This is recorded before the run, and the H2 failure is reported, not hidden.

## Seeds

Confirmatory **8200–8249**, unchanged. Reserve 8250–8269 is untouched.

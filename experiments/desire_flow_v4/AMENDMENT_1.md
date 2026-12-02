# Amendment 1 to Registration v4 — pilot gate

Sealed before any pilot under the amended gate. Amends `REGISTRATION.md` (sealed at `1e50f5b6`). The original registration text is unchanged.

## Why

The sealed pilot gate was **C1 > C4 at the point estimate**. C4 (both off) is zero by construction, because desire off means no events and no outputs. The gate therefore passes whenever C1 is nonzero, and it cannot detect a weak processing effect or a topology effect. The pilot on 8100–8119 passed it trivially (C1 = 1 097.8, C4 = 0).

The original gate is superseded. The pilot on 8100–8119 is recorded as a trivial pass and is not used for the amended gate.

## Amended gate (pilot)

The purpose of the pilot is to check that the instrument can detect the two effects the confirmatory hypotheses depend on. A failed gate means the confirmatory run is not informative and is not licensed.

- **G-A (processing detectable).** Paired bootstrap 95% CI of C1 − C2 on novel viable per 10⁵ steps has a **lower bound above 0**.
- **G-B (topology detectable).** Paired bootstrap 95% CI of C1 − C5 on novel viable per 10⁵ steps **excludes 0**, in either direction. This is the instrument check for H2, specificity against the shuffled topology.
- **G-C (viability informative).** Mean viable per event lies in (0.05, 0.95) for **both** C1 and C2. Carried over from v3 so the gates are the same across the programme.
- **G-D (non-degenerate output).** Minimum distinct outputs across C1 runs is at least 50.

The confirmatory run goes ahead only if all four pass.

## Pilot seeds

**8120–8139** (20 seeds, fresh). Previously used: 8100–8119 (pilot, trivial pass), 8100–8103 (debug). Not used: 8120–8139.

## Notes

- G-C is expected to fail, because viability is about 0.99 under processing. A failure is a result of the instrument, not a reason to change the gate again.
- Changing a gate after seeing a result is the failure mode this programme guards against. This amendment is written before any run on 8120–8139, and the prior pilot is disclosed above.
- Confirmatory seeds (8200–8249) and reserve (8250–8269) are unchanged.

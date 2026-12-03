# Amendment 1 to REGISTRATION_WALKER.md — larger N and fresh items

Sealed before any data for this amendment is generated.

**Reason.** The primary and control runs on items 200 000–229 999 (N = 30 000) failed the stratum gate: zone 1 with target 7 open had 6–7 items, against a required 50 (`WALKER_MAIN_GATE.md`). That stratum has a frequency of about 2 × 10⁻⁴ per item. Its expected count at N = 250 000 would be about 50, which is at the gate, so a shortfall would be likely. Amendment 1 uses N = 400 000, for an expected count of about 80.

**Changes.**
- N = 400 000 items per condition (was 30 000).
- Item indices: **300 000–699 999** (fresh; the 200 000–229 999 range is retained as exploratory and is not used for the decision).
- Unchanged: mechanism, η = 5.0, conditions (primary κ = 1, control κ = 0, amplitude 0.2), estimand, null (R = 1 000), gates, pooling rule, decision rule and labels.

**Gate.** The stratum gate is evaluated on the realized counts. Nothing is changed if it passes. If it fails again, the result is invalid, as registered.

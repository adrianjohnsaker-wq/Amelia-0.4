# GEO-1: geotraumatics in the digit ecology. Does the Plex remember a shock, does a shock leave a scar, does depth matter?

Status: DRAFT, not sealed. Sealing and the cohort run wait for the user's explicit go-ahead.

## Background and what is tested
CCRU's theory-fiction ("Barker Speaks", Ccru: Writings 1997-2003; Moynihan, *Spinal Catastrophism*, 2019) treats the lower strata of the Earth as an unconscious memory bank of shocks (geotraumatics) and the body as a frozen record of shock (spinal catastrophism). The Numogram mapping of strata to zones circulating in secondary summaries is an interpretation, not CCRU canon; it is used here only as a way to name three structural questions that the digit ecology can answer. Nothing about anatomy, posture or geology is tested.
- **B. Memory.** The Plex (zone 0) receives the dead and splices four digits of each into a living Time-Circuit host. ECON-RET found that in ordinary running the content of the returned code does not matter. Under shock, does the shock's own dead carry a record that helps the next shock?
- **A. Scar.** Does a transient shock leave a persistent structural difference after the ecology has recovered?
- **C. Depth.** At equal dose, does a shock that lands in the core strata (plex {0,9}, warp {3,6}) differ from one that lands in the surface stratum (circuit {1,2,4,5,7,8}) or anywhere?

## Protocol (all arms: INTRON-SEL-1's bare ecology, same seed and founders, identical history to t=60)
A shock kills living agents, chosen at random from a separate generator, and leaves their corpses to the engine's own return. Arms (13): reference `noshock`; A `shock1`, `shock1_cut`; B `natural`, `cut`, `random`, `shockdead`, `shocksurv`, `held`; C `plex`, `warp`, `circuit`, `rand3`. Definitions are in the header of `geo_world.py`. In short:
- A and B kill half of the living (fraction 0.5, chosen after a pilot at 0.4, 0.5 and 0.6) at t=60; B kills half again at t=150. C kills exactly 3 agents at t=60, drawn from the stratum (`plex`, `warp`, `circuit`) or from all living agents (`rand3`); only worlds in which every stratum holds at least 3 agents at t=60 are eligible, so the three strata and the control are compared in the same worlds.
- `cut` and `shock1_cut` switch the return off just after the t=60 shock; in the B window (60 <= t < 150) `random` returns four uniform random digits, `shockdead` the opening of a random shock-1 corpse, `shocksurv` the opening of a random shock-1 survivor; `held` keeps shock-1 corpses in the Plex until t=145. Host, timing, necrotic mutation and splice count are the engine's own.
Both engine modes (hybrid, canonical) are run and reported separately, never pooled; a claim counts as supported in a mode only where it passes that mode's own test.

## Design
1,000 seeds per mode (220000001 to 220001000); gate seeds 220090001 to 220090008; development seeds 219199901 to 219199940 are not reused. Outcomes: living hosts (L) and founder-lineage entropy in nats (E). B arms are read at t=240; A and C arms at the late window, the mean of the snapshots at 480, 540 and 600 (the reference itself declines over 60 to 600, so single late times are not used). Seed-cluster bootstrap, 20,000 resamples, RNG from the SHA-256 of `geo-1-v1-<mode>`. Holm at 0.05 over 28 two-sided claims within each mode. Equivalence margins +-5 hosts and +-0.15 nats, as BASE-1 to 4 and ECON-RET.

## Claims (Holm-tested; each in L and E)
**B (memory):** B1 `shockdead - random`; B2 `shocksurv - random`; B3 `held - natural`; B4 `random - natural`; B5 `shockdead - natural`; B6 `natural - cut`.
**A (scar):** **A1 paired window** (primary): `late(shock1 - noshock)`, paired within seed; A2 trend: `late gap - early gap` (early = mean of 120, 180, 240); A3 `late(shock1 - shock1_cut)`.
**C (depth, eligible worlds):** C1 `plex - rand3`; C2 `warp - rand3`; C3 `circuit - rand3`; C4 `plex - circuit`; C5 `warp - circuit`.
Interval flag for every claim: 95% interval wholly inside the margins. Secondary, untested: arm means at every time, extinct counts, realised reinjections per world and in the window, eligible worlds, gaps at single times.

## Readings fixed in advance (a reading is supported only in a mode where its own test passes)
**B.**
- *Memory* (the Plex records the shock): B1 positive and significant in L or E (the shock's own dead beat random digits at the engine's dose). B5 or B3 positive and significant in the same outcome strengthens it; B2 positive alone reads as "surviving code helps", not memory.
- *Restoration without memory*: B1, B2 and B4 each inside the margins (content does not matter) and B6 positive and significant (return matters). This is the reading the pilot pointed to and is stated here so it is not adopted after the fact.
- *Harm from the dead's own code*: B1 negative and significant; reported with its sign.
- Anything else is reported arm by arm as unresolved.
**A.**
- *Scar*: A1 significant with its whole interval below the negative margin (below -5 hosts for L, below -0.15 nats for E). The scar is then called frozen if A2 is inside the margins (the gap neither closes nor widens) and healing-but-present if A2 is positive and significant.
- *Healed*: A1 inside the margins.
- *Persistent but small*: A1 significant and not beyond the margin, or not significant and not inside the margin: reported as unresolved, not as scar or healing.
- A3 negative and significant: the return is needed to keep the ecology from the scar; the return cut leaves extinctions (counted, secondary).
**C.**
- *Depth gradient*: C4 or C5 significant with the same sign in L and E; reported by stratum.
- *No depth effect*: C1 to C5 each inside the margins.
- Anything else is mixed and reported contrast by contrast; a single significant stratum contrast without a gradient is not called depth.
Interpretation (marked as such) and the philosophical reading go in the paper only if GEO-1 shows something that amplifies the philosophical basis or is original; otherwise they go to the supplementary additions document. Pilot readings (memory not seen, return strongly restorative, scar partial, no depth effect at equal dose) are disclosed in DEV_DISCLOSURE.md so the confirmatory result is read against them.

## Gate (`regress_geo.py`, once per mode, before and after the cohort)
Eight fixed seeds. (1) `noshock` reproduces INTRON-SEL-1's bare arm exactly (event-log hash at 240). (2) All arms share the t=60 snapshot. (3) Kill counts are as registered at both shocks; the victims of `plex`, `warp`, `circuit` sit in their stratum. (4) Cut arms make no reinjection or necrotic mutation after t=60. (5) Payload checks outside and inside the window, including that `shockdead` and `shocksurv` payloads come from the shock-1 corpse and survivor genomes. (6) `held` returns no shock-1 corpse before t=145 and some after. (7) Dose: window reinjections of `random`, `shockdead`, `shocksurv`, `held` between 0.70 and 1.30 times `natural`'s. (8) All thirteen arms pairwise distinct in eligible worlds, population at most 180, repeat run identical. A 48-seed replay audit (`replay_geo.py`) follows each cohort.

## Known limits, stated before the run
- Dose matching in B is approximate: payloads change downstream splices and population, so the realised window reinjections differ between arms (pilot ratios to `natural` of 0.74 to 0.85 over eight seeds); they are reported per arm. The gate bound (0.70 to 1.30) was relaxed from ECON-RET's 0.75 to 1.25 after the first gate run, on the gate seeds, before any cohort.
- C doses 3 agents out of about 40 to 80 living: a small shock, chosen so that all strata can supply the dose. Canonical `warp` is sparsely occupied (about 3.7 agents at t=60), so about a third of canonical worlds are ineligible and the eligible ones are those with more warp agents; the result applies to such worlds.
- The reference ecology declines over t=60 to 600 (about 52 to 26 hosts in the pilot), so "scar" is a gap between two moving curves, not against an equilibrium; A2 examines the gap's movement.
- The strata are Numogram digit classes, not a model of geology; "memory", "scar" and "depth" are structural operationalisations.
- The same analyst developed the harness, pilots and analysis; replay shows reproducibility, not independent replication. Records are public GitHub commits, not RFC 3161 timestamps.

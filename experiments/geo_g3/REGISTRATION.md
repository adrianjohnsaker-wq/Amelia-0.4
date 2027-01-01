# GEO-G3: Replication of GEO-G2 across many test inputs

## Question
Does G2's narrow pass hold on new lineages and across many probe tapes?

## Unchanged from G2
Mechanism, constants, 256 development steps, 64-step probes from zone 1, wound
transplant, 8 shuffles, the OWN / SHUFFLED / OTHER / BLANK / PASSAGES_ONLY hosts.
`run.py` imports the G2 code.

## New
- 240 lineages, seeds 4300000-4300239.
- 32 probe tapes: matrix seed 4310000+2p, sample seed 4310001+2p, p = 0..31.
  Each donor is copied from its developed state for every probe.
- Intervals: two-way bootstrap resampling lineages and probes together,
  10,000 draws, seed 4309003.

## Gate (all three, rupture arm, mean over lineages and probes)
1. OWN - SHUFFLED: 95% CI lower bound > 0.
2. OWN - OTHER: 95% CI lower bound > 0.
3. Mean OWN - SHUFFLED >= 0.05.

## Descriptive only
BLANK; OWN - PASSAGES_ONLY (what scars add); per-probe spread of the differences;
the CANONICAL arm (rupture off); the existing strain memory, OWN against
SHUFFLED, as defined in G1, which revisits G1's 0.088 figure.

## Stopping rule
This file and `run.py` are committed before any registered seed is run. The first
complete run is the result. No parameter changes afterwards.

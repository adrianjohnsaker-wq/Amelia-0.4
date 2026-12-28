# ECON-RET: do the two economies interact, and is the returned code a residue or noise? (DRAFT, not sealed)

Status: draft. Nothing in this wing has been sealed or run as a cohort. Seal and run only after the user's explicit go-ahead.

## Questions
**A. Interaction.** The paper has a restricted economy (a host withholds code: silent tails, INTRON-SEL-1) and a general economy (a population takes its dead back: BASE-1). Section 6.3 currently sets the two side by side. Does the effect of the return of the dead depend on whether the founders are silent or active?
**B. Residue or noise.** Does the *content* of the returned code matter, or only that something is spliced into a living host? Every arm in B keeps the engine's own splice count, timing, necrotic mutation and host rule, so the dose of returns is matched and only the payload (or, in two arms, the host) differs.

## Arms (eleven, same seed, same founders, same engine stream until the intervention bites)
A, tail ecology (INTRON-SEL-1 segments): `sil_on`, `sil_cut`, `act_on`, `act_cut` (return intact or cut by `cfg.recycling = False`).
B, bare ecology: `natural` (engine rules, reproduces INTRON-SEL-1 bare exactly), `cut`, `random` (four uniform random digits), `scramble` (the corpse's own four digits, shuffled), `living` (first four digits of a random living agent's genome), `same_fb` (host from the dead agent's own lineage when one exists in a recycle zone, else any), `foreign_fb` (host from another lineage when one exists, else any).
Noise draws come from a separate generator seeded from the seed. Both engine modes (hybrid, canonical) are run and reported separately, never pooled; a claim counts as supported in a mode only where it passes that mode's own test.

## Design
1,000 seeds per mode (219000001 to 219001000), outcomes at 240 units: living hosts (L) and founder-lineage entropy in nats (E). Seed-cluster bootstrap, 20,000 resamples, RNG from the SHA-256 of `econ-ret-v1-<mode>`. Holm at 0.05 over 22 two-sided claims within each mode (11 contrasts x E and L). Equivalence margins +-5 hosts and +-0.15 nats, as BASE-1 to 4.

## Claims (Holm-tested)
A1 `sil_on - sil_cut`; A2 `act_on - act_cut`; **A3 interaction `(sil_on - sil_cut) - (act_on - act_cut)`** (E and L each); A4 `sil_on - act_on` and A5 `sil_cut - act_cut` (L only).
B1 `random - natural`; B2 `scramble - natural`; B3 `living - natural`; B4 `same_fb - foreign_fb`; B5 `same_fb - natural`; B6 `foreign_fb - natural`; B7 `random - cut` (E and L each).
Interval claims (not Holm-tested): additivity (A3), and "noise does as well" (B1, B2, B3, B4), each met if the 95% interval lies inside the margins.
Secondary, untested: `cut - natural` (BASE-1 anchor), extinct share by arm, reinjections per world, share spliced into the dead agent's own lineage, arm means.

## Readings fixed in advance (a reading is supported only in a mode where its own test passes)
**A.**
- *Additive* (the two economies are independent routes): A3 inside the margins in both outcomes.
- *Substitution* (silence makes the return unnecessary): A3 negative and significant, with A2 > A1 (return helps active populations more than silent ones).
- *Synergy* (return needs silence): A3 positive and significant.
- Anything else is reported as unresolved.
**B.**
- *Residue* (the content of the dead matters): B1, B2 and B3 are each negative and significant for L or E against natural (random digits, the dead's digits in the wrong order, and the living's digits all do worse than the dead's own code).
- *Perturbation only* (return acts as noise injected into hosts): B1 to B3 are each inside the margins.
- *Mixed*: some of B1 to B3 differ, some do not; reported arm by arm and not summarised as either reading. In particular `scramble` ~ natural with `random` < natural reads as "composition, not sequence", and is labelled so.
- B7 > 0 means the splice itself (with random digits) beats no return, which would say the BASE-1 effect is partly a perturbation effect. B7 inside the margins with `cut - natural` significant means the BASE-1 effect needs the dead's own code.
- *Same-lineage return*: B4 inside the margins means the host's lineage does not matter at this dose; otherwise the sign is reported. The gate shows `same_fb` returns to the dead's own lineage about 18 to 25% of the time against 2% for natural, so it is a partial, not a total, return of the same.
Interpretation (marked as such) and the philosophical reading go in the paper only if A or B shows something that amplifies the philosophical basis or is original; otherwise they go to the supplementary additions document.

## Gate (`regress_ec.py`, once per mode, before and after the cohort)
Eight fixed seeds 219090001 to 219090008. (1) `natural`, `sil_on`, `act_on` reproduce INTRON-SEL-1's bare, silent and active arms exactly (event-log hash). (2) The cut arms make corpses but no reinjections or necrotic mutations. (3) Payload checks for `random`, `scramble`, `living`. (4) Dose: each payload or host arm makes 0.75 to 1.25 times natural's reinjections. (5) Host lineage checks for `foreign_fb`, `same_fb`, `natural`. (6) All eleven arms pairwise distinct per seed; population never above 180. Replay audit: 48 seeds chosen by a fixed rule re-run and required to match the stored records.

## Known limits, stated before the run
- The dose match is approximate: the gate bound is 0.75 to 1.25, and a payload can change later splice counts through the hosts it changes. Realised reinjections per arm are reported.
- `living` donates digits from the living population's current genomes, so it can reintroduce the common code; it tests "any surviving code", not novelty.
- `same_fb` and `foreign_fb` fall back to any host when no host of the wanted kind exists, so they are fractional, not pure, versions of homed and foreign return (BASE-2's homed arm made a much smaller dose).
- The tail ecology is designed, not evolved (the paper's standing limit).
- Records are public GitHub commits, not RFC 3161 timestamps.

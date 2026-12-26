# Two economies, one ecology (interpretation) — section draft

*Draft for the paper, 26 December 2026. Proposed placement: a closing interpretive section after the heat and supply sections and before Limits (it draws on sections 4.1 to 4.13, 7 and 8.5). Everything here is interpretation: the model supplies the numbers, and the philosophical reading goes beyond them. Point 3 is marked as awaiting its test (BASE-4, drafted and not yet sealed). Bataille (1985, 1988), Land (1992) and Deleuze (1994) are read as in the rest of the paper; the model does not test the texts.*

---

## The reading in four moves

The paper's results come in two kinds. Some show a host surviving by what it does not do. Others show a population surviving by what comes back into it. This section reads them together. It makes four claims, each tied to the evidence it rests on and to what the model does not show.

### 1. Base matter is not destroyed form but form's lowered residue put back into circulation

In Bataille's base materialism (1985), base matter is what resists ideal form and lowers it. In Land's reading (1992) the lowering becomes an accelerating, virulent annihilation. The ecology gives a concrete case of lowering: a host dies, by meltdown or a failed forecast, and its code becomes a corpse. The engine does not discard the corpse. It moves it to the Plex (zone 0), where it waits anonymous, takes one necrotic point mutation, and has its first four digits spliced into a living host. That is the engine's base matter: form lowered to a residue with no lineage attached, and put back into circulation.

What the model shows about it (BASE-1, 1,000 seeds per topology, sealed by public commit):

- **Without the return, populations die.** With the dead's return cut, 80 of 1,000 populations (hybrid) and 121 of 1,000 (canonical) went extinct by 240 units. None of the 2,000 populations with the return intact did.
- **Without the return, lineages narrow.** Founder-lineage entropy fell by 0.29 nats [−0.35, −0.23] and 0.39 [−0.46, −0.33], and 1.2 and 1.6 lineages were lost.
- **The effect is on persistence and diversity more than on numbers.** Living hosts fell by 2.4 [−5.5, +0.7] (not supported) and 3.3 [−5.7, −0.8] (supported).
- **The virulence of the residue is not needed.** Returning the dead unmutated was equivalent to returning them mutated, within ±5 hosts and ±0.15 nats, in both topologies. This is the part of Land's thesis the model does not support: nothing in the effect depends on contagion or corruption of what comes back.

So the base-materialist claim survives in a changed form. Lowered form is not simply lost; its residue goes on working. And pure dissolution does not do the work: with the return cut, the system does not become more creative, it dies out. Collapse is productive here only through the return. (The breakdown itself, and the move from form to the formless, are the standard background. The engine already models them, and the study varies only what comes back.)

*Not shown:* anything about creativity or novelty. The return keeps populations in being and spreads the living over more lineages. That is a condition of novelty, not a measure of it.

### 2. In Deleuze the eternal return is selective: only difference comes back

In *Difference and Repetition* (1994) repetition is not the return of the same. What returns is difference, and the return selects. The reading offered here is that the ecology's return behaves as a repetition that produces difference and not as a return of the same, on three points of evidence:

- **The return of the same does no better.** BASE-2 returned the dead only to hosts of their own lineage. Diversity was unchanged in hybrid (−0.01 nats [−0.05, +0.03]) and lower in canonical (−0.06 [−0.11, −0.02], supported).
- **The effect of the return lies in difference.** What the return changes is the number of founder lineages the living are spread over, and whether populations persist.
- **Where the return lands does not matter.** Putting every return on one host, drawing the host from every zone, shortening the wait in the Plex to 0.2 units or lengthening it to 17 left diversity and numbers at the natural level (or slightly lower in canonical). What comes back is put to work in whatever body it enters.

*Not shown:* two things weaken this and are stated. The same-lineage arm returns far fewer corpses (about 160 against 430 a world), so it is a smaller dose as well as a closer return, and the model cannot separate the two. And the unmutated dead did as well as the mutated dead, which is awkward for any reading in which difference lies inside the returning code. The reading survives only if the difference lies in the host and its lineage, in what the code enters and not in what it carries. The model does not test the text, and it cannot say which of Deleuze's readings of the return it bears on.

### 3. The dose-response is an intensive magnitude *(awaiting test: BASE-4)*

In Deleuze intensity is what drives difference, and extension is derivative. A plane of immanence, seen from inside, has no privileged site: any host is as good a recipient as any other, and only the intensity of what arrives counts. The ecology gives the heat's energy a return route in which this can be read (BASE-2 and BASE-3, 1,000 seeds per topology each, sealed by public commit):

- **The effect scales with the amount.** Handing the energy of meltdowns straight to living hosts raised living hosts over no return by +5.8, +14.7 and +33.6 (hybrid) and +8.3, +14.9 and +36.5 (canonical), at half, the full and twice the engine's 35% share. All the dose contrasts were supported.
- **Where it goes does not matter.** The full share given to one random host did as well as sharing it among every living host (−2.1 [−5.2, +1.1] and −0.5 [−3.2, +2.2] hosts, entropy equivalent within ±0.15), and sharing it among zone-mates did about as well (+3.2 and +1.2).
- **The route matters.** The engine's own route, which holds the energy in a vault and releases it slowly into the Plex's pool, did nearly nothing (+0.3 and −0.5 hosts over no return). The half share, whose realised dose was close to the vault's, beat it by +5.5 [+2.4, +8.5] and +8.7 [+6.4, +11.1] hosts.

That is placement-indifference and magnitude-dependence, which is the shape the reading needs. It is also the shape of a plain sum, and the data so far cannot tell the two apart. BASE-3 varied how much arrived and to how many hosts, not how it arrived. BASE-4 does: it holds the share fixed and varies the lumpiness of delivery in time and space, and the differences of energy it creates between hosts (giving it to the poorest, which flattens them, or the richest, which steepens them). If the engine responds only to the sum, the reading of the dose as an intensive magnitude is withdrawn and the response is called a quantity. If it responds to the lump or to the gradient, the reading gains its first direct support, in the direction BASE-4 finds. This claim is therefore stated here as a hypothesis until BASE-4 is sealed and run.

### 4. Two economies, one ecology

The paper's first result is that a host survives by what it does not run: silent introns, the neutral slide, an intact stop. Four sealed replications put the silent hosts' advantage at +7.9 to +32.6 points of survival. The mechanism chain shows that most of it is the dangerous opcodes, catastrophe, shrapnel and overclock, not running, and that the intact stop's advantage is accounted for by the dangerous opcodes, the lethality of failed forecasts and the prophecy count together. At population scale a silent tail raises the living by +34.1 hosts [+31.0, +37.1] (INTRON-SEL-1), and an all-silent population holds about 28 to 31 more living than an all-active one (INTRON-POP-1). The BASE result is that a population persists by what it gives back: the dead's code, and the energy of meltdowns.

These are two sides of what Bataille separates as a restricted and a general economy (1988). The restricted economy is the host that conserves itself: it withholds code from execution and so avoids the operations that kill it. The general economy is the system whose surplus must be spent, and which flourishes when the spent surplus returns. In the engine the surplus is the heat, produced by activity and ending the host that cannot cool it. The more energy returned, the more heat the hosts held and the more meltdown deaths occurred (hybrid: 70.6 deaths a world under the engine's route to 82.7 at twice the share; canonical 77.9 to 97.2), and yet more of the living persisted (living hosts 50 to 84 hybrid, 33 to 70 canonical). That fits the accursed share in one respect: spending is not loss when it comes back.

It fits only in that respect. Bataille's glorious expenditure has no return and no use; the model's return is useful by construction, since what comes back raises persistence. The model shows that expenditure which returns is productive. It does not show that expenditure must be spent whether or not it returns, and it is silent on whether anything is hoarded.

What joins the two economies is a body, or a system, that is less than all of itself: a host that does not run all its code, a population that does not close on its dead. Deleuze and Guattari's body without organs, the one the paper reads in silent code (section 5.1), is the host's version; the return that keeps the population open is the ecology's. This is interpretation, and the model gives the two as counts, not as one law.

---

## Evidence at a glance

| Claim | Evidence (study, sealed by public commit) | Result | Status |
|---|---|---|---|
| 1 Return of residue sustains | BASE-1, 1,000 seeds per topology | Cut: 8.0% and 12.1% extinct against none; entropy −0.29, −0.39 nats | Supported; the virulent half not |
| 2 Selective return, difference | BASE-1, BASE-2 | Same-lineage return no better (−0.01, −0.06 nats); effect on lineages; placement and dwell flat | Interpretive; weakened by dose confound and mutated = unmutated |
| 3 Intensive magnitude | BASE-2, BASE-3; BASE-4 drafted | Dose +5.8 to +36.5 hosts; one host = all hosts; vault route ≈ 0 | Placement and dose shown; intensity vs sum awaiting BASE-4 |
| 4 Two economies | R4, R6, R7, CLOSE-1, SEL-1, POP-1 with BASE-1 to 3 | Silence +7.9 to +32.6 points; return +14.7 to +33.6 hosts | Interpretive; Bataille fits in one respect |

## What would change the section
- BASE-4 finds the engine responds to the sum only: claim 3 is withdrawn as an intensive magnitude and kept as a quantity.
- A same-lineage arm matched on the number of corpses returned finds a gain: claim 2 weakens.
- A measure of novelty finds the return produces new function: the section could say more about creativity than it does now.

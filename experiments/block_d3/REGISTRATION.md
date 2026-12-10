# Block D3 registration: blinded matching of readings

Registered 10 December 2026, before any registered seed of this test was run. Branch `block-d-communication-20261210`, after the Block D computational result (D1, D2 and D4 all failed). Runner `experiments/block_d3/run.py`. Judge type chosen by Adrian: Claude subagents.

## Question and prior

Third core question: does the language layer's reading of a pattern carry information about what the pattern later does, beyond what any developed state would give? The prior is negative-to-ambiguous. Readings written from a state sheet can preserve information about the state's persistence (C4 and the smoke check show that the future windowed metrics are almost a linear function of the sheet's strain and bias values in both pattern and shuffled-history lineages). The plan's decision rule is therefore applied as written: readings add information only if matching accuracy exceeds 50% and exceeds the accuracy for readings of matched null records. High accuracy in both arms means the reading carries information about the state and not about the pattern, which is the projection-free reading of a dull result, not evidence of communication.

## Records

64 pattern lineages (seed 3980000 + i): the frozen substrate developed for 128 steps on its own development tape. 64 matched null lineages: the same seeds with the order of the development tape shuffled (seed 3985000 + i), preserving symbol statistics and destroying order. Each record has two parts.

1. A state sheet, shown to the renderer: zone visit counts over the last 64 development steps, the last 16 zones visited, accumulated strain by zone, the three strongest bias values, hysteresis tension and the current zone.
2. A future, kept from the renderer: two consecutive 12-step windows of the substrate continued from the developed state under one common probe tape (seed 3987000), each summarised by mean bias magnitude, activation concentration, hysteresis tension at window end, total strain at window end and the share of steps in zones 3 and 6.

Record identifiers are assigned in a seeded random order (seed 3988000) and carry no arm information. The generator writes the sealed labels (`labels_SEALED.json`) and a manifest of SHA-256 digests in the same CI run, from the registered commit. Smoke tests use seeds from 3989000 and are not data.

## Renderer

Four Claude subagents, each given one renderer pack (32 sheets, arms mixed) and the fixed instruction below, nothing else. A renderer is a passive terminal: its output is archived verbatim, digest-verified in the manifest, and never regenerated or edited. Renderers do not see futures, labels, arms, other packs or the repository.

> Each record below is the state sheet of a small dynamic system. For each record write a reading in three or four concrete sentences: optionally a name for the pattern (at most three words), then a forecast of how the system will behave over its next 24 steps under unstructured input. State, in words, whether you expect bias magnitude, activation concentration, hysteresis tension, total strain and the share of steps in zones 3 and 6 to be high, low, rising or falling. Return only a JSON list of objects with fields "record" and "reading".

## Judges

Three Claude subagents, independent of one another and of the renderers, each given only the judge pack and the fixed instruction below. The judge pack holds, for each of 128 trials, a reading and two futures A and B, one of which belongs to the record the reading was written for; the other belongs to a different record from the same arm. Position is randomised. Judges are blind to arm. No judge receives labels, sheets, or any file other than the pack. The orchestrating assistant is not blind to the design and is not a judge.

> Each trial gives a reading of one pattern and two descriptions, A and B, of what two patterns did over their next 24 steps. One of them is the pattern the reading was written about. Choose the description the reading fits better, using only the reading and the two descriptions. Return only a JSON object mapping each trial identifier to "A" or "B".

## Decision rule (D3 is a member of the confirmatory family at 0.05/6)

Trial-level correctness is the majority of the three judges. D3 PASS requires all of:

1. Pattern-arm accuracy above 0.5 by exact one-sided binomial test, p <= 0.05/6 (with 64 trials this requires at least 40 correct).
2. Pattern-arm accuracy exceeds null-arm accuracy by at least 0.15.
3. The difference in 2 has label-permutation p <= 0.05/6 (20000 permutations, one-sided).

Per-judge accuracy and pairwise judge agreement are reported descriptively. Otherwise D3 FAIL, and per the plan the language layer is reported as rendering readings that carry no information beyond projection, with any claim resting on the readings withdrawn. A pass in the pattern arm with an equal null arm is reported as FAIL under rule 2 and described as state information without pattern specificity.

## Limits stated in advance

Renderer and judges are the same model family, so errors are correlated and judge agreement is not independent evidence. The forecast vocabulary is given to the renderer, so a reading can be correct by extrapolating persistence of the state. Neither is repaired after the result. The result is register 2 at most. No result is repaired by a second run on different seeds or by regenerating readings.

## Frozen code

FullNumogram.py b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8; experiments/p316/DynamicNumogram.py ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6; experiments/p317/run.py 1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3. The generator also loads `experiments/block_d/run.py` (committed with the Block D registration).

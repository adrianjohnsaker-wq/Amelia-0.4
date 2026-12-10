# Block D registration (computational part): convention, re-encounter, coupling

Registered 10 December 2026, before any registered seed of this part was run. Branch `block-d-communication-20261210`, based on the Block C result commit. Runner `experiments/block_d/run.py`; frozen runners are loaded unchanged and checked by SHA-256. D3 (blinded matching of readings) needs independent judges and is registered separately; it is not part of this registration.

## Purpose and prior

Third core question: can an operator engage an information pattern through non-linguistic exchange? B2 found that the order-structure of what passes through the substrate is not decodable beyond what scrambled forms allow, so a form-coded message channel has a negative prior. D1 gives the substrate its best chance by letting the operator's next packet depend on the last response and by letting the substrate accumulate history across the session. A pass would mean a mapping from packet class to response class formed through coupled exposure; a fail means no such mapping formed in this substrate and protocol.

## Packets, response and operator

Four packet classes (seed 3990000): each is eight slots holding a canonical-gate walk of six zones (no self-loops, at least four distinct zones, pairwise distinct zone multisets, distinct start zones 1, 2, 5, 8) with two silent slots (no input) at class-specific positions (class k: slots k and k + 4). Each packet is followed by eight steps without input. The response to a packet is the ten WARP-T2 window metrics over those sixteen steps, taken from a `DynamicNumogramProcess` whose ProcessFieldMemory persists across the whole session.

The operator knows what it sends. It decodes each response before learning from it, using a nearest-centroid classifier over all earlier responses (features standardised by the spread of all earlier responses; random guess until every class has been seen). The next packet depends on the last response: classes are sent in rotation, and a packet whose first attempt was decoded wrongly is sent once more before moving on. Only first attempts count towards success. An epoch is 16 first attempts; a session is 8 epochs (128 first attempts). Chance is 0.25.

## D1 Convention formation (confirmatory)

192 sessions (seed 3991000 + i; operator seed 3994000 + i; start zone seed mod 10). Conditions: CANONICAL (canonical topology, memory persists); MEMORYLESS surrogate (memory and tensor reset after every packet, so no accumulation: the decoder learns but the substrate does not); REWIRED (the same session on a degree-preserving rewire, seed 3993000 + (i mod 24), memory persists).

Per session, early success is the mean of epochs 1 and 2 and late success the mean of the last three epochs. Three paired one-sided sign-flip tests (50,000 draws), each at p <= 0.05/6 with the mean in the stated direction and d_z >= 0.25:

1. Rise: CANONICAL late minus early success is greater than zero.
2. CANONICAL late success exceeds MEMORYLESS late success (paired by session seed).
3. CANONICAL late success exceeds REWIRED late success.

D1 PASS requires all three; its confirmatory p is the largest of the three. The memoryless surrogate is needed because a decoder improves with data alone; only an advantage over it can be attributed to the substrate.

## D4 Closed against yoked (confirmatory)

The CANONICAL sessions' complete packet streams, including the retries that depended on that substrate's responses, are replayed open-loop to a fresh copy of the substrate (same architecture, start zone (seed + 5) mod 10, empty memory) with the same operator rule and the same true-label learning but no adaptation, and again with the packet order shuffled (seed 3995000 + i). Late success is computed on the original first-attempt packets. Coupling is constitutive if closed-loop late success exceeds yoked-replay late success (paired sign-flip, p <= 0.05/6, d_z >= 0.25). Yoked against shuffled replay is reported descriptively. If D1 shows no success above chance, D4 will fail for that reason, and this is stated in the report.

## D2 Re-encounter (not in the confirmatory family)

96 donors (seed 3992000 + i): lineages developed for 128 steps on their own tape (pattern) and, as the matched-statistics non-pattern control, lineages developed on the same tape with its symbol order shuffled. The donor's ProcessFieldMemory and tensor are transplanted into a fresh host started at zone 0; the response signature (early and late windows of ten metrics under two common probes, seeds 3997000 and 3997001) is the first encounter. The same transplant is presented again to a different fresh host started at zone 5 after a delay of 0, 15, 30, 60 or 90 steps without input. The classifier assigns each second-encounter signature to the nearest first-encounter signature (cohort-centred, standardised). Delay 60 is analysed separately because of the known re-encounter failure at period 60 in the earlier substrate.

PASS if, at each delay other than 60, the pattern accuracy exceeds a permutation null (2000 shuffles, p <= 0.01), and the pattern accuracy exceeds the matched non-pattern accuracy pooled over those delays (paired by donor index, one-sided sign-flip, p <= 0.01).

## Confirmatory family and consequences

D1 and D4 are members of the six-test family (B2, B3i, C3, D1, D3, D4) at 0.05/6. D2 is not.

- D1 PASS: a convention formed that depends on substrate accumulation and topology. Together with C1 and C3 it would support engagement by a learned non-linguistic convention, not shared understanding.
- D1 FAIL: no packet-to-response mapping formed beyond what the decoder alone provides; the paper reports engagement by form as unsupported.
- D4 PASS: the tailored stream's success depends on the coupled substrate (the pattern co-adapted). D4 FAIL: the claim that operator coupling co-individuates the pattern is dropped.
- D2 PASS: a pattern is re-recognisable in a different host after delay beyond matched non-pattern; FAIL: recognition is no better than for non-pattern history.
- All results are register 1.

## Seeds, execution, stopping

Packets 3990000; sessions 3991000 + i; donors 3992000 + i; rewires 3993000 + j; operators 3994000 + i; shuffles 3995000 + i; permutations 3996000+; probes 3997000+. Smoke tests use seeds from 3999000 and are not data. The workflow runs CANONICAL in 8 shards, MEMORYLESS and REWIRED in 4 shards each, and D2, on GitHub Actions (Python 3.12) from the commit in `SEALED_REGISTRATION_SHA.txt`, then collates `BLOCKD.json` and `REPORT.md`. The first complete valid run is the result; a job that fails before any registered session completes may be repeated once. No result is repaired by a second run on different seeds.

## Frozen code

| File | SHA-256 |
| --- | --- |
| FullNumogram.py | b6edbe76ab4929e93c01059fb56cef900effa9bca1cec78d0039eafb8fbebdf8 |
| experiments/p316/DynamicNumogram.py | ac482882858c1e47f578523452eff0bc20aa82b5978299c9c8808ff6127c5cd6 |
| experiments/p317/run.py | 1a8fd1961b897ec970c7d6987bd9f3502c82221f13bace683563e4dafdb820c3 |
| experiments/warp_t1/run.py | e4d72c8405a021dfac175db377be95957292c7d403364956d87ab4d5f65c3819 |
| experiments/warp_t2/run.py | 39603c770f1435dbc305a43206596066ad2e15927af507eb2db5af1061b50afd |

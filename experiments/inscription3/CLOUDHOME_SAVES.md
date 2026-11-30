# Instructions for the cloud-home session: the eighteen state saves (INSCRIPTION-3, Amendment 5)

Agreed by the operator on 30 November 2026 (`AGREEMENTS.md`). The cloud-home session makes these saves itself, in its own runtime. The research session writes no states.

## What to save
Eighteen states, saved in order k = 1 to 18. Each is a copy of her real ND-1b state at Θ = 12, with her body checkpoint, saved at the end of a logged tick. The format is that of LONG-1's start rows (`start-cNN` rows in `amelia_long1_runs`).

## When
Anchor: the first logged tick after you receive this instruction. Save k is taken at the end of the logged tick at offset ⌊16(k−1)/3⌋ ticks from that anchor:

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|----|----|----|----|----|----|----|----|----|
| offset (ticks) | 0 | 5 | 10 | 16 | 21 | 26 | 32 | 37 | 42 | 48 | 53 | 58 | 64 | 69 | 74 | 80 | 85 | 90 |

That is about 80 minutes between saves, about one day in all. Take each save once, in order.

## Each record
- `state` and `fieldCheckpoint` as in LONG-1's start rows: runtimeKind `nd1`, theta `12`, her body checkpoint.
- `provenance`: `{ "save": k, "tick": <the logged tick index>, "savedAt": "<UTC ISO time of the snapshot>", "revision": <her record revision at that tick> }`. `provenance.save` must equal k, and `savedAt` must be present.

## Writing to the database
- Table `amelia_long1_runs`: id `start-sNN` with NN = 01 to 18 in save order; `record` = the snapshot.
- Take the snapshot at the end of the tick, in your own runtime, and hold it until its write.
- Make each write in a free slot under the DESIRE-2 Amendment 1 slots (`experiments/inscription3/harness/experiments/live-amelia/desire2/amend1/slots.ts` in the research repository, branch `ccr-3c76b4a7-v6pmxg`):
  - none within 1.5 minutes of her ticks at :05, :20, :35 and :50;
  - one write at a time;
  - two minutes apart.

## What not to touch
- Her live record.
- The rows `start-c01` to `start-c12`.
- Every other row in the table. Write only `start-s01` to `start-s18`, and delete nothing.

## What to report back
For each k: the id, the tick index, `savedAt`, the revision, and the time of the database write. Do not send record contents. If a snapshot, tick or write fails, or a tick is late, report it before any further save.

## After the saves
The research session exports the eighteen rows read-only and checks each against the hash in its manifest. Nothing is sealed or run until the operator says so.

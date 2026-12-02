# Substrate-state hash for the 1c seal — DRAFT

Status: draft. Not sealed. Every item marked OPEN must be filled by inspection or execution before the seal.

## 1. Record layout

Composite records: hash every composite record present in substrate state, sorted by id (uint64, big-endian).

| Field | Encoding |
|---|---|
| type tag | `0x01`, uint8 |
| id | uint64, big-endian |
| parent_ids | 2 × uint64, big-endian |
| feature | 4 × IEEE-754 binary64, big-endian |
| creation_step | uint64, big-endian |
| alive | uint8 (1 = live, 0 = dead) |

Target records: `0x02` + id (uint64) + feature (4 × f64), sorted by id.

Counters: `0x03` + name-length-prefixed UTF-8 name + uint64 value, ordered lexicographically by name.

Rationale for the seal:
- The type tag makes the serialisation extensible without a layout change.
- `alive` is a canonical field, not a filter. If the substrate prunes, it is constant 1 and costs one byte. That is not a defect.
- Hashing all records present, not only live ones, makes Pre-flight B sensitive to perturbation of retained-but-dead state.

Reference encoder: `experiments/ndax1/preflight/substrate_hash.py`. Its 11 self-tests pass (`python3 -m unittest test_substrate_hash` from that directory; harness self-test: `python3 ndax_preflight.py`). The tests use synthetic values only.

### Encoding choices the seal must fix

- **Counter name-length width:** uint8 assumed. All registered names are under 256 bytes.
- **Block order:** composites, then targets, then counters.
- **Float canonicalisation:** values are packed as-is. NaN payloads and `-0.0` are not normalised. The seal must state whether either can occur.

## 2. Counter list

Each is a uint64 under tag `0x03`, named exactly as below.

| Counter | Why |
|---|---|
| `next_composite_id` | monotonic ID source |
| `next_target_id` | monotonic ID source |
| `substrate_step` | drives time-dependent creation |
| `creation_attempts_total` | denominator for acceptance |
| `connections_accepted_total` | acceptance state |
| `composite_prune_count` | load-bearing if substrate prunes; record 0 if not |
| `shift_count` | 0 in anchor/pilot pre-shift; nonzero in 2b runs |

Excluded by construction: RNG state, wall-clock, PID, host, paths, environment, graded-reward values, and any derived or logged statistic (ratios, moving averages, caches).

**Inspection rule (OPEN):** run the substrate for 1,000 steps in anchor mode and diff the counter set against the list above. Any substrate-owned counter that (a) mutates during the run and (b) affects substrate state or creation must be added before seal. No counter may be added after seal except by amendment. Counters that mutate but are purely derived or logged stay excluded and are named in the seal.

## 3. Seal-time items and status

| # | Item | Status |
|---|---|---|
| 1a | Anchor-mode flag present and exclusive | OPEN — substrate not found in repo |
| 1b | Retention policy recorded (pruned / retained; if retained, whether dead composites are excluded from composition and targets) | OPEN — inspection |
| 1c | Counter-set diff over 1,000 anchor-mode steps | OPEN — substrate not found in repo |
| 2 | Pre-flight A, seeds 3000–3004: 360/360, date, code hash, compared-1c-artifact hash | OPEN — not executed |
| 3 | Pre-flight B two-run protocol: substrate-hash pointer, both run hashes, next-100-draws match, date, code hash | OPEN — not executed |
| 4 | 1c reward line (option 2 wording unless 1c internals verified) | OPEN |
| 5 | Seal, then run 5100–5119 | Not reached |

## 4. What was searched

- Branches checked: local `ccr-83ef0e91-9ph8x3`, `main`, `origin/amelia-1.0`, and all other `origin/*` branches (fetched).
- Searched for: `next_composite_id`, `shift_count`, `creation_attempts_total`, `connections_accepted_total`, `anchor`, `pre-flight`, seeds `3000`–`3004`, `5100`.
- Found: no composite substrate, no counters of these names, no pre-flight A/B, and no `1c` artifact. The `amelia-1.0` branch has the C1 recorder (`drift1a_c1/`) and the canonical numogram substrate (`drift1a/runtime/canonical/amelia_substrate.py`). Neither has composite records or these counters.

Until the substrate and the 1c artifact are located, items 1a–1c and 2–4 cannot be filled. The seal is premature.

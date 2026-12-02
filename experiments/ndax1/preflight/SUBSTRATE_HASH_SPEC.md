# Substrate-state hash for the 1c seal — FROZEN (A1+A2)

Status: FROZEN (amendments A1+A2 applied). See ENCODER_FROZEN.json for the hash of the frozen encoder. Not sealed. Every item marked OPEN must be filled by inspection or execution before the seal.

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

## 2. Counter list (amendment A1 applied)

Uint64 counters, tag `0x03`, name-length uint8 + UTF-8 name, value uint64 BE:

| Counter | Why |
|---|---|
| `next_composite_id` | monotonic ID source (= len(efeat) in NDAX-1) |
| `next_target_id` | monotonic ID source (= number of training targets; constant in NDAX-1) |
| `substrate_step` | drives time-dependent creation |
| `creation_attempts_total` | denominator for acceptance |
| `connections_accepted_total` | acceptance state |
| `composite_prune_count` | composites removed from the working set (hazard or FIFO cap) |
| `shift_count` | 0 in anchor mode; nonzero in 2b runs |
| `zone` | **A1.** routing state; sets `N = core.N[zone]` in the acceptance probability |

Float64 counter, tag `0x04`, name-length uint8 + UTF-8 name + IEEE-754 binary64 BE. Must be finite:

| Counter | Why |
|---|---|
| `U` | **A1.** controller utility EMA; enters the acceptance probability through γ·U |

Excluded by construction: RNG state (checked by Pre-flight B draws), wall-clock, PID, host, paths, environment, graded-reward values, and any derived or logged statistic.

Named exclusions from the 1,000-step anchor-mode inspection (seed 3000, real NDAX-1): `changes, created, events, hits_count, ia_count, n_arch, n_pass_act, n_pass_aff, novel, sum_N, sum_d, sum_p, syz, viable_novel`. Each is derived from, or logs, the state above; none feeds back into the acceptance probability or composition.

Inspection rule: any counter that mutates in anchor mode and feeds back into state or creation must be added by amendment before seal. Unlisted counters are refused by the encoder.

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

## Float invariant (recorded from inspection)

Composite and target features are computed as sums of positive uniforms reduced by fmod. Under this construction, features are finite and in [0, 1). NaN, +/-Inf and -0.0 cannot arise. Verified by inspection of `World.__init__` and `World._accept` in `experiments/ndax1/ndax1c.py` at commit `8debbeb7bb12d3f28e313c0cdc9cfcd2c37af95c`, and checked on 51,140 stored values at K = 20,000 (seed 3000, true core, 0 violations).

A2 guards the encoder against a future violation: non-finite values raise, and -0.0 is canonicalised to +0.0. On valid features A2 gives the same hash as A1.


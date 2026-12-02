"""Canonical substrate-state hash (draft encoder for the 1c seal).

Encoding follows the layout agreed for the seal:

  Composite record (tag 0x01), sorted by id:
      type tag uint8 = 0x01
      id uint64 BE
      parent_ids 2 x uint64 BE
      feature 4 x IEEE-754 binary64, big-endian
      creation_step uint64 BE
      alive uint8 (1 live, 0 dead)                       -> 66 bytes

  Target record (tag 0x02), sorted by id:
      0x02 | id uint64 BE | feature 4 x f64 BE           -> 41 bytes

  Counter (tag 0x03), sorted lexicographically by name (UTF-8 bytes):
      0x03 | name length uint8 | name UTF-8 | value uint64 BE

Blocks are emitted in the order composites, targets, counters. Every record
is self-delimiting from its tag, so the concatenation is unambiguous.

Counter name length is uint8. encode_counter RAISES if the UTF-8 name exceeds
255 bytes; it never truncates, because truncation could collide two counters.

This module is the ONLY encoder. The Pre-flight harness imports it.

OPEN (must be fixed in the seal, not here):
  * float canonicalisation: values are packed as-is; NaN payloads and -0.0 are
    NOT normalised. The seal must state whether they can occur in the substrate.
"""

from __future__ import annotations

import hashlib
import math
import struct
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

TAG_COMPOSITE = 0x01
TAG_TARGET = 0x02
TAG_COUNTER = 0x03          # uint64 value
TAG_FLOAT_COUNTER = 0x04    # IEEE-754 binary64 value, big-endian (amendment A1)

# The counter list from the seal draft. Names must match exactly.
REQUIRED_COUNTERS = (
    "next_composite_id",
    "next_target_id",
    "substrate_step",
    "creation_attempts_total",
    "connections_accepted_total",
    "composite_prune_count",
    "shift_count",
    "zone",            # amendment A1: routing state, sets N = core.N[zone] in p
)

# amendment A1: controller state that enters the acceptance probability.
REQUIRED_FLOAT_COUNTERS = (
    "U",               # utility EMA, enters p through gamma*U
)


@dataclass(frozen=True)
class Composite:
    id: int
    parent_ids: tuple[int, int]
    feature: tuple[float, float, float, float]
    creation_step: int
    alive: int  # 1 or 0


@dataclass(frozen=True)
class Target:
    id: int
    feature: tuple[float, float, float, float]


def _check_u64(name: str, v: int) -> None:
    if not isinstance(v, int) or isinstance(v, bool) or not (0 <= v < 2**64):
        raise ValueError(f"{name} must be a uint64, got {v!r}")


def _f64(v: float) -> bytes:
    """A2: non-finite values raise; -0.0 is canonicalised to +0.0 (v + 0.0).
    No-op on valid features: the NDAX-1 invariant (features finite, in [0,1), never -0.0)
    means A2 leaves every valid hash unchanged. See ENCODER_FROZEN.json."""
    if not math.isfinite(v):
        raise ValueError(f"non-finite float refused: {v!r}")
    return struct.pack(">d", v + 0.0)


def _check_feature(f: Sequence[float]) -> None:
    if len(f) != 4:
        raise ValueError(f"feature must have 4 components, got {len(f)}")
    for x in f:
        if not isinstance(x, float):
            raise TypeError(f"feature components must be float, got {type(x).__name__}")


def encode_composite(c: Composite) -> bytes:
    _check_u64("id", c.id)
    _check_u64("creation_step", c.creation_step)
    if len(c.parent_ids) != 2:
        raise ValueError("parent_ids must have exactly 2 entries")
    for p in c.parent_ids:
        _check_u64("parent_id", p)
    _check_feature(c.feature)
    if c.alive not in (0, 1):
        raise ValueError("alive must be 0 or 1")
    return (
        struct.pack(">B", TAG_COMPOSITE)
        + struct.pack(">Q", c.id)
        + struct.pack(">QQ", *c.parent_ids)
        + b"".join(_f64(x) for x in c.feature)
        + struct.pack(">Q", c.creation_step)
        + struct.pack(">B", c.alive)
    )


def encode_target(t: Target) -> bytes:
    _check_u64("id", t.id)
    _check_feature(t.feature)
    return struct.pack(">BQ", TAG_TARGET, t.id) + b"".join(_f64(x) for x in t.feature)


def encode_counter(name: str, value) -> bytes:
    """uint64 counter (tag 0x03) or finite float64 counter (tag 0x04).
    Type is fixed by the name: REQUIRED_FLOAT_COUNTERS are floats, all others ints."""
    raw = name.encode("utf-8")
    if len(raw) > 255:
        raise ValueError("counter name exceeds 255 bytes")  # guard, never truncate
    head = struct.pack(">B", len(raw)) + raw
    if name in REQUIRED_FLOAT_COUNTERS:
        if not isinstance(value, float):
            raise TypeError(f"counter {name} must be a float, got {value!r}")
        return struct.pack(">B", TAG_FLOAT_COUNTER) + head + _f64(value)
    _check_u64(f"counter {name}", value)
    return struct.pack(">B", TAG_COUNTER) + head + struct.pack(">Q", value)


def canonical_bytes(
    composites: Iterable[Composite],
    targets: Iterable[Target],
    counters: Mapping[str, object],
) -> bytes:
    """Serialise the full state. Every composite present is included, dead or alive."""
    comp_list = sorted(composites, key=lambda c: c.id)
    if len({c.id for c in comp_list}) != len(comp_list):
        raise ValueError("duplicate composite id")
    tgt_list = sorted(targets, key=lambda t: t.id)
    if len({t.id for t in tgt_list}) != len(tgt_list):
        raise ValueError("duplicate target id")
    required = REQUIRED_COUNTERS + REQUIRED_FLOAT_COUNTERS
    missing = [n for n in required if n not in counters]
    if missing:
        raise ValueError(f"missing required counters: {missing}")
    extra = [n for n in counters if n not in required]
    if extra:
        raise ValueError(f"unlisted counters present (amend the list first): {extra}")

    out = bytearray()
    for c in comp_list:
        out += encode_composite(c)
    for t in tgt_list:
        out += encode_target(t)
    for name in sorted(counters, key=lambda n: n.encode("utf-8")):
        out += encode_counter(name, counters[name])
    return bytes(out)


def substrate_hash(
    composites: Iterable[Composite],
    targets: Iterable[Target],
    counters: Mapping[str, object],
) -> str:
    return hashlib.sha256(canonical_bytes(composites, targets, counters)).hexdigest()

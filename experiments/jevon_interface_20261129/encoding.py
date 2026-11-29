"""Pinned encoders and explicitly experimental AQ-total -> Mesh mapping."""
from __future__ import annotations

import random
import re
import unicodedata

SHUFFLE_SEEDS = (4101, 4102, 4103)
COLLISION_INPUTS = ("G", "P", "Y")
USER_INPUTS = (
    "2-3-74", "04.03.1974", "BLACK", "IRON", "PRISON", "BLACK IRON PRISON",
    "VALIS", "ZEBRA", "EMPIRE", "NEVER", "ENDED", "EMPIRE NEVER ENDED",
    "THE EMPIRE NEVER ENDED",
)
HISTORICAL_INPUTS = ("10559.49", "2 59.661 -153.372")
ALL_INPUTS = USER_INPUTS + HISTORICAL_INPUTS + COLLISION_INPUTS


def normalized_ascii(text):
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).upper()


def digital_trace(value):
    value = int(value)
    if value < 0:
        raise ValueError("nonnegative totals only")
    out = [value]
    while value >= 10:
        value = sum(int(c) for c in str(value))
        out.append(value)
    return out


def root(value):
    return digital_trace(value)[-1]


def norm(v):
    total = sum(v)
    if not total:
        raise ValueError("attention vector has zero mass")
    return [x / total for x in v]


def attention(word_zones, aggregate_zone):
    # Archived OutsideAttentionMapper.forLinguistic: each word +1; total +2.
    v = [0.0] * 10
    for z in word_zones:
        v[z] += 1.0
    v[aggregate_zone] += 2.0
    return norm(v)


def linguistic_a1z26(text):
    tokens = re.findall(r"[A-Z]+", normalized_ascii(text))
    totals = [sum(ord(c) - 64 for c in token) for token in tokens]
    total = sum(totals)
    zones = [root(n) for n in totals]
    return {"tokens": tokens, "word_totals": totals, "word_zones": zones,
            "total": total, "reduction": digital_trace(total), "zone": root(total),
            "attention": attention(zones, root(total))}


def aq_reduction(text):
    # Proposed AQ reader: contiguous A-Z/0-9 tokens; letters 10..35, digits at
    # face value. Non-alphanumeric characters separate tokens. Preserve totals.
    tokens = re.findall(r"[A-Z0-9]+", normalized_ascii(text))
    def val(c):
        return ord(c) - 55 if "A" <= c <= "Z" else int(c)
    totals = [sum(val(c) for c in token) for token in tokens]
    total = sum(totals)
    zones = [root(n) for n in totals]
    return {"tokens": tokens, "word_totals": totals, "word_zones": zones,
            "total": total, "reduction": digital_trace(total), "zone": root(total),
            "attention": attention(zones, root(total))}


def mesh_serial(total):
    # Explicit experimental policy: first number encountered from total through
    # successive decimal reductions that is within Mesh 00..44; not a claim that
    # CCRU mandates this AQ-to-Mesh choice. E.g. 16->16, 97->16, 311->05.
    for n in digital_trace(total):
        if n <= 44:
            return n
    raise AssertionError("every reduction reaches 0..9")


def mesh_span(serial):
    # Standard triangular serial order: 00=(1,0), ..., 44=(9,8).
    if not 0 <= int(serial) <= 44:
        raise ValueError("serial outside 00..44")
    for high in range(1, 10):
        low = int(serial) - high * (high - 1) // 2
        if 0 <= low < high:
            return [high, low]
    raise AssertionError("unreachable")


def permutation(seed):
    p = list(range(45))
    random.Random(seed).shuffle(p)
    return p


def mesh_attention(base, serial):
    # Fixed total mass: 2/3 original AQ attention, 1/6 each Mesh pole.
    v = [2.0 * float(x) / 3.0 for x in base]
    for z in mesh_span(serial):
        v[z] += 1.0 / 6.0
    return norm(v)


def encode(text):
    linguistic, aq = linguistic_a1z26(text), aq_reduction(text)
    serial = mesh_serial(aq["total"])
    root_vector = [0.0] * 10
    root_vector[aq["zone"]] = 1.0
    arms = {"linguistic": linguistic["attention"], "aq_zone_only": root_vector,
            "aq": aq["attention"], "aq_label_only": list(aq["attention"]),
            "aq_mesh": mesh_attention(aq["attention"], serial)}
    for i, seed in enumerate(SHUFFLE_SEEDS, 1):
        arms[f"shuffled_mesh_{i}"] = mesh_attention(aq["attention"], permutation(seed)[serial])
    return {"raw": text, "linguistic": linguistic, "aq": aq,
            "mesh_serial": serial, "mesh_span": mesh_span(serial),
            "shuffled_serials": [permutation(s)[serial] for s in SHUFFLE_SEEDS],
            "arms": arms}


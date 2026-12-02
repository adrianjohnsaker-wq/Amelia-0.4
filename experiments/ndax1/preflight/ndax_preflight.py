"""NDAX-1 Stage 2b pre-flight harness (registration v7, section 3).

The canonical substrate-state encoder is NOT duplicated here. It is imported
from substrate_hash.py, which is the single encoder for the seal.

The harness touches the real substrate only through SubstrateAdapter. A toy
adapter is used only by the harness self-test, to test the test; it is never a
pre-flight result.

Usage:
    python3 ndax_preflight.py            # harness self-test (toy adapter)
"""
import hashlib
import json
import math
import random
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import substrate_hash as SH  # noqa: E402  (the one canonical encoder)

LISTED_COUNTERS = list(SH.REQUIRED_COUNTERS) + list(SH.REQUIRED_FLOAT_COUNTERS)


# ------------------------------------------------------------------ adapter bridge

def _to_records(adapter):
    """Convert adapter dict-state to the encoder's dataclasses, coercing numbers
    to plain float/int so numpy scalars cannot change the encoding."""
    comps = [
        SH.Composite(
            id=int(c["id"]),
            parent_ids=(int(c["parent_ids"][0]), int(c["parent_ids"][1])),
            feature=tuple(float(v) for v in c["feature"]),
            creation_step=int(c["creation_step"]),
            alive=1 if c["alive"] else 0,
        )
        for c in adapter.composites()
    ]
    targs = [
        SH.Target(id=int(t["id"]), feature=tuple(float(v) for v in t["feature"]))
        for t in adapter.targets()
    ]
    ctrs = {str(k): (float(v) if k in SH.REQUIRED_FLOAT_COUNTERS else int(v))
            for k, v in adapter.counters().items()}
    return comps, targs, ctrs


def substrate_hash(adapter):
    comps, targs, ctrs = _to_records(adapter)
    return SH.substrate_hash(comps, targs, ctrs)


def canonical_bytes(adapter):
    comps, targs, ctrs = _to_records(adapter)
    return SH.canonical_bytes(comps, targs, ctrs)


# ------------------------------------------------------------------ interface

class SubstrateAdapter:
    """Implement these against the real NDAX-1 substrate.
    reset(seed): fresh run, RNG seeded externally with `seed`.
    step(graded): advance one step; if graded, compute graded proximity but do
        not give it to the controller.
    composites()/targets()/counters(): substrate-owned state only.
    numeric_state(): every numeric substrate-owned attribute (for the diff).
    rng_draws(n): next n draws from the stream the substrate uses."""
    def reset(self, seed): raise NotImplementedError
    def step(self, graded): raise NotImplementedError
    def composites(self): raise NotImplementedError
    def targets(self): raise NotImplementedError
    def counters(self): raise NotImplementedError
    def numeric_state(self): raise NotImplementedError
    def rng_draws(self, n): raise NotImplementedError


# ----------------------------------------------------------- Pre-flight B / inspection

def preflight_b(make_adapter, seed, K=1000, probe=100):
    """Two runs, same seed and K steps: graded off vs graded computed.
    Pass iff substrate hash and next-`probe` draws are identical."""
    result = {}
    for label, graded in (("graded_off", False), ("graded_on", True)):
        a = make_adapter()
        a.reset(seed)
        for _ in range(K):
            a.step(graded)
        result[label] = {"hash": substrate_hash(a), "draws": a.rng_draws(probe)}
    ok_hash = result["graded_off"]["hash"] == result["graded_on"]["hash"]
    ok_draws = result["graded_off"]["draws"] == result["graded_on"]["draws"]
    return {"seed": seed, "K": K,
            "hash_off": result["graded_off"]["hash"],
            "hash_on": result["graded_on"]["hash"],
            "hash_identical": ok_hash, "next_draws_identical": ok_draws,
            "pass": ok_hash and ok_draws}


def counter_inspection(make_adapter, seed, steps=1000, listed=LISTED_COUNTERS):
    """Diff the numeric substrate state before and after `steps` steps in
    anchor mode. Returns attributes that mutated and are not in the listed
    set; each needs a decision (add to list, or name as excluded/derived)."""
    a = make_adapter()
    a.reset(seed)
    before = dict(a.numeric_state())
    for _ in range(steps):
        a.step(False)
    after = dict(a.numeric_state())
    mutated = sorted(k for k in after if after[k] != before.get(k))
    return {"mutated": mutated,
            "unlisted_mutated": [k for k in mutated if k not in listed],
            "listed_missing_from_substrate": [k for k in listed if k not in after]}


# ------------------------------------------------------------------ Pre-flight A

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def compare_rows(sealed_rows, new_rows):
    """Exact field-by-field comparison. Rows: list of dicts, same keys.
    Returns (n_equal, n_total, first_mismatches). Floats compared by their
    IEEE-754 bytes, not by tolerance."""
    def norm(v):
        return struct.pack(">d", v).hex() if isinstance(v, float) else json.dumps(v, sort_keys=True)
    n_eq = n_tot = 0
    bad = []
    for i, (s, n) in enumerate(zip(sealed_rows, new_rows)):
        for k in s:
            n_tot += 1
            if k in n and norm(s[k]) == norm(n[k]):
                n_eq += 1
            elif len(bad) < 10:
                bad.append((i, k, s[k], n.get(k)))
    if len(sealed_rows) != len(new_rows):
        bad.append(("row_count", len(sealed_rows), len(new_rows)))
    return n_eq, n_tot, bad


# ------------------------------------------------------------------ self-test (toy)

class ToyAdapter(SubstrateAdapter):
    """Toy substrate. Used ONLY to test the harness, never as a pre-flight result."""
    def __init__(self, leak=None):
        self.leak = leak  # None | "rng" | "mutate"

    def reset(self, seed):
        self.rng = random.Random(seed)
        self._comp, self._targ = [], []
        self._c = {n: 0 for n in LISTED_COUNTERS}
        self._c["next_composite_id"] = 1
        self._c["next_target_id"] = 1
        self._c["U"] = 0.0
        self.derived_ratio = 0.0  # mutates but is derived/logged
        for _ in range(8):
            self._targ.append({"id": self._c["next_target_id"],
                               "feature": [self.rng.random() for _ in range(4)]})
            self._c["next_target_id"] += 1

    def step(self, graded):
        self._c["substrate_step"] += 1
        self._c["creation_attempts_total"] += 1
        if self.rng.random() < 0.3:
            self._c["connections_accepted_total"] += 1
            pids = [self.rng.randrange(0, 5), self.rng.randrange(0, 5)]
            self._comp.append({"id": self._c["next_composite_id"], "parent_ids": pids,
                               "feature": [self.rng.random() for _ in range(4)],
                               "creation_step": self._c["substrate_step"], "alive": 1})
            self._c["next_composite_id"] += 1
        self.derived_ratio = self._c["connections_accepted_total"] / self._c["creation_attempts_total"]
        if graded:
            d = min((sum((a - b) ** 2 for a, b in zip(c["feature"], t["feature"]))) ** 0.5
                    for c in self._comp for t in self._targ) if self._comp else 1.0
            _prox = max(0.0, min(1.0, 1 - d / 0.78))  # computed, not consumed
            if self.leak == "rng":
                self.rng.random()                         # perturbs the stream
            if self.leak == "mutate" and self._comp:
                self._comp[-1]["feature"][0] += 1e-12     # perturbs state

    def composites(self): return self._comp
    def targets(self): return self._targ
    def counters(self): return dict(self._c)
    def numeric_state(self):
        d = dict(self._c)
        d["derived_ratio"] = self.derived_ratio
        return d
    def rng_draws(self, n): return [self.rng.random() for _ in range(n)]


def self_test():
    ok = True
    TOY_SEED = 12345

    clean = preflight_b(lambda: ToyAdapter(None), TOY_SEED)
    print("clean read-only graded reward ->", "PASS" if clean["pass"] else "FAIL")
    ok &= clean["pass"]
    for leak in ("rng", "mutate"):
        r = preflight_b(lambda leak=leak: ToyAdapter(leak), TOY_SEED)
        detected = not r["pass"]
        print(f"leak={leak}: hash_identical={r['hash_identical']} "
              f"draws_identical={r['next_draws_identical']} -> "
              f"{'detected' if detected else 'MISSED'}")
        ok &= detected

    # Canonical-encoder agreement: the harness output equals substrate_hash.py
    # on the full counter list, not a re-implementation.
    a = ToyAdapter(None); a.reset(TOY_SEED)
    for _ in range(50): a.step(False)
    comps, targs, ctrs = _to_records(a)
    ok_enc = (canonical_bytes(a) == SH.canonical_bytes(comps, targs, ctrs)
              and set(ctrs) == set(LISTED_COUNTERS))
    print("encoder agreement on full counter list:", "PASS" if ok_enc else "FAIL")
    ok &= ok_enc

    # Hash is order-independent in composite storage.
    h1 = substrate_hash(a)
    a._comp.reverse()
    ok &= h1 == substrate_hash(a)

    ci = counter_inspection(lambda: ToyAdapter(None), TOY_SEED)
    print("counter inspection, unlisted mutated:", ci["unlisted_mutated"])
    ok &= ci["unlisted_mutated"] == ["derived_ratio"]

    # Pre-flight A comparison: adjacent doubles must differ; identical must match.
    adj = math.nextafter(0.1, 2.0)
    n_eq, n_tot, bad = compare_rows([{"x": 0.1}], [{"x": adj}])
    ok &= n_eq == 0 and len(bad) == 1
    n_eq, n_tot, bad = compare_rows([{"x": 0.1}], [{"x": 0.1}])
    ok &= (n_eq, n_tot) == (1, 1)

    print("self-test:", "ALL PASS" if ok else "FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(self_test())

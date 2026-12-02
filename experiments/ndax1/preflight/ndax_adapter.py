"""SubstrateAdapter for the sealed NDAX-1 substrate (ndax1c.World).

The sealed source is NOT modified. It is imported from a checkout pinned to the
sealed commit, given by the environment variable NDAX1_SRC (the repository root
of that checkout, which contains experiments/ndax1/ndax1c.py and FullNumogram.py).

Two things the sealed World does not store are recorded here, by subclassing and
overriding only the two methods that already receive the needed information:

  * parent ids of each composite: World._accept receives (ei, ej); the override
    records them after the sealed method runs. Only composites created by an
    accepted connection are recorded (uncapped anchor mode never refuses).
  * prune count: World.retire is called for every composite leaving the working
    set (hazard eviction and FIFO cap). The override counts those calls.

Nothing in the override touches an RNG stream or any state the sealed code reads.

Mapping of the seal's layout onto NDAX-1 (anchor mode):
  composites  : entries e >= N_PRIM (primitives are not composites), id = e,
                parent_ids = (min, max) of the two parent entry ids,
                feature = efeat[e], creation_step = birth[e],
                alive = 1 iff e is in the working set ws.
  targets     : World.targets (the fixed training targets), id = index.
  counters    : see counters() below.
"""
import copy
import math
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ndax_preflight as H  # noqa: E402  (harness: SubstrateAdapter, preflight_b, counter_inspection)


def _load_sealed():
    src = os.environ.get("NDAX1_SRC")
    if not src:
        raise RuntimeError("set NDAX1_SRC to the root of a checkout at the sealed commit")
    ndir = os.path.join(src, "experiments", "ndax1")
    sys.path.insert(0, src)
    sys.path.insert(0, ndir)
    import ndax1c  # noqa: E402
    return ndax1c


C = _load_sealed()


class _RecordingWorld(C.World):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.parents = {}       # composite entry id -> (L, R)
        self.n_retired = 0      # composites removed from ws (hazard or FIFO cap)

    def _accept(self, t, ei, ej, aff, targets, cr):
        before = len(self.members)
        out = super()._accept(t, ei, ej, aff, targets, cr)
        if len(self.members) > before:           # a composite was created
            self.parents[before] = (min(ei, ej), max(ei, ej))
        return out

    def retire(self, e, t_end):
        self.n_retired += 1
        return super().retire(e, t_end)


class NDAX1Adapter(H.SubstrateAdapter):
    """Anchor-mode adapter. Defaults: uncapped, active alpha=2, theta=1, moderate viability."""

    def __init__(self, core="true", controller="active", alpha=2.0, theta=1.0,
                 level="moderate", graded_leak=False):
        self.core_kind = core
        self.controller = controller
        self.alpha = alpha
        self.theta = theta
        self.level = level
        self.graded_leak = graded_leak   # test-only: make the graded path consume RNG

    # -- lifecycle
    def reset(self, seed):
        aff, act = C.VIABILITY[self.level]
        self.seed = seed
        self.w = _RecordingWorld(seed, C.build_core(self.core_kind, seed), aff, act, None)
        self.ar = random.Random(seed * 1000 + 11)
        self.cr = random.Random(seed * 1000 + 13)
        self.t = 0
        self.graded_log = []
        # Coverage log: observation only. Never read by the substrate or the hash.
        self.cov = {"calls": 0, "empty_ws": 0, "live_terms": 0, "best_raised": 0}

    def step(self, graded):
        w = self.w
        w.step(self.t, self.ar, self.cr, w.targets, self.controller, self.alpha, self.theta)
        if graded:
            self.graded_log.append(self._graded_proximity())
            if self.graded_leak:          # test-only perturbation
                self.ar.random()
        self.t += 1

    def _graded_proximity(self):
        """Read-only: best proximity of any live composite to any training target.
        Pure function of (features of the live composites, training targets).
        No caching, no memo, no RNG, no writes to substrate state. The only
        conditionals are the empty-working-set guard and the running-max update."""
        w = self.w
        self.cov["calls"] += 1
        if not w.ws:
            self.cov["empty_ws"] += 1
            return 0.0
        best = 0.0
        for e in w.ws:
            self.cov["live_terms"] += 1
            f = w.efeat[e]
            dmin = min(sum((x - y) ** 2 for x, y in zip(f, g)) ** 0.5 for g in w.targets)
            prox_e = 1.0 - dmin / math.sqrt(C.D)
            if prox_e > best:
                self.cov["best_raised"] += 1
                best = prox_e
        return best

    # -- substrate-owned state (encoder input)
    def composites(self):
        w = self.w
        alive = set(w.ws)
        out = []
        for e in range(C.N_PRIM, len(w.efeat)):
            out.append({"id": e, "parent_ids": list(w.parents[e]),
                        "feature": list(w.efeat[e]), "creation_step": w.birth[e],
                        "alive": e in alive})
        return out

    def targets(self):
        return [{"id": k, "feature": list(f)} for k, f in enumerate(self.w.targets)]

    def counters(self):
        w = self.w
        return {
            "next_composite_id": len(w.efeat),
            "next_target_id": len(w.targets),
            "substrate_step": self.t,
            "creation_attempts_total": w.attempts,
            "connections_accepted_total": w.accepts,
            "composite_prune_count": w.n_retired,
            "shift_count": 0,            # anchor mode: no shift
            "zone": w.zone,              # amendment A1: routing state
            "U": float(w.U),             # amendment A1: controller EMA (float64)
        }

    # -- full numeric state, for the counter-inspection diff
    def numeric_state(self):
        w = self.w
        d = dict(self.counters())
        d.update({
            "created": w.created, "novel": w.novel, "viable_novel": w.viable_novel,
            "refused": w.refused, "events": w.events, "changes": w.changes,
            "syz": w.syz, "cap_evictions": w.cap_evictions, "n_arch": w.n_arch,
            "n_pass_aff": w.n_pass_aff, "n_pass_act": w.n_pass_act,
            "zone": w.zone, "U": w.U, "sum_p": w.sum_p, "sum_d": w.sum_d,
            "sum_N": w.sum_N, "ia_count": len(w.ia), "hits_count": len(w.hits),
        })
        return d

    # -- RNG streams, read through copies so the draw itself changes nothing
    def rng_draws(self, n):
        out = {}
        for name, r in (("ar", self.ar), ("cr", self.cr), ("er", self.w.er)):
            rr = copy.deepcopy(r)
            out[name] = [rr.random() for _ in range(n)]
        return out


def make(core="true", **kw):
    return lambda: NDAX1Adapter(core=core, **kw)


if __name__ == "__main__":
    SEED = 3000
    K = 1000
    ok = True
    r = H.preflight_b(make(), SEED, K=K)
    print("Pre-flight B, real adapter, seed", SEED, "K", K, "->",
          "PASS" if r["pass"] else "FAIL", {k: r[k] for k in ("hash_identical", "next_draws_identical")})
    ok &= r["pass"]
    for leak in ("rng",):
        rl = H.preflight_b(make(graded_leak=True), SEED, K=K)
        print("graded RNG leak detected:", not rl["pass"])
        ok &= not rl["pass"]
    ci = H.counter_inspection(make(), SEED, steps=1000)
    print("counter inspection (1000 anchor steps) mutated:", ci["mutated"])
    print("  unlisted_mutated:", ci["unlisted_mutated"])
    print("  listed_missing_from_substrate:", ci["listed_missing_from_substrate"])
    print("ADAPTER SELF-TEST:", "OK" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)

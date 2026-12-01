#!/usr/bin/env python3
"""NDAX-1 Stage 1 -- Numogram-desire causal micro-experiment (simulation).

Frozen parameters and decision rules are in REGISTRATION.md. This file is the
simulation only; analysis lives in analyze.py.

Substrate reuse:
  * FullNumogram.py (SHA-256 b6edbe76...) supplies the 29-gate directed graph,
    gate_strength() and syzygy_of(). It is imported, not modified.
  * The shuffled core is a degree-preserving double-edge swap of that graph,
    following the P3.24 rewiring precedent, with edge weights carried along.

Clock: the Numogram event clock advances once per accepted connection. Zone
routing on the true core samples the next zone from the current zone's outgoing
gate weights; the shuffled core does the same on the rewired graph.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter, deque
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from FullNumogram import FULL_NUMOGRAM_GATES, gate_strength, syzygy_of  # noqa: E402

# ---- frozen parameters (see REGISTRATION.md) ----
D = 4                 # feature dimensionality
N_PRIM = 12           # primitive modules
C_WS = 400            # safety cap on composites (FIFO); should not bind
WS_HAZARD = 1.0 / 300.0  # per-step eviction hazard per composite (throughput-independent)
STEPS = 20000         # training steps
TEST_STEPS = 2000     # transfer test steps
K_TRAIN = 6           # training target combinations
K_TEST = 6            # unseen target combinations
R_HIT = 0.07          # target hit radius (Stage 1b; selected by pre-stated pilot rule)
NOVELTY_MIN = 0.15    # archive novelty threshold (raw Euclidean distance)
NOVELTY_WINDOW = 500  # sliding archive: last 500 creations
VIAB_AFF = 0.5        # viability: parent affordance >= this
VIAB_ACT = 0.35       # viability: composite mean activation >= this
PERSIST_MIN = 100     # persistence in steps
REUSE_MIN = 2         # reuse: used as input to >= this many accepted connections
BETA = 1.0
GAMMA = 1.0
DELTA = 2.0
THETA = 1.0
P0 = 0.3              # desire-off baseline connection probability
P_RAND = 0.5          # random-control connection probability
U_RATE = 0.01         # task-utility EMA rate
ABLATED_N = 0.5       # modulation value when the core is ablated
N_ZONES = 10
ALPHAS = (1.0, 2.0, 4.0)
CORES = ("true", "shuffled", "ablated")
REWIRE_ROUNDS = 10


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


# ---------------------------------------------------------------- core

def rewire(edges, rng: random.Random, rounds: int = REWIRE_ROUNDS):
    """Degree-preserving double-edge swap with weights carried along.

    (a->b, w1), (c->d, w2)  becomes  (a->d, w1), (c->b, w2).
    Out-strength of a and c and all in/out-degrees are preserved exactly.
    """
    E = [[s, t, w] for s, t, w in edges]
    m = len(E)
    existing = {(s, t) for s, t, _ in E}
    target = rounds * m
    done = 0
    attempts = 0
    while done < target and attempts < 200 * target:
        attempts += 1
        i, j = rng.sample(range(m), 2)
        a, b, w1 = E[i]
        c, d, w2 = E[j]
        if a == d or c == b or (a, d) in existing or (c, b) in existing:
            continue
        existing.discard((a, b))
        existing.discard((c, d))
        E[i] = [a, d, w1]
        E[j] = [c, b, w2]
        existing.add((a, d))
        existing.add((c, b))
        done += 1
    return [tuple(e) for e in E], {"swaps_done": done, "swap_attempts": attempts}


def build_core(kind: str, seed: int) -> dict:
    if kind == "ablated":
        return {"kind": "ablated", "out": None,
                "N": {z: ABLATED_N for z in range(N_ZONES)}, "swap": None}
    edges = [(int(g["source"]), int(g["target"]), float(gate_strength(g)))
             for g in FULL_NUMOGRAM_GATES]
    swap = None
    if kind == "shuffled":
        edges, swap = rewire(edges, random.Random(seed * 1000 + 19))
    elif kind != "true":
        raise ValueError(kind)
    out = {z: [] for z in range(N_ZONES)}
    for s, t, w in edges:
        out[s].append((t, w))
    for z in range(N_ZONES):
        if not out[z]:
            raise RuntimeError("zone %d has no outgoing gate" % z)
    strength = {z: sum(w for _, w in out[z]) for z in range(N_ZONES)}
    mx = max(strength.values())
    N = {z: strength[z] / mx for z in range(N_ZONES)}
    return {"kind": kind, "out": out, "N": N, "swap": swap}


# ---------------------------------------------------------------- world

class World:
    def __init__(self, seed: int, core: dict, viab_aff: float = VIAB_AFF, viab_act: float = VIAB_ACT,
                 depth_cap=None):
        self.depth_cap = depth_cap          # None = uncapped (Stage 1b/1c substrate)
        self.depth = [0] * N_PRIM
        self.refused = 0
        self.depth_created = Counter()
        self.depth_viable = Counter()
        self.depth_novel = Counter()
        self.depth_ia = Counter()
        self.viab_aff = viab_aff
        self.viab_act = viab_act
        self.n_pass_act = 0
        self.n_pass_aff = 0
        wr = random.Random(seed * 1000 + 7)
        self.feats = [tuple(wr.random() for _ in range(D)) for _ in range(N_PRIM)]
        self.targets = [tuple(wr.random() for _ in range(D)) for _ in range(K_TRAIN)]
        self.unseen = [tuple(wr.random() for _ in range(D)) for _ in range(K_TEST)]
        # Stage 1b composition matrices (dedicated stream; leaves primitives/targets unchanged)
        wm = random.Random(seed * 1000 + 41)
        self.WL = [[wm.random() for _ in range(D)] for _ in range(D)]
        self.WR = [[wm.random() for _ in range(D)] for _ in range(D)]
        self.feat_set = set()
        self.core = core
        self.members = [frozenset([i]) for i in range(N_PRIM)]
        self.efeat = list(self.feats)
        self.eact = [sum(f) / D for f in self.feats]
        self.birth = [0] * N_PRIM
        self.reuse = [0] * N_PRIM
        self.flag = [False] * N_PRIM
        self.ws = deque()
        self.arch = np.zeros((NOVELTY_WINDOW, D))   # ring buffer
        self.n_arch = 0                             # total creations so far
        self.zone = 0
        self.U = 0.0
        self.attempts = 0
        self.accepts = 0
        self.created = 0
        self.novel = 0
        self.viable_novel = 0
        self.ia = []            # persistence (steps) of interesting amalgamations
        self.sum_p = 0.0
        self.sum_d = 0.0
        self.sum_N = 0.0
        self.zone_visits = Counter()
        self.events = 0
        self.changes = 0
        self.syz = 0
        self.hits = set()
        self.hit_times = []      # Stage 2b: steps at which a target was hit
        self.accept_times = []   # Stage 2b: steps at which a connection was accepted
        self.syz_times = []      # Stage 2b: steps at which a syzygy gate transition occurred
        self.er = random.Random(seed * 1000 + 31)   # eviction stream
        self.cap_evictions = 0

    # -- lifecycle
    def retire(self, e: int, t_end: int) -> None:
        persist = t_end - self.birth[e]
        if self.flag[e] and persist >= PERSIST_MIN and self.reuse[e] >= REUSE_MIN:
            self.ia.append(persist)
            self.depth_ia[self.depth[e]] += 1

    def reset_for_test(self, targets) -> None:
        """Reset phase state; credit retained composites against the new targets."""
        self.zone = 0
        self.U = 0.0
        self.hits = set()
        for e in self.ws:
            for k, tg in enumerate(targets):
                if math.sqrt(sum((a - b) ** 2 for a, b in zip(self.efeat[e], tg))) < R_HIT:
                    self.hits.add(k)

    # -- one step
    def step(self, t, ar, cr, targets, controller, alpha, theta) -> None:
        keep = deque()
        for e in self.ws:
            if self.er.random() < WS_HAZARD:
                self.retire(e, t)
            else:
                keep.append(e)
        self.ws = keep
        n = N_PRIM + len(self.ws)
        i, j = ar.sample(range(n), 2)
        ei = i if i < N_PRIM else self.ws[i - N_PRIM]
        ej = j if j < N_PRIM else self.ws[j - N_PRIM]
        fi, fj = self.efeat[ei], self.efeat[ej]
        flow = (self.eact[ei] + self.eact[ej]) / 2.0
        diff = sum(abs(a - b) for a, b in zip(fi, fj)) / D
        ni = math.sqrt(sum(a * a for a in fi))
        nj = math.sqrt(sum(b * b for b in fj))
        cos = sum(a * b for a, b in zip(fi, fj)) / (ni * nj) if ni * nj > 0 else 0.0
        aff = (1.0 + cos) / 2.0
        dpos = (flow + diff + aff) / 3.0
        deficit = 1.0 - flow
        N = self.core["N"][self.zone]

        if controller == "off":
            p = P0
        elif controller == "random":
            p = P_RAND
        elif controller == "deficit":
            p = sigmoid(DELTA * deficit - theta)
        elif controller == "active":
            p = sigmoid(alpha * dpos + BETA * N + GAMMA * self.U - theta)
        else:
            raise ValueError(controller)

        self.attempts += 1
        self.sum_p += p
        self.sum_d += dpos
        self.sum_N += N
        success = False
        if ar.random() < p:
            self.accept_times.append(t)
            success = self._accept(t, ei, ej, aff, targets, cr)
        if success:
            self.hit_times.append(t)
        self.U = (1.0 - U_RATE) * self.U + U_RATE * (1.0 if success else 0.0)

    def _accept(self, t, ei, ej, aff, targets, cr) -> bool:
        self.accepts += 1
        for x in (ei, ej):
            if x >= N_PRIM:
                self.reuse[x] += 1
        # Numogram event: route the zone on a non-ablated core.
        if self.core["out"] is not None:
            outs = self.core["out"][self.zone]
            total = sum(w for _, w in outs)
            u = cr.random() * total
            acc = 0.0
            z_new = outs[-1][0]
            for tgt, w in outs:
                acc += w
                if u < acc:
                    z_new = tgt
                    break
            self.events += 1
            if z_new != self.zone:
                self.changes += 1
            if z_new == syzygy_of(self.zone):
                self.syz += 1
                self.syz_times.append(t)
            self.zone = z_new
            self.zone_visits[z_new] += 1

        d_new = 1 + max(self.depth[ei], self.depth[ej])
        if self.depth_cap is not None and d_new > self.depth_cap:
            self.refused += 1           # connection accepted, composition refused
            return False
        mem = self.members[ei] | self.members[ej]
        L, R = (ei, ej) if ei < ej else (ej, ei)
        fL, fR = self.efeat[L], self.efeat[R]
        feat = tuple(math.fmod(sum(self.WL[d][k] * fL[k] + self.WR[d][k] * fR[k] for k in range(D)), 1.0)
                     for d in range(D))
        self.feat_set.add(tuple(round(x, 9) for x in feat))
        act = sum(feat) / D
        pass_aff = aff >= self.viab_aff
        pass_act = act >= self.viab_act
        self.n_pass_aff += int(pass_aff)
        self.n_pass_act += int(pass_act)
        viable = pass_aff and pass_act
        nvalid = min(self.n_arch, NOVELTY_WINDOW)
        if nvalid == 0:
            dist = float("inf")
        else:
            dist = float(np.sqrt(((self.arch[:nvalid] - np.array(feat)) ** 2).sum(1)).min())
        novel = dist >= NOVELTY_MIN
        self.arch[self.n_arch % NOVELTY_WINDOW] = feat
        self.n_arch += 1
        self.created += 1
        if novel:
            self.novel += 1
        if viable and novel:
            self.viable_novel += 1

        e = len(self.members)
        self.members.append(mem)
        self.efeat.append(feat)
        self.eact.append(act)
        self.birth.append(t)
        self.reuse.append(0)
        self.flag.append(viable and novel)
        self.depth.append(d_new)
        self.depth_created[d_new] += 1
        if viable:
            self.depth_viable[d_new] += 1
        if novel:
            self.depth_novel[d_new] += 1
        self.ws.append(e)
        if len(self.ws) > C_WS:
            old = self.ws.popleft()
            self.cap_evictions += 1
            self.retire(old, t)

        success = False
        for k, tg in enumerate(targets):
            if math.sqrt(sum((a - b) ** 2 for a, b in zip(feat, tg))) < R_HIT:
                self.hits.add(k)
                success = True
        return success


# ---------------------------------------------------------------- runs

def entropy(counter: Counter) -> float:
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    return -sum((c / tot) * math.log2(c / tot) for c in counter.values() if c)


CELLS = []
for _core in CORES:
    CELLS.append(("off", 0.0, THETA, _core))
    CELLS.append(("deficit", 0.0, THETA, _core))
    CELLS.append(("random", 0.0, THETA, _core))
    for _a in ALPHAS:
        CELLS.append(("active", _a, THETA, _core))
# Sensitivity pair (secondary): theta varied for the medium active cell, true core.
CELLS.append(("active", 2.0, 0.5, "true"))
CELLS.append(("active", 2.0, 1.5, "true"))


def cell_name(c):
    name = "%s|a%g|th%g|%s" % tuple(c[:4])
    return name if len(c) == 4 else name + "|" + c[4]


# Stage 1c viability levels: (AFF cutoff, ACT cutoff). Moderate = Stage 1b values.
# Extended once under the calibration rule (stage1c/CALIBRATION_RULE.md); values are literal.
VIABILITY = {
    "moderate": (0.50, 0.35),
    "act_strict": (0.50, 0.70),      # ACT x2.0
    "act_lax": (0.50, 0.0875),       # ACT x0.25
    "aff_strict": (0.95, 0.35),      # AFF strict capped at 0.95
    "aff_lax": (0.125, 0.35),        # AFF x0.25 (no-op: every pair already passes at 0.25)
}


def run_one(job):
    seed, cell = job
    controller, alpha, theta, core_kind = cell[:4]
    level = cell[4] if len(cell) > 4 else "moderate"
    depth_cap = cell[5] if len(cell) > 5 else None
    viab_aff, viab_act = VIABILITY[level]
    core = build_core(core_kind, seed)
    w = World(seed, core, viab_aff, viab_act, depth_cap)
    ar = random.Random(seed * 1000 + 11)
    cr = random.Random(seed * 1000 + 13)
    for t in range(STEPS):
        w.step(t, ar, cr, w.targets, controller, alpha, theta)
    for e in list(w.ws):
        w.retire(e, STEPS)
    ia_count = len(w.ia)
    train_hits = len(w.hits)
    train_ws_size = len(w.ws)

    fresh = World(seed, build_core(core_kind, seed), viab_aff, viab_act, depth_cap)
    tw = copy.deepcopy(w)
    tw.reset_for_test(tw.unseen)
    fresh.reset_for_test(fresh.unseen)
    tw.er = random.Random(seed * 1000 + 37)
    fresh.er = random.Random(seed * 1000 + 37)
    tar = random.Random(seed * 1000 + 23)
    tcr = random.Random(seed * 1000 + 29)
    fr = random.Random(seed * 1000 + 23)
    fcr = random.Random(seed * 1000 + 29)
    for t in range(TEST_STEPS):
        tw.step(t, tar, tcr, tw.unseen, controller, alpha, theta)
    for t in range(TEST_STEPS):
        fresh.step(t, fr, fcr, fresh.unseen, controller, alpha, theta)
    trained_unseen = len(tw.hits)
    fresh_unseen = len(fresh.hits)

    events = w.events
    return {
        "cell": cell_name(cell),
        "controller": controller,
        "alpha": alpha,
        "theta": theta,
        "core": core_kind,
        "seed": seed,
        "attempts": w.attempts,
        "accepts": w.accepts,
        "energy": w.accepts,
        "created": w.created,
        "novel": w.novel,
        "viable_novel": w.viable_novel,
        "ia_count": ia_count,
        "ia_per_1e5": ia_count * 100000.0 / STEPS,
        "ia_mean_persist": (sum(w.ia) / ia_count) if ia_count else 0.0,
        "archive_size": min(w.n_arch, NOVELTY_WINDOW),
        "train_targets_hit": train_hits,
        "train_ws_size": train_ws_size,
        "mean_p": w.sum_p / w.attempts,
        "mean_dpos": w.sum_d / w.attempts,
        "mean_N": w.sum_N / w.attempts,
        "U_final": w.U,
        "gate_change_rate": (w.changes / events) if events else 0.0,
        "syzygy_coupling": (w.syz / events) if events else 0.0,
        "routing_entropy": entropy(w.zone_visits),
        "chrono_diversity": len(w.zone_visits) / float(N_ZONES),
        "trained_unseen_hits": trained_unseen,
        "fresh_unseen_hits": fresh_unseen,
        "transfer_gain": trained_unseen - fresh_unseen,
        "swap_done": (core["swap"] or {}).get("swaps_done", 0),
        "cap_evictions": w.cap_evictions,
        "distinct_feature_frac": len(w.feat_set) / max(1, w.created),
        "viab_level": level,
        "depth_cap": depth_cap if depth_cap is not None else "uncapped",
        "refused": w.refused,
        "max_depth": max(w.depth),
        "mean_depth_created": (sum(d * n for d, n in w.depth_created.items()) / max(1, w.created)),
        "depth_created": {str(k): v for k, v in sorted(w.depth_created.items())},
        "depth_viable": {str(k): v for k, v in sorted(w.depth_viable.items())},
        "depth_novel": {str(k): v for k, v in sorted(w.depth_novel.items())},
        "depth_ia": {str(k): v for k, v in sorted(w.depth_ia.items())},
        "viab_aff_cut": viab_aff,
        "viab_act_cut": viab_act,
        "frac_pass_aff": w.n_pass_aff / max(1, w.created),
        "frac_pass_act": w.n_pass_act / max(1, w.created),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-start", type=int, required=True)
    ap.add_argument("--seed-end", type=int, required=True, help="exclusive")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    jobs = [(s, c) for s in range(args.seed_start, args.seed_end) for c in CELLS]
    with Pool(args.workers) as pool:
        rows = pool.map(run_one, jobs, chunksize=1)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("wrote %d rows to %s" % (len(rows), args.out))


if __name__ == "__main__":
    main()

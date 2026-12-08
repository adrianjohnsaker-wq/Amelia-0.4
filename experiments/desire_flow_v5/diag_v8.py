"""Diagnostics for the v8 pilot (seed 0, CANON). Not a registered test. Logs per substrate step:
gate permeability and zone activation (saturation at their clip bounds), the score margin between the best
and second-best option (near-ties), and the periodicity of the tail of the zone sequence (cycling).
Checks that the diagnostic loop reproduces flow_v8.run exactly (same digest) before any reading is taken.
"""
import hashlib
import math
import random
import statistics
import sys

import flow_v8 as fv
from flow_v8 import Substrate, N, K, EPS, DEMON, CLASS_NAME
from flow5 import PARAMS, sigmoid, choose
from DynamicNumogram import evolve_trait_step

P_LO, P_HI = 0.2, 0.98
A_LO, A_HI = 0.04, 0.98


class Diag(Substrate):
    def step_logged(self, bias):
        s = self.cur
        tel = self.gov.telemetry()
        readout = self.mem.read_memory_bias()
        evolve_trait_step(self.zones, self.gates, float(tel["momentumDampingFactor"]),
                          float(tel["advisoryWeight"]), readout.bias_vector, False)
        self.gov.audit(self.zones, readout.hysteresis_tension, False)
        options = [g for g in self.gates if bool(g["isOpen"]) and int(g["source"]) == s]
        scores = []
        tgt = s
        best = -float("inf")
        for g in options:
            t = int(g["target"])
            z = self.zones[t]
            sc = (float(g["flux"]) * (1.0 - float(g["resistance"])) + bias[s][t] * 0.4
                  + float(z["activation"]) * 0.2 + math.cos(float(z["phaseAngle"])) * 0.1)
            scores.append(sc)
            if sc > best:
                best = sc
                tgt = t
        margin = None
        if len(scores) >= 2:
            top = sorted(scores, reverse=True)
            margin = top[0] - top[1]
        src, dst = self.zones[s], self.zones[tgt]
        flux_delta = round(max(0.005, min(0.18, abs(float(dst["activation"]) - float(src["activation"])) * 0.12
                                         + 0.025)), 6)
        phase_coh = round(max(0.05, min(1.0, (1.0 + math.cos(float(dst["phaseAngle"]) - float(src["phaseAngle"]))) / 2.0)), 6)
        self.steps += 1
        self.mem.append({"blockIndex": self.steps, "depth": self.steps, "targetZone": tgt,
                         "fluxDelta": flux_delta, "phaseCoherence": phase_coh, "strainRelaxation": 0.025,
                         "timestamp": self.steps, "kind": "STEP", "fromZone": s})
        self.cur = tgt
        perms = [float(g["permeability"]) for g in self.gates]
        acts = [float(z["activation"]) for z in self.zones.values()]
        flux_term = [float(g["flux"]) * (1.0 - float(g["resistance"])) for g in self.gates]
        return {"tgt": tgt, "margin": margin, "n_options": len(options),
                "perm_min": min(perms), "perm_max": max(perms), "perm_mean": statistics.fmean(perms),
                "perm_at_lo": sum(p <= P_LO + 1e-12 for p in perms), "perm_at_hi": sum(p >= P_HI - 1e-12 for p in perms),
                "act_min": min(acts), "act_max": max(acts), "act_mean": statistics.fmean(acts),
                "act_at_lo": sum(a <= A_LO + 1e-12 for a in acts), "act_at_hi": sum(a >= A_HI - 1e-12 for a in acts),
                "flux_term_sum": sum(flux_term), "flux_delta": flux_delta}


def diag_run(seed, P=PARAMS):
    desire_rng = random.Random(seed * 7919 + 1)
    sub = Diag()
    Wd = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = 0
    archive = set()
    digest = hashlib.sha256()
    logs = []
    zone_seq = []
    for _ in range(P["T"]):
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = desire_rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1
        bias = [[(Wd[s][t] / sum(Wd[s])) if sum(Wd[s]) > 0 else 0.0 for t in range(N)] for s in range(N)]
        item = [sub.cur]
        for _k in range(K):
            info = sub.step_logged(bias)
            logs.append(info)
            zone_seq.append(info["tgt"])
            item.append(info["tgt"])
        key = tuple(item)
        archive.add(key)
        digest.update(repr(key).encode())
        flat = [Wd[i][j] + EPS for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]
    return {"digest": digest.hexdigest(), "events": events, "distinct": len(archive),
            "logs": logs, "zone_seq": zone_seq}


def minimal_period(seq, max_p=200):
    """Smallest p such that seq[i] == seq[i+p] for every i in the tail; None if no period <= max_p."""
    for p in range(1, max_p + 1):
        if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
            return p
    return None


def main():
    d = diag_run(0)
    ref = fv.run(0, "CANON")
    same = d["digest"] == ref["seq_digest"]
    print(f"diagnostic loop reproduces flow_v8.run digest: {same}  (events {d['events']}, distinct {d['distinct']})")
    logs = d["logs"]
    n = len(logs)
    print(f"substrate steps: {n}")
    for k in (0, 1000, 10000, n - 1):
        L = logs[k]
        print(f"step {k:6d}: perm min {L['perm_min']:.3f} max {L['perm_max']:.3f} mean {L['perm_mean']:.3f} "
              f"at_lo {L['perm_at_lo']} at_hi {L['perm_at_hi']} | act min {L['act_min']:.3f} max {L['act_max']:.3f} "
              f"at_lo {L['act_at_lo']} at_hi {L['act_at_hi']} | flux_term_sum {L['flux_term_sum']:.4f}")
    margins = [L["margin"] for L in logs if L["margin"] is not None]
    print(f"score margin (best - second best) over steps with >=2 options: median {statistics.median(margins):.5f}, "
          f"share < 0.001: {sum(m < 0.001 for m in margins) / len(margins):.4f}, share < 0.01: "
          f"{sum(m < 0.01 for m in margins) / len(margins):.4f}")
    tail = d["zone_seq"][-2000:]
    per = minimal_period(tail)
    print(f"tail (last 2000 steps) zone sequence minimal period: {per}")
    dwell = sum(1 for z0, z1 in zip(d["zone_seq"][:-1], d["zone_seq"][1:]) if z0 == z1)
    print(f"dwell transitions overall: {dwell} of {n - 1}")
    print(f"zone visit counts (whole run): {[d['zone_seq'].count(z) for z in range(N)]}")


if __name__ == "__main__":
    main()

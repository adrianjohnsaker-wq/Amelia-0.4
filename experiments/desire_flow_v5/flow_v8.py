"""v8: desire flow through the substrate Numogram. Specification: SPEC_v8_SUBSTRATE_FLOW.md.

The substrate step is a port of DynamicNumogramProcess.step (experiments/p316/DynamicNumogram.py), with one
change: the route score uses the desire bias b[s][t] = W_d[s][t] / max(1, max W_d) in place of the memory bias.
The test in test_flow_v8.py checks the port against the runtime with the memory bias.
"""
import hashlib
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P316 = HERE.parent / "p316"
for _p in (HERE, P316):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from DynamicNumogram import (CognitiveGovernor, IntegratedMemorySystem, deep_gates,  # noqa: E402
                             deep_zones, evolve_trait_step)
from FullNumogram import FULL_NUMOGRAM_GATES  # noqa: E402
from flow5 import PARAMS, choose, sigmoid  # noqa: E402
from pandemonium_roster import ROSTER  # noqa: E402

N = 10
K = 4
EPS = 0.05
DEMON = {(a, b): (name, cls) for _, name, a, b, cls in ROSTER}
CLASS_NAME = {"A": "amphidemon", "C": "chronodemon", "S": "chronodemon", "X": "xenodemon"}
ARMS = ("CANON", "NOTRANSFER", "UNIFORM")


class Substrate:
    def __init__(self):
        self.zones = deep_zones()
        self.gates = deep_gates(FULL_NUMOGRAM_GATES)
        self.p0 = [float(g["permeability"]) for g in self.gates]
        self.mem = IntegratedMemorySystem()
        self.gov = CognitiveGovernor(0.88, 0.72)
        self.cur = 0
        self.steps = 0
        self.anti_lock_steps = 0
        self.class_counts = {"amphidemon": 0, "chronodemon": 0, "xenodemon": 0, "dwell": 0, "no_option": 0}

    def step(self, bias_matrix=None, transfer=True, uniform_rng=None, score_bias="desire"):
        """One substrate step from self.cur. Returns (target zone, Pandemonium reading of the step)."""
        s = self.cur
        tel = self.gov.telemetry()
        readout = self.mem.read_memory_bias()
        evolve_trait_step(self.zones, self.gates if transfer else [],
                          float(tel["momentumDampingFactor"]), float(tel["advisoryWeight"]),
                          readout.bias_vector, False)
        self.gov.audit(self.zones, readout.hysteresis_tension, False)
        if self.gov.is_anti_lock_active:
            self.anti_lock_steps += 1

        options = [g for g in self.gates if bool(g["isOpen"]) and int(g["source"]) == s]
        if not options:
            tgt, cls_name, reading = s, "no_option", "dwell"
        elif uniform_rng is not None:
            chosen = options[uniform_rng.randrange(len(options))]
            tgt = int(chosen["target"])
        else:
            best = -float("inf")
            tgt = s
            for g in options:
                t = int(g["target"])
                z = self.zones[t]
                b = readout.bias_vector[t] if score_bias == "memory" else bias_matrix[s][t]
                score = (float(g["flux"]) * (1.0 - float(g["resistance"]))
                         + b * 0.4
                         + float(z["activation"]) * 0.2
                         + math.cos(float(z["phaseAngle"])) * 0.1)
                if score > best:
                    best = score
                    tgt = t
        if options and tgt != s:
            key = (max(s, tgt), min(s, tgt))
            name, cls = DEMON[key]
            cls_name, reading = CLASS_NAME[cls], name
        elif options:
            cls_name, reading = "dwell", "dwell"
        self.class_counts[cls_name] += 1

        src, dst = self.zones[s], self.zones[tgt]
        flux_delta = round(max(0.005, min(0.18, abs(float(dst["activation"]) - float(src["activation"])) * 0.12
                                         + 0.025)), 6)
        phase_coh = round(max(0.05, min(1.0, (1.0 + math.cos(float(dst["phaseAngle"]) - float(src["phaseAngle"]))) / 2.0)), 6)
        self.steps += 1
        self.mem.append({"blockIndex": self.steps, "depth": self.steps, "targetZone": tgt,
                         "fluxDelta": flux_delta, "phaseCoherence": phase_coh, "strainRelaxation": 0.025,
                         "timestamp": self.steps, "kind": "STEP", "fromZone": s})
        self.cur = tgt
        return tgt, reading


def run(seed, arm="CANON", P=PARAMS):
    if arm not in ARMS:
        raise ValueError(arm)
    desire_rng = random.Random(seed * 7919 + 1)
    uni_rng = random.Random(seed * 982451653 + 5) if arm == "UNIFORM" else None
    sub = Substrate()
    Wd = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = viable = novel = novel_viable = 0
    archive = set()
    demon_archive = set()
    digest = hashlib.sha256()
    for _ in range(P["T"]):
        p = sigmoid(P["b0"] + P["b1"] * I)
        event = desire_rng.random() < p
        I *= (1.0 - P["lam"])
        if not event:
            continue
        events += 1
        bias = [[(Wd[s][t] / sum(Wd[s])) if sum(Wd[s]) > 0 else 0.0 for t in range(N)] for s in range(N)]
        item = [sub.cur]
        reading = []
        for _k in range(K):
            tgt, rd = sub.step(bias, transfer=(arm != "NOTRANSFER"), uniform_rng=uni_rng)
            item.append(tgt)
            reading.append(rd)
        pos = sorted(Wd[i][j] for i in range(N) for j in range(N) if Wd[i][j] > 0)
        theta = pos[(len(pos) - 1) // 2] if pos else float("inf")
        is_viable = all(Wd[a][b] >= theta for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        demon_archive.add(tuple(reading))
        digest.update(repr(key).encode())
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)
        flat = [Wd[i][j] + EPS for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]

    drift = sum(abs(float(g["permeability"]) - p0) for g, p0 in zip(sub.gates, sub.p0)) / len(sub.gates)
    return {
        "seed": seed, "arm": arm, "events": events, "viable": viable, "novel": novel,
        "novel_viable": novel_viable, "distinct_outputs": len(archive),
        "distinct_demon_sequences": len(demon_archive), "steps": sub.steps,
        "class_counts": sub.class_counts, "anti_lock_steps": sub.anti_lock_steps,
        "max_wd": max(max(r) for r in Wd), "perm_drift": drift, "seq_digest": digest.hexdigest(),
        "viable_per_event": viable / events if events else None,
        "novel_viable_per_event": novel_viable / events if events else None,
    }

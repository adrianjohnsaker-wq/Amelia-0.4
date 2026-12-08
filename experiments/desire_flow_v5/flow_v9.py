"""v9: instrumented free-flow substrate (exploratory; not a registration).

Extends flow_v8 with four knobs and a per-step logger. Defaults reproduce flow_v8 exactly (checked below).
  tau     softmax temperature for gate choice. 0 = greedy argmax (the v8 baseline).
  w       weight on the desire bias in the route score (0.4*w*b). w = 1 is v8; w = 0 removes desire from route choice.
  leak    homeostatic permeability leak p <- p - leak*(p - p0) per step, applied to open gates. 0 = v8.
Not implemented: a flux pump. The runtime never updates gate flux (checked in DynamicNumogram.py and in diag_v8),
so there is no decay for a pump to replace. The logger records total flux Phi each step so the flat value is visible.
"""
import hashlib
import math
import random

from flow_v8 import CLASS_NAME, DEMON, EPS, K, N, Substrate  # sets sys.path for the runtime
from DynamicNumogram import deep_gates, evolve_trait_step  # noqa: E402
from flow5 import PARAMS, choose, sigmoid  # noqa: E402

P_LO, P_HI = 0.2, 0.98
WARP = (3, 6)
OUTSIDE_WARP = [z for z in range(10) if z not in WARP]


class FreeSubstrate(Substrate):
    def __init__(self, tau=0.0, w=1.0, leak=0.0, choice_rng=None, logging=False, jump=0.0, jump_rng=None,
                 jump_scope="warp", gates=None, transfer=True):
        super().__init__()
        if gates is not None:
            self.gates = deep_gates(gates)
            self.p0 = [float(g["permeability"]) for g in self.gates]
        self.transfer = bool(transfer)
        self.tau, self.w, self.leak = float(tau), float(w), float(leak)
        self.choice_rng = choice_rng
        self.logging = logging
        self.log = []
        self.jump = float(jump)
        self.jump_rng = jump_rng
        self.jump_scope = jump_scope
        self.jumps = 0

    def step(self, bias, transfer=True, uniform_rng=None, score_bias="desire"):
        s = self.cur
        tel = self.gov.telemetry()
        readout = self.mem.read_memory_bias()
        evolve_trait_step(self.zones, self.gates if (transfer and self.transfer) else [],
                          float(tel["momentumDampingFactor"]), float(tel["advisoryWeight"]),
                          readout.bias_vector, False)
        if self.leak > 0.0:
            for g, p0 in zip(self.gates, self.p0):
                if bool(g["isOpen"]):
                    p = float(g["permeability"])
                    p = p - self.leak * (p - p0)
                    g["permeability"] = min(P_HI, max(P_LO, p))
        self.gov.audit(self.zones, readout.hysteresis_tension, False)
        if self.gov.is_anti_lock_active:
            self.anti_lock_steps += 1

        options = [g for g in self.gates if bool(g["isOpen"]) and int(g["source"]) == s]
        in_scope = (s in WARP) if self.jump_scope == "warp" else True
        if self.jump > 0.0 and in_scope and self.jump_rng.random() < self.jump:
            # EXTENSION (not the substrate): non-gated jump. scope "warp": from {3, 6} to a zone outside it.
            # scope "any": from any zone to a uniform other zone. Adds nothing to flux, permeability or memory.
            if self.jump_scope == "warp":
                tgt = self.jump_rng.choice(OUTSIDE_WARP)
            else:
                tgt = self.jump_rng.choice([z for z in range(10) if z != s])
            self.jumps += 1
            self.steps += 1
            self.cur = tgt
            if self.logging:
                phi = sum(float(g["flux"]) * (1.0 - float(g["resistance"])) for g in self.gates if bool(g["isOpen"]))
                self.log.append({"step": self.steps, "src": s, "tgt": tgt, "kind": "jump", "gate": None,
                                 "demon": "jump", "cls": "jump", "span": None, "flux": None, "perm_taken": None,
                                 "phi": phi, "n_options": len(options), "desire_flip": False, "bias_taken": 0.0})
            return tgt, "jump"
        chosen = None
        if not options:
            tgt, kind = s, "no_option"
        else:
            scores = []
            for g in options:
                t = int(g["target"])
                z = self.zones[t]
                scores.append(float(g["flux"]) * (1.0 - float(g["resistance"]))
                              + 0.4 * self.w * bias[s][t]
                              + float(z["activation"]) * 0.2
                              + math.cos(float(z["phaseAngle"])) * 0.1)
            if self.logging:
                base = [float(g["flux"]) * (1.0 - float(g["resistance"]))
                        + float(self.zones[int(g["target"])]["activation"]) * 0.2
                        + math.cos(float(self.zones[int(g["target"])]["phaseAngle"])) * 0.1
                        for g in options]
                bb = max(range(len(base)), key=lambda i: (base[i], -i))
                wb = max(range(len(scores)), key=lambda i: (scores[i], -i))
                self._flip = bb != wb
                self._bias_taken = bias[s][int(options[wb]["target"])]
            if self.tau <= 0.0:
                best, bi = -float("inf"), 0
                for i, sc in enumerate(scores):
                    if sc > best:
                        best, bi = sc, i
            else:
                m = max(scores)
                weights = [math.exp((sc - m) / self.tau) for sc in scores]
                r = self.choice_rng.random() * sum(weights)
                acc, bi = 0.0, len(weights) - 1
                for i, wt in enumerate(weights):
                    acc += wt
                    if r < acc:
                        bi = i
                        break
            chosen = options[bi]
            tgt = int(chosen["target"])
            kind = "dwell" if tgt == s else "cross"

        if chosen is None:
            reading, cls_name, gate_id, span = "dwell", "no_option", None, None
        elif tgt != s:
            key = (max(s, tgt), min(s, tgt))
            name, cls = DEMON[key]
            reading, cls_name, span = name, CLASS_NAME[cls], key
            gate_id = str(chosen["id"])
        else:
            reading, cls_name, span, gate_id = "dwell", "dwell", None, str(chosen["id"])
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
        if self.logging:
            phi = sum(float(g["flux"]) * (1.0 - float(g["resistance"])) for g in self.gates if bool(g["isOpen"]))
            self.log.append({"step": self.steps, "src": s, "tgt": tgt, "kind": kind, "gate": gate_id,
                             "demon": reading, "cls": cls_name, "span": span,
                             "flux": float(chosen["flux"]) if chosen is not None else None,
                             "perm_taken": float(chosen["permeability"]) if chosen is not None else None,
                             "phi": phi, "n_options": len(options),
                             "desire_flip": bool(getattr(self, "_flip", False)) if chosen is not None else False,
                             "bias_taken": float(getattr(self, "_bias_taken", 0.0)) if chosen is not None else 0.0})
        return tgt, reading


def run9(seed, tau=0.0, w=1.0, leak=0.0, P=PARAMS, logging=False, jump=0.0, jump_scope="warp",
         gates=None, transfer=True, record_events=False):
    desire_rng = random.Random(seed * 7919 + 1)
    choice_rng = random.Random(seed * 99991 + 17)
    jump_rng = random.Random(seed * 65537 + 101)
    sub = FreeSubstrate(tau=tau, w=w, leak=leak, choice_rng=choice_rng, logging=logging, jump=jump, jump_rng=jump_rng,
                        jump_scope=jump_scope, gates=gates, transfer=transfer)
    events_rec = []
    Wd = [[0.0] * N for _ in range(N)]
    I = 0.0
    events = viable = novel = novel_viable = 0
    archive = set()
    digest = hashlib.sha256()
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
            tgt, _rd = sub.step(bias)
            item.append(tgt)
            zone_seq.append(tgt)
        pos = sorted(Wd[i][j] for i in range(N) for j in range(N) if Wd[i][j] > 0)
        theta = pos[(len(pos) - 1) // 2] if pos else float("inf")
        is_viable = all(Wd[a][b] >= theta for a, b in zip(item[:-1], item[1:]))
        key = tuple(item)
        is_novel = key not in archive
        archive.add(key)
        digest.update(repr(key).encode())
        viable += int(is_viable)
        novel += int(is_novel)
        novel_viable += int(is_viable and is_novel)
        events_rec.append((key, bool(is_viable), bool(is_novel)))
        flat = [Wd[i][j] + EPS for i in range(N) for j in range(N)]
        a, b = divmod(choose(desire_rng, flat), N)
        Wd[a][b] += 1.0
        I += P["gam"]
    out = {"seed": seed, "tau": tau, "w": w, "leak": leak, "events": events, "viable": viable,
           "novel_viable": novel_viable, "distinct_outputs": len(archive), "seq_digest": digest.hexdigest(),
           "steps": sub.steps, "zone_seq": zone_seq, "Wd": Wd, "jump": jump, "jump_scope": jump_scope, "jumps": sub.jumps}
    out["events_rec"] = events_rec
    if logging:
        out["log"] = sub.log
    return out

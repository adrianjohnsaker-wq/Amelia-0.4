#!/usr/bin/env python3
"""GOAL-RESPONSE-3T partner: a gap-junction tissue as a distinct operating-system process (numpy only; Python 3.8 compatible).

Ten cells on a ring with first and second neighbour gap junctions (conductances from the seed). Each cell has a membrane voltage V that leaks toward a private
resting pattern E, is coupled through the junctions, and receives noise. E drifts slowly toward the voltages that reached it. The response at each step is the
most depolarised cell (zone 0 to 9). The interface's zone z is the cue: attend drives cell z, complement drives cell 9 - z, avoid hyperpolarises cell z,
indifferent receives no cue. Constants are fixed by the registration (REGISTRATION_3T.md); any change is a new study.

Protocol (the same as GOAL-RESPONSE-2's source, one JSON object per line on stdin, one reply per line on stdout):
  plan   {cases, steps, reseat, switch, reveal, seeds, starts}  draw stances (balanced), commit; reveal=true only for training episodes
  step   {case_id, run, cue}      the tissue answers the cue with its next zone (run 'L' live, 'C' circle control)
  twin   {case_id}                the same tissue given no cue at all (its uncued twin)
  lock   {decisions_sha256}       after the decisions are sealed: reveal stances, salts, responses and the tissue's next-response distributions

The re-seating rule concerns the Warp of the Numogram interface; the tissue has no Warp and ignores it (its 'reseat' is accepted and unused).
"""
import json
import os
import random
import secrets
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402

N_CELLS = 10
K_SUB = 8
DT = 0.1
NOISE = 0.05        # registered setting, unchanged in R2 (GR3T_R2_AMENDMENT.md section 2)
STRENGTH = 0.10     # R2: matched on training seeds 91,000,000 to 91,000,149 (GR3T_R2_AMENDMENT.md section 3)
DRIFT = 0.5         # R2: was 0.05 in R1; the R1 stream had no order (diagnostics/DIAGNOSIS.md)
VIRTUAL_DRAWS = 512


def build(seed):
    r = np.random.default_rng(seed)
    g = np.zeros((N_CELLS, N_CELLS))
    for i in range(N_CELLS):
        for d, w in ((1, 0.25), (2, 0.08)):
            j = (i + d) % N_CELLS
            g[i, j] = g[j, i] = w * (0.7 + 0.6 * r.random())
    e = r.normal(0, 1, N_CELLS)
    return g, e


def substep(v, e, g, inj, noise):
    for k in range(K_SUB):
        gj = g @ v - g.sum(1) * v
        v = v + DT * (-(v - e) + gj + inj) + np.sqrt(DT) * NOISE * noise[k]
    return v


def injection(stance, cue):
    inj = np.zeros(N_CELLS)
    if cue is None:
        return inj
    if stance == "attend":
        inj[cue] = STRENGTH
    elif stance == "complement":
        inj[9 - cue] = STRENGTH
    elif stance == "avoid":
        inj[cue] = -STRENGTH
    return inj


class Tissue(object):
    def __init__(self, seed, start):
        self.g, self.e = build(seed)
        self.v = self.e.copy()
        self.v[int(start)] += 1.0          # the start state: the resting pattern plus a unit bump at the drawn start cell
        self.rng = np.random.default_rng(seed + 0x1000)
        self.t = 0
        self.zones = []
        self.virtual = []

    def next_distribution(self, inj, seed):
        """The ceiling: the distribution of the next response from this state and cue, estimated on a copy with its own draws."""
        r = np.random.default_rng(seed)
        counts = np.zeros(N_CELLS)
        for _ in range(VIRTUAL_DRAWS):
            vn = substep(self.v.copy(), self.e, self.g, inj, r.normal(size=(K_SUB, N_CELLS)))
            counts[int(np.argmax(vn))] += 1
        return counts / VIRTUAL_DRAWS

    def advance(self, inj, want_virtual):
        virt = None
        if want_virtual:
            virt = self.next_distribution(inj, 0x5EED ^ (self.t * 7919) ^ int(self.rng.integers(1 << 30)))
        noise = self.rng.normal(size=(K_SUB, N_CELLS))
        self.v = substep(self.v, self.e, self.g, inj, noise)
        self.e = self.e + DRIFT * (self.v - self.e)
        resp = int(np.argmax(self.v))
        self.t += 1
        self.zones.append(resp)
        if virt is not None:
            self.virtual.append([round(float(x), 10) for x in virt.tolist()])
        return resp


def commitment(case_id, stance, stance2, switch_at, salt):
    return G.sha_text("|".join([case_id, str(stance), str(stance2), str(switch_at), salt]))


def main():
    cases, locked, config = {}, False, {}
    for line in sys.stdin:
        try:
            cmd = json.loads(line)
            op = cmd["op"]
            if op == "plan":
                assert not locked and not cases
                ids = list(cmd["cases"])
                assert len(ids) == len(set(ids))
                config = {"steps": int(cmd["steps"]), "reseat": bool(cmd["reseat"]), "switch": bool(cmd["switch"]), "reveal": bool(cmd.get("reveal"))}
                order = [i % 4 for i in range(len(ids))]
                random.SystemRandom().shuffle(order)
                out = {}
                for cid, s in zip(ids, order):
                    stance, stance2, switch_at = G.STANCES[s], None, 0
                    if config["switch"]:
                        switch_at = 8 + secrets.randbelow(9)
                        others = [n for n in G.STANCES if n != stance]
                        stance2 = others[secrets.randbelow(3)]
                    salt = secrets.token_hex(16)
                    cases[cid] = {"stance": stance, "stance2": stance2, "switch_at": switch_at, "salt": salt,
                                  "seed": int(cmd["seeds"][cid]), "start": int(cmd["starts"][cid]), "runs": {}, "twin": None}
                    out[cid] = commitment(cid, stance, stance2, switch_at, salt)
                result = {"ok": True, "commitments": out}
                if cmd.get("reveal"):
                    result["stances"] = {cid: [cases[cid]["stance"], cases[cid]["stance2"], cases[cid]["switch_at"]] for cid in ids}
            elif op == "step":
                assert not locked
                c = cases[cmd["case_id"]]
                run = c["runs"].get(cmd["run"])
                if run is None:
                    run = c["runs"][cmd["run"]] = Tissue(c["seed"], c["start"])
                    run.run_name = cmd["run"]
                assert run.t < config["steps"]
                stance = c["stance2"] if (c["switch_at"] and run.t >= c["switch_at"]) else c["stance"]
                cue = int(cmd["cue"])
                assert 0 <= cue < N_CELLS
                resp = run.advance(injection(stance, cue), want_virtual=(cmd["run"] == "L" and not config["reveal"]))
                result = {"ok": True, "zone": resp, "step": run.t}
            elif op == "twin":
                assert not locked
                c = cases[cmd["case_id"]]
                tw = Tissue(c["seed"], c["start"])
                for _ in range(config["steps"]):
                    tw.advance(injection("indifferent", None), want_virtual=False)
                c["twin"] = list(tw.zones)
                result = {"ok": True, "zones": c["twin"]}
            elif op == "lock":
                assert not locked and cases
                assert all("L" in c["runs"] and c["runs"]["L"].t == config["steps"] for c in cases.values())
                digest = cmd["decisions_sha256"]
                assert isinstance(digest, str) and len(digest) == 64 and all(ch in "0123456789abcdef" for ch in digest)
                locked = True
                result = {"ok": True, "locked_decisions_sha256": digest, "reveals": {
                    cid: {"stance": c["stance"], "stance2": c["stance2"], "switch_at": c["switch_at"], "salt": c["salt"],
                          "virtual": {name: r.virtual for name, r in c["runs"].items()}, "zones": {name: r.zones for name, r in c["runs"].items()}}
                    for cid, c in cases.items()}}
            else:
                raise ValueError("unsupported operation")
        except Exception as exc:
            result = {"ok": False, "error": type(exc).__name__ + ": " + str(exc)[:200]}
        sys.stdout.write(json.dumps(result, separators=(",", ":")) + "\n")
        sys.stdout.flush()
        if locked:
            return


if __name__ == "__main__":
    main()

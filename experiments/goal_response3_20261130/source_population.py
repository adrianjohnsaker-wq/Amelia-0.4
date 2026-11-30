#!/usr/bin/env python3
"""The partner B of GOAL-RESPONSE-3: a Cybergothic population (engine r7, copied into experiments/cybergothic/engine_r7), as a distinct operating-system process.
The interface's zone is the cue; the cue is delivered according to a private POLICY, drawn here by the operating system's randomness, balanced across a block, committed by hash
before any cue, and revealed only at the lock: attend (a nutrient pulse of 1.0 on the rich channel of the interface's zone), complement (the same on the zone 9 minus it),
avoid (up to 1.0 removed from the rich channel of the interface's zone), indifferent (nothing). The population's answer is the zone where its agents harvested most in the next unit
of model time (ties to the lowest zone; no harvest keeps the last answer). What the population does with the cue is its own ecology. Same protocol as the lineage process:

  plan   {cases, steps, reseat, switch, reveal, seeds, starts}      draw policies (balanced), commit; reveal=true only for training episodes
  step   {case_id, run, cue}                                        answer the cue (run 'L' live, 'C' the circle control)
  twin   {case_id}                                                  the population given no cue at all
  lock   {decisions_sha256}                                         reveal policies and salts
Python 3.8 compatible; the engine uses the standard library only."""
import collections
import json
import os
import secrets
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib3 as G3  # noqa: E402
G = G3.G
sys.path.insert(0, G3.ENGINE)
from pilot_stop_screen import create_world  # noqa: E402


def commitment(case_id, policy, policy2, switch_at, salt):
    return G.sha_text("|".join([case_id, str(policy), str(policy2), str(switch_at), salt]))


def deliver(w, policy, y):
    """The cue, as the environment's act on the world."""
    if policy in ("attend", "complement"):
        z = y if policy == "attend" else 9 - y
        k = w.regime[z]
        accepted = min(G3.PULSE, 2.5 - w.field[z][k])
        w.field[z][k] += accepted
        w.external_nourishment += accepted
    elif policy == "avoid":
        k = w.regime[y]
        removed = min(G3.PULSE, w.field[y][k])
        w.field[y][k] -= removed
        w.external_depletion = getattr(w, "external_depletion", 0.0) + removed


def modal_harvest_zone(w, i0, prev):
    c = collections.Counter()
    for e in w.log[i0:]:
        if e["event"] == "field_harvest":
            c[e["zone"]] += e["intake"]
    if not c:
        return prev
    top = max(c.values())
    return min(z for z, v in c.items() if v >= top - 1e-12)


class Run(object):
    def __init__(self, seed):
        self.world = create_world(seed)
        self.world.advance(until_time=G3.WARM)
        self.prev = G3.INIT_ZONE
        self.t = 0
        self.zones = []

    def step(self, policy, y):
        w = self.world
        if y is not None:
            deliver(w, policy, y)
        i0 = len(w.log)
        w.advance(until_time=w.now + 1.0)
        self.prev = modal_harvest_zone(w, i0, self.prev)
        self.t += 1
        self.zones.append(self.prev)
        return self.prev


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
                config = {"steps": int(cmd["steps"]), "switch": bool(cmd["switch"])}
                order = [i % 4 for i in range(len(ids))]
                secrets.SystemRandom().shuffle(order)
                out = {}
                for cid, s in zip(ids, order):
                    policy, policy2, switch_at = G.STANCES[s], None, 0
                    if config["switch"]:
                        switch_at = 8 + secrets.randbelow(9)
                        others = [n for n in G.STANCES if n != policy]
                        policy2 = others[secrets.randbelow(3)]
                    salt = secrets.token_hex(16)
                    cases[cid] = {"policy": policy, "policy2": policy2, "switch_at": switch_at, "salt": salt, "seed_b": int(cmd["seeds"][cid]), "runs": {}}
                    out[cid] = commitment(cid, policy, policy2, switch_at, salt)
                result = {"ok": True, "commitments": out}
                if cmd.get("reveal"):
                    result["stances"] = {cid: [cases[cid]["policy"], cases[cid]["policy2"], cases[cid]["switch_at"]] for cid in ids}
            elif op == "step":
                assert not locked
                c = cases[cmd["case_id"]]
                run = c["runs"].get(cmd["run"])
                if run is None:
                    run = c["runs"][cmd["run"]] = Run(c["seed_b"])
                assert run.t < config["steps"]
                policy = c["policy2"] if (c["switch_at"] and run.t >= c["switch_at"]) else c["policy"]
                zone = run.step(policy, int(cmd["cue"]))
                result = {"ok": True, "zone": zone, "step": run.t}
            elif op == "twin":
                assert not locked
                c = cases[cmd["case_id"]]
                run = Run(c["seed_b"])
                zones = [run.step("indifferent", None) for _ in range(config["steps"])]
                result = {"ok": True, "zones": zones}
            elif op == "lock":
                assert not locked and cases
                assert all("L" in c["runs"] and c["runs"]["L"].t == config["steps"] for c in cases.values())
                digest = cmd["decisions_sha256"]
                assert isinstance(digest, str) and len(digest) == 64 and all(ch in "0123456789abcdef" for ch in digest)
                locked = True
                result = {"ok": True, "locked_decisions_sha256": digest, "reveals": {
                    cid: {"stance": c["policy"], "stance2": c["policy2"], "switch_at": c["switch_at"], "salt": c["salt"], "virtual": {},
                          "zones": {name: r.zones for name, r in c["runs"].items()}} for cid, c in cases.items()}}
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

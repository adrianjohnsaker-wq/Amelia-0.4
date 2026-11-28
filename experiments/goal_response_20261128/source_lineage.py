#!/usr/bin/env python3
"""The live lineage B, as a distinct operating-system process: a second 0.4 tensor Numogram with its own seed, noise and learning, holding a private stance
toward the interface's cue. The stance is drawn here, balanced across a block by the operating system's randomness, committed by hash before any cue, and
revealed only at the lock. Python 3.8 compatible. Protocol: one JSON object per line on stdin, one reply per line on stdout.

  plan   {cases, steps, reseat, switch, reveal}   draw stances (balanced), commit; reveal=true only for training episodes
  step   {case_id, run, cue}                      B answers the cue with its next zone (run 'L' live, 'C' the circle control)
  twin   {case_id}                                B's zones when it is given no cue at all (the monologue partner of the same B)
  lock   {decisions_sha256}                       after the decisions are sealed: reveal stances, salts and B's own next-zone distributions
"""
import json
import os
import random
import secrets
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402


def commitment(case_id, stance, stance2, switch_at, salt):
    return G.sha_text("|".join([case_id, str(stance), str(stance2), str(switch_at), salt]))


class Run(object):
    def __init__(self, numogram, seed, start):
        self.system = numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
        self.x = start
        self.t = 0
        self.rng = random.Random(seed ^ 0x5EED)
        self.virtual = []
        self.zones = []


def main():
    numogram = G.load_numogram()
    cases, locked, config = {}, False, {}
    for line in sys.stdin:
        try:
            cmd = json.loads(line)
            op = cmd["op"]
            if op == "plan":
                assert not locked and not cases
                ids = list(cmd["cases"])
                assert len(ids) == len(set(ids))
                config = {"steps": int(cmd["steps"]), "reseat": bool(cmd["reseat"]), "switch": bool(cmd["switch"])}
                order = [i % 4 for i in range(len(ids))]
                sysrand = secrets.SystemRandom()
                sysrand.shuffle(order)
                out = {}
                for cid, s in zip(ids, order):
                    stance, stance2, switch_at = G.STANCES[s], None, 0
                    if config["switch"]:
                        switch_at = 8 + secrets.randbelow(9)
                        others = [n for n in G.STANCES if n != stance]
                        stance2 = others[secrets.randbelow(3)]
                    salt = secrets.token_hex(16)
                    seed_b, start_b = int(cmd["seeds"][cid]), int(cmd["starts"][cid])
                    cases[cid] = {"stance": stance, "stance2": stance2, "switch_at": switch_at, "salt": salt, "seed_b": seed_b, "start_b": start_b, "runs": {}, "twin": None}
                    out[cid] = commitment(cid, stance, stance2, switch_at, salt)
                result = {"ok": True, "commitments": out}
                if cmd.get("reveal"):
                    result["stances"] = {cid: [cases[cid]["stance"], cases[cid]["stance2"], cases[cid]["switch_at"]] for cid in ids}
            elif op == "step":
                assert not locked
                c = cases[cmd["case_id"]]
                run = c["runs"].get(cmd["run"])
                if run is None:
                    run = c["runs"][cmd["run"]] = Run(numogram, c["seed_b"], c["start_b"])
                assert run.t < config["steps"]
                if config["reseat"] and run.x in G.WARP:
                    run.x = run.rng.choice(G.TIME_CIRCUIT)
                stance = c["stance2"] if (c["switch_at"] and run.t >= c["switch_at"]) else c["stance"]
                cue = int(cmd["cue"])
                assert 0 <= cue < G.ZONES
                ctx = G.field(G.cue_bias(stance, cue, G.KAPPA_B))
                p, fallback = run.system.predict_transitions(run.x, ctx)
                if fallback:      # a cue that would remove every exit is not sent
                    ctx = G.NEUTRAL
                    p, _ = run.system.predict_transitions(run.x, ctx)
                event = run.system.transition(run.x, ctx)
                run.virtual.append([round(float(v), 10) for v in p.tolist()])
                run.x = int(event["to"])
                run.t += 1
                run.zones.append(run.x)
                result = {"ok": True, "zone": run.x, "step": run.t}
            elif op == "twin":
                assert not locked
                c = cases[cmd["case_id"]]
                run = Run(numogram, c["seed_b"], c["start_b"])
                zones = []
                for _ in range(config["steps"]):
                    if config["reseat"] and run.x in G.WARP:
                        run.x = run.rng.choice(G.TIME_CIRCUIT)
                    event = run.system.transition(run.x, G.NEUTRAL)
                    run.x = int(event["to"])
                    zones.append(run.x)
                c["twin"] = zones
                result = {"ok": True, "zones": zones}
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

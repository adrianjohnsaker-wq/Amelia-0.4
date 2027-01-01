"""GEO-G5 outcome-shaped ground and costly wiring. See REGISTRATION.md.
    python3 experiments/geo_g5/run.py --calibrate   blank agents, unregistered seeds
    python3 experiments/geo_g5/run.py --smoke       mechanics only, unregistered seeds
    python3 experiments/geo_g5/run.py               registered run
"""
import importlib.util
import json
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g2", HERE.parent / "geo_g2" / "run.py")
g2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g2)
g1 = g2.g1

LINEAGES, WORLDS, BASE_SEED, BOOT_SEED, SHUFFLES = 240, 16, 4500000, 4509003, 4
DEV, HALF, START_ENERGY = 256, 128, 20.0
EASE, UPKEEP, THETA, CAP = 0.2, 0.05, 0.5, 0.9
GAIN = 3.0         # from --calibrate before registration
ARMS = ("own", "blank", "other", "shuffled", "random_rupture", "outcome_blind", "canonical")


class Ground(g1.Strata):
    """Each gate has s in (-1, 1): above zero scarred, below zero eased.
    A wound is (s list, [(source, target, credit), ...])."""

    def __init__(self, wound=None, gain=None, shaped=True, rupture=True,
                 random_seed=None, **kw):
        self.credit = {}
        super().__init__(**kw)
        self.gain, self.shaped, self.rupture = gain or GAIN, shaped, rupture
        self.rng = None if random_seed is None else random.Random(random_seed)
        if wound:
            scars, passages = wound
            for source, target, credit in passages:
                self.open(source, target, credit)
            self.scars = list(scars)
            self._apply()

    def _apply(self):
        for g, base, s in zip(self.gates, self.base, self.scars):
            g["resistance"] = base + max(0.0, CAP - base) * s if s >= 0 else base * (1.0 + s)

    def open(self, source, target, credit):
        gate = {"id": "rupture-%d-%d" % (source, target), "source": source,
                "target": target, "isOpen": True, **g2.MEAN}
        self.index[gate["id"]] = len(self.gates)
        self.gates.append(gate)
        self.base.append(g2.MEAN["resistance"])
        self.scars.append(0.0)
        self.credit[gate["id"]] = credit

    def close(self, gate_id):
        i = self.index[gate_id]
        del self.gates[i], self.base[i], self.scars[i], self.credit[gate_id]
        self.index = {str(g["id"]): j for j, g in enumerate(self.gates)}

    def passages(self):
        return [(int(g["source"]), int(g["target"]), self.credit[g["id"]])
                for g in self.gates if g["id"] in self.credit]

    def targets(self, source):
        return {int(g["target"]) for g in self.gates if int(g["source"]) == source}

    def step(self, food):
        out = super(g1.Strata, self).step(food)      # the frozen engine's step
        gate, source, ate = out["selected_gate_id"], out["from_zone"], out["to_zone"] == food
        if gate is not None:
            i = self.index[gate]
            s = self.scars[i]
            if ate and self.shaped:
                self.scars[i] = s - EASE * (1.0 + s)
            else:
                # a channel feeding at the break-even rate 1/gain stays neutral
                self.scars[i] = s + EASE / (self.gain - 1.0) * (1.0 - s)
        for gate_id in list(self.credit):
            if ate and gate_id == gate:
                self.credit[gate_id] = self.gain
            else:
                self.credit[gate_id] -= UPKEEP
                if self.credit[gate_id] <= 0:
                    self.close(gate_id)
        self._apply()
        if (self.rupture and gate in self.index and self.scars[self.index[gate]] >= THETA
                and source not in {p[0] for p in self.passages()}
                and food != source and food not in self.targets(source)):
            target = food
            if self.rng:
                target = self.rng.choice([z for z in range(10)
                                          if z != source and z not in self.targets(source)])
            self.open(source, int(target), self.gain)
        return out

    def wound(self):
        return list(self.scars), self.passages()


def shuffled(wound, seed, gain):
    scars, passages = wound
    rng, probe = random.Random(seed), Ground(gain=gain)
    scars = list(scars)
    rng.shuffle(scars)
    for source, _, credit in passages:
        free = [z for z in range(10) if z != source and z not in probe.targets(source)]
        probe.open(source, rng.choice(free), credit)
    return scars, probe.passages()


def niche(seed):
    return g1.transition_matrix(seed)


def food(matrix, sample_seed, steps):
    return g1.sample_markov_tape(matrix, sample_seed, steps)


def live(agent, world, gain):
    agent.current_zone, energy, lived, meals, wires = 1, START_ENERGY, 0, [0, 0], 0
    for t, where in enumerate(world):
        ate = agent.step(where)["to_zone"] == where
        open_now = len(agent.credit)
        energy += (gain if ate else 0.0) - 1.0 - UPKEEP * open_now
        lived, wires = t + 1, wires + open_now
        meals[t >= HALF] += ate
        if energy <= 0:
            break
    return lived, lived == len(world), meals[0], meals[1], wires / lived


def develop(seed, gain, **kw):
    agent = Ground(gain=gain, current_zone=seed % 10, **kw)
    for s in food(niche(seed * 17 + 11), seed * 31 + 7, DEV):
        agent.step(s)
    return agent


def test_world(seed, w):
    return (food(niche(seed * 17 + 11), seed * 100 + 2 * w, HALF)
            + food(niche(seed * 17 + 13), seed * 100 + 2 * w + 1, HALF))


def assay(job):
    seed, other_seed, gain, worlds = job
    wound = develop(seed, gain).wound()
    other = develop(other_seed, gain).wound()
    wild = develop(seed, gain, random_seed=seed).wound()
    blind = develop(seed, gain, shaped=False).wound()
    total = {a: [0.0] * 5 for a in ARMS}
    for w in range(worlds):
        world = test_world(seed, w)

        def record(arm, weight=1.0, **kw):
            result = live(Ground(gain=gain, current_zone=1, **kw), world, gain)
            for k, v in enumerate(result):
                total[arm][k] += weight * v / worlds

        record("own", wound=wound)
        record("blank")
        record("other", wound=other)
        for k in range(SHUFFLES):
            record("shuffled", 1 / SHUFFLES, wound=shuffled(wound, seed * 100 + k, gain))
        record("random_rupture", wound=wild, random_seed=seed * 100 + w)
        record("outcome_blind", wound=blind, shaped=False)
        record("canonical", shaped=False, rupture=False)
    return total


def blank_survival(gain):
    alive = total = 0
    for seed in range(995000, 995064):
        for w in range(4):
            alive += live(Ground(gain=gain, current_zone=1), test_world(seed, w), gain)[1]
            total += 1
    return alive / total


def main():
    if "--calibrate" in sys.argv:
        for tenth in range(20, 101):
            share = blank_survival(tenth / 10)
            if share >= 0.10:
                print("GAIN = %.1f (blank agents surviving: %.3f)" % (tenth / 10, share))
                return
        raise SystemExit("no gain on the grid reaches 10% blank survival")
    smoke = "--smoke" in sys.argv
    n, worlds, base = (6, 2, 996000) if smoke else (LINEAGES, WORLDS, BASE_SEED)
    seeds = [base + i for i in range(n)]
    order = g1.derangement(n, BOOT_SEED)
    with Pool() as pool:
        rows = pool.map(assay, [(s, seeds[order[i]], GAIN, worlds) for i, s in enumerate(seeds)])
    if smoke:
        assert len(rows) == n and all(0 < r["blank"][0] <= 2 * HALF for r in rows)
        probe = develop(996000, GAIN)
        assert min(probe.scars) < 0 < max(probe.scars)
        print("smoke: mechanics ran; gates both eased and scarred")
        return
    g1.BOOT_SEED = BOOT_SEED

    def column(arm, k):
        return [r[arm][k] for r in rows]

    names = ("steps_lived", "survived_all", "meals_familiar", "meals_shifted", "passages_open")
    mean = {a: {m: sum(column(a, k)) / n for k, m in enumerate(names)} for a in ARMS}
    tests = {}
    for b in ARMS[1:]:
        tests["own_minus_" + b] = {
            m: dict(zip(("mean", "lo", "hi"), g1.ci([x - y for x, y in zip(column("own", k), column(b, k))])))
            for k, m in enumerate(names)}
    t = {name: v["steps_lived"] for name, v in tests.items()}
    passed = (all(t["own_minus_" + b]["lo"] > 0 for b in ("blank", "shuffled", "other", "random_rupture"))
              and t["own_minus_blank"]["mean"] >= 0.10 * mean["blank"]["steps_lived"])
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {"pass": passed, "gain": GAIN, "mean": mean, "tests": tests}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

"""GEO-G4 stakes and a changing world. See REGISTRATION.md.
    python3 experiments/geo_g4/run.py --calibrate   blank agents, unregistered seeds
    python3 experiments/geo_g4/run.py --smoke       mechanics only, unregistered seeds
    python3 experiments/geo_g4/run.py               registered run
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

LINEAGES, WORLDS, BASE_SEED, BOOT_SEED, SHUFFLES = 240, 16, 4400000, 4409003, 4
DEV, HALF, START_ENERGY = 256, 128, 20.0
GAIN = 3.17        # blank break-even, from --calibrate before registration
ARMS = ("own", "blank", "other", "shuffled", "canonical", "random_rupture")


class RandomRupture(g2.Rupture):
    """Ruptures at the same moments, but toward a random zone, not the input."""

    def __init__(self, *a, rng_seed=0, **kw):
        self.rng, self.living = random.Random(rng_seed), False
        super().__init__(*a, **kw)

    def step(self, input_zone):
        self.living = True
        out = super().step(input_zone)
        self.living = False
        return out

    def open(self, source, target):
        if self.living:
            target = self.rng.choice([z for z in range(10)
                                      if z != source and z not in self.targets(source)])
        super().open(source, target)


def niche(seed):
    return g1.transition_matrix(seed)


def food(matrix, sample_seed, steps):
    return g1.sample_markov_tape(matrix, sample_seed, steps)


def live(agent, world, gain):
    """Steps survived and meals eaten in each half."""
    agent.current_zone, energy, lived, meals = 1, START_ENERGY, 0, [0, 0]
    for t, where in enumerate(world):
        ate = agent.step(where)["to_zone"] == where
        energy += (gain if ate else 0.0) - 1.0
        lived = t + 1
        meals[t >= HALF] += ate
        if energy <= 0:
            break
    return lived, meals


def develop(seed, cls=None, **kw):
    """A lineage grows up in its own niche. No energy limit while growing."""
    agent = (cls or g2.Rupture)(current_zone=seed % 10, **kw)
    for s in food(niche(seed * 17 + 11), seed * 31 + 7, DEV):
        agent.step(s)
    return agent


def assay(job):
    seed, other_seed, gain, worlds = job
    wound = develop(seed).wound()
    other = develop(other_seed).wound()
    wild = develop(seed, RandomRupture, rng_seed=seed).wound()
    home, away = niche(seed * 17 + 11), niche(seed * 17 + 13)
    total = {a: [0.0, 0.0, 0.0, 0.0] for a in ARMS}   # lived, survived, meals x2
    for w in range(worlds):
        world = (food(home, seed * 100 + 2 * w, HALF)
                 + food(away, seed * 100 + 2 * w + 1, HALF))

        def record(arm, agent, weight=1.0):
            lived, meals = live(agent, world, gain)
            for k, v in enumerate((lived, lived == 2 * HALF, *meals)):
                total[arm][k] += weight * v / worlds

        record("own", g2.Rupture(wound, current_zone=1))
        record("blank", g2.Rupture(current_zone=1))
        record("other", g2.Rupture(other, current_zone=1))
        for k in range(SHUFFLES):
            record("shuffled", g2.Rupture(g2.shuffled(wound, seed * 100 + k), current_zone=1), 1 / SHUFFLES)
        record("canonical", g2.Rupture(rupture=False, current_zone=1))
        record("random_rupture", RandomRupture(wild, rng_seed=seed * 100 + w, current_zone=1))
    return total


def blank_hit_rate():
    hits = steps = 0
    for seed in range(993000, 993064):
        agent = g2.Rupture(current_zone=1)
        for where in food(niche(seed * 17 + 11), seed * 100, 2 * HALF):
            hits += agent.step(where)["to_zone"] == where
            steps += 1
    return hits / steps


def main():
    if "--calibrate" in sys.argv:
        p = blank_hit_rate()
        print("blank hit rate %.4f -> GAIN = %.2f" % (p, 1 / p))
        return
    smoke = "--smoke" in sys.argv
    n, worlds, base = (6, 2, 994000) if smoke else (LINEAGES, WORLDS, BASE_SEED)
    seeds = [base + i for i in range(n)]
    order = g1.derangement(n, BOOT_SEED)
    with Pool() as pool:
        rows = pool.map(assay, [(s, seeds[order[i]], GAIN, worlds) for i, s in enumerate(seeds)])
    if smoke:
        assert len(rows) == n and all(0 < r["blank"][0] <= 2 * HALF for r in rows)
        print("smoke: mechanics ran on unregistered seeds")
        return
    g1.BOOT_SEED = BOOT_SEED

    def column(arm, k):
        return [r[arm][k] for r in rows]

    names = ("steps_lived", "survived_all", "meals_familiar", "meals_shifted")
    mean = {a: {m: sum(column(a, k)) / n for k, m in enumerate(names)} for a in ARMS}
    tests = {}
    for a, b in (("own", "blank"), ("own", "shuffled"), ("own", "other"),
                 ("own", "random_rupture"), ("own", "canonical"), ("blank", "canonical")):
        tests[a + "_minus_" + b] = {
            m: dict(zip(("mean", "lo", "hi"), g1.ci([x - y for x, y in zip(column(a, k), column(b, k))])))
            for k, m in enumerate(names)}
    t = {name: v["steps_lived"] for name, v in tests.items()}
    passed = (all(t["own_minus_" + b]["lo"] > 0 for b in ("blank", "shuffled", "other"))
              and t["own_minus_blank"]["mean"] >= 0.10 * mean["blank"]["steps_lived"])
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {"pass": passed, "gain": GAIN, "mean": mean, "tests": tests}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

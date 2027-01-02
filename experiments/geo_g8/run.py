"""GEO-G8: raised in one world, moved to another. See REGISTRATION.md.
    python3 experiments/geo_g8/run.py            registered run
    python3 experiments/geo_g8/run.py --smoke    mechanics only, unregistered seeds
"""
import copy
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g7", HERE.parent / "geo_g7" / "run.py")
g7 = importlib.util.module_from_spec(_spec)
sys.modules["geo_g7"] = g7
_spec.loader.exec_module(g7)
g5, g1 = g7.g5, g7.g1

LEVELS = {0.5: 2.9, 0.75: 2.4, 1.0: 2.0}       # pattern level: food value, as G7
LINEAGES, WORLDS, BASE_SEED, BOOT_SEED = 240, 16, 4900000, 4909003
STEPS, WINDOW, PART_EASE = 256, 32, 0.1
ENGINES = ("use_only", "outcome", "hybrid")
ARMS = ("own", "blank", "native")


class Hybrid(g5.Ground):
    """Every use wears the channel; a meal then eases part of it back."""

    def __init__(self, *a, **kw):
        kw["shaped"] = False
        super().__init__(*a, **kw)

    def step(self, food):
        out = super().step(food)
        gate = out["selected_gate_id"]
        if gate in self.index and out["to_zone"] == food:
            i = self.index[gate]
            self.scars[i] -= PART_EASE * (1.0 + self.scars[i])
            self._apply()
        return out


def make(engine, **kw):
    if engine == "hybrid":
        return Hybrid(gain=g7.MECH_GAIN, **kw)
    return g5.Ground(gain=g7.MECH_GAIN, shaped=engine == "outcome", **kw)


def raise_in(engine, matrix, sample_seed, start):
    agent = make(engine, current_zone=start)
    for s in g5.food(matrix, sample_seed, g5.DEV):
        agent.step(s)
    return agent


def live(agent, world, value):
    """Behaviour does not depend on energy, so one run gives both measures:
    steps lived from full energy, and meals per window had she not died."""
    agent.current_zone, energy, lived = 1, g5.START_ENERGY, None
    meals = [0] * (len(world) // WINDOW)
    for t, where in enumerate(world):
        ate = agent.step(where)["to_zone"] == where
        meals[t // WINDOW] += ate
        energy += (value if ate else 0.0) - 1.0 - g5.UPKEEP * len(agent.credit)
        if lived is None and energy <= 0:
            lived = t + 1
    return [lived or len(world)] + meals


def assay(job):
    seed, level, value, worlds = job
    g7.set_level(level)
    old, new = g5.niche(seed * 17 + 11), g5.niche(seed * 17 + 13)
    total = {}
    for engine in ENGINES:
        moved = raise_in(engine, old, seed * 31 + 7, seed % 10)
        native = raise_in(engine, new, seed * 31 + 8, seed % 10)
        arms = total[engine] = {a: [0.0] * (1 + STEPS // WINDOW) for a in ARMS}
        for w in range(worlds):
            world = g5.food(new, seed * 100 + w, STEPS)
            for arm, agent in (("own", copy.deepcopy(moved)), ("blank", make(engine, current_zone=1)),
                               ("native", copy.deepcopy(native))):
                for k, v in enumerate(live(agent, world, value)):
                    arms[arm][k] += v / worlds
    return total


def test(diffs):
    return dict(zip(("mean", "lo", "hi"), g1.ci(diffs)))


def main():
    smoke = "--smoke" in sys.argv
    with Pool() as pool:
        if smoke:
            rows = pool.map(assay, [(999500 + i, 1.0, 2.0, 2) for i in range(4)])
            assert all(0 < r[e][a][0] <= STEPS for r in rows for e in ENGINES for a in ARMS)
            print("smoke: mechanics ran on unregistered seeds")
            return
        g1.BOOT_SEED = BOOT_SEED
        seeds = [BASE_SEED + i for i in range(LINEAGES)]
        summary, raw = {}, {}
        for level, value in LEVELS.items():
            rows = raw[str(level)] = pool.map(assay, [(s, level, value, WORLDS) for s in seeds])
            entry = {}
            for e in ENGINES:
                def col(arm, k):
                    return [r[e][arm][k] for r in rows]

                def mean(arm, k):
                    return sum(col(arm, k)) / LINEAGES

                carry = test([a - b for a, b in zip(col("own", 0), col("blank", 0))])
                closed = test([(n1 - o1) - (n8 - o8) for n1, o1, n8, o8 in
                               zip(col("native", 1), col("own", 1), col("native", 8), col("own", 8))])
                entry[e] = {
                    "steps_lived": {a: mean(a, 0) for a in ARMS},
                    "meals_by_window": {a: [mean(a, k) for k in range(1, 9)] for a in ARMS},
                    "own_minus_blank_lived": carry,
                    "own_minus_blank_meals": test([sum(r[e]["own"][1:]) - sum(r[e]["blank"][1:]) for r in rows]),
                    "gap_to_native_closed": closed,
                    "old_wiring": "carries" if carry["lo"] > 0 else "burden" if carry["hi"] < 0 else "neither",
                    "rebuilds": closed["lo"] > 0,
                    "recovered": mean("own", 8) >= 0.9 * mean("native", 8),
                }
            for other in ("use_only", "outcome"):
                entry["hybrid_minus_%s_lived" % other] = test(
                    [r["hybrid"]["own"][0] - r[other]["own"][0] for r in rows])
            summary[str(level)] = entry
            print(level, json.dumps(entry), flush=True)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(raw, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

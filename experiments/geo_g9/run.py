"""GEO-G9: hunger-driven molt. See REGISTRATION.md.
    python3 experiments/geo_g9/run.py            registered run
    python3 experiments/geo_g9/run.py --smoke    mechanics only, unregistered seeds
"""
import copy
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g8", HERE.parent / "geo_g8" / "run.py")
g8 = importlib.util.module_from_spec(_spec)
sys.modules["geo_g8"] = g8
_spec.loader.exec_module(g8)
g7, g5, g1 = g8.g7, g8.g5, g8.g1

LEVELS = g8.LEVELS
LINEAGES, WORLDS, BASE_SEED, BOOT_SEED, STEPS = 240, 16, 5100000, 5109003, 256
HUNGRY, EXTRA_DECAY, MARGIN = 10.0, 0.2, 5.0
ARMS = ("molt", "plain", "always", "molt_blank", "plain_blank")


class Molting(g8.Hybrid):
    """mode 'need': shed unfed passages fast while hungry. 'always': shed fast
    regardless. 'off': the G8 hybrid."""

    mode, energy = "off", None

    def step(self, food):
        out = super().step(food)
        if self.mode == "always" or (self.mode == "need" and self.energy is not None
                                     and self.energy < HUNGRY):
            fed = out["selected_gate_id"] if out["to_zone"] == food else None
            for gate_id in list(self.credit):
                if gate_id != fed:
                    self.credit[gate_id] -= EXTRA_DECAY
                    if self.credit[gate_id] <= 0:
                        self.close(gate_id)
        return out


def live(agent, world, value, mode):
    agent.current_zone, agent.mode, energy = 1, mode, g5.START_ENERGY
    for t, where in enumerate(world):
        agent.energy = energy
        ate = agent.step(where)["to_zone"] == where
        energy += (value if ate else 0.0) - 1.0 - g5.UPKEEP * len(agent.credit)
        if energy <= 0:
            return t + 1
    return len(world)


def assay(job):
    seed, level, value, worlds = job
    g7.set_level(level)
    home, away = g5.niche(seed * 17 + 11), g5.niche(seed * 17 + 13)
    grown = Molting(gain=g7.MECH_GAIN, current_zone=seed % 10)
    for s in g5.food(home, seed * 31 + 7, g5.DEV):
        grown.step(s)
    total = {place: {a: 0.0 for a in ARMS} for place in ("home", "moved")}
    for w in range(worlds):
        for place, matrix in (("home", home), ("moved", away)):
            world = g5.food(matrix, seed * 100 + w + (50 if place == "home" else 0), STEPS)
            for arm, mode, born in (("molt", "need", grown), ("plain", "off", grown),
                                    ("always", "always", grown), ("molt_blank", "need", None),
                                    ("plain_blank", "off", None)):
                agent = copy.deepcopy(born) if born else Molting(gain=g7.MECH_GAIN, current_zone=1)
                total[place][arm] += live(agent, world, value, mode) / worlds
    return total


def test(diffs):
    return dict(zip(("mean", "lo", "hi"), g1.ci(diffs)))


def main():
    with Pool() as pool:
        if "--smoke" in sys.argv:
            rows = pool.map(assay, [(999700 + i, 1.0, 2.0, 2) for i in range(4)])
            assert all(0 < r[p][a] <= STEPS for r in rows for p in r for a in ARMS)
            print("smoke: mechanics ran on unregistered seeds")
            return
        g1.BOOT_SEED = BOOT_SEED
        seeds = [BASE_SEED + i for i in range(LINEAGES)]
        summary, raw = {}, {}
        for level, value in LEVELS.items():
            rows = raw[str(level)] = pool.map(assay, [(s, level, value, WORLDS) for s in seeds])
            entry = {"steps_lived": {p: {a: sum(r[p][a] for r in rows) / LINEAGES for a in ARMS}
                                     for p in ("home", "moved")}}
            entry["gap_narrowed"] = test([(r["moved"]["molt"] - r["moved"]["molt_blank"])
                                          - (r["moved"]["plain"] - r["moved"]["plain_blank"]) for r in rows])
            for place in ("home", "moved"):
                for other in ("plain", "always", "molt_blank"):
                    entry["%s_molt_minus_%s" % (place, other)] = test(
                        [r[place]["molt"] - r[place][other] for r in rows])
            entry["pass"] = (entry["gap_narrowed"]["lo"] > 0 and entry["moved_molt_minus_plain"]["lo"] > 0
                             and entry["home_molt_minus_plain"]["lo"] > -MARGIN)
            summary[str(level)] = entry
            print(level, json.dumps(entry), flush=True)
    summary["pass"] = all(v["pass"] for v in summary.values())
    print("OVERALL", summary["pass"])
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(raw, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

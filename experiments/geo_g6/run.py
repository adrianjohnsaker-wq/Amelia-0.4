"""GEO-G6: distinct worlds, a positive control, then G5 again. See REGISTRATION.md.
    python3 experiments/geo_g6/run.py --calibrate   blank agents, unregistered seeds
    python3 experiments/geo_g6/run.py --smoke       mechanics only, unregistered seeds
    python3 experiments/geo_g6/run.py               registered run (control, then G5 if it passes)
"""
import importlib.util
import json
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g5", HERE.parent / "geo_g5" / "run.py")
g5 = importlib.util.module_from_spec(_spec)
sys.modules["geo_g5"] = g5          # so its functions can be sent to worker processes
_spec.loader.exec_module(g5)
g1 = g5.g1

LINEAGES, WORLDS = 240, 16
CONTROL_SEED, CONTROL_BOOT = 4600000, 4609003
RERUN_SEED, RERUN_BOOT = 4700000, 4709003
HAND_S, MIN_STEPS = -0.9, 20.0
GAIN = 2.0         # from --calibrate before registration


def route(seed):
    """The world's three favoured zones, in the order food visits them."""
    return random.Random(seed).sample(range(10), 3)


def niche(seed):
    favoured = route(seed)
    matrix = []
    for zone in range(10):
        row = [0.01] * 10
        if zone in favoured:
            row[favoured[(favoured.index(zone) + 1) % 3]] += 0.9
        else:
            for f in favoured:
                row[f] += 0.3
        matrix.append(row)
    return matrix


g5.niche = niche       # the only change to G5


class Wired(g5.Ground):
    """Wired by hand for one world. No learning: nothing eases, scars, opens or closes."""

    def __init__(self, favoured, gain):
        super().__init__(gain=gain, shaped=False, rupture=False, current_zone=1)
        for i, source in enumerate(favoured):
            target = favoured[(i + 1) % 3]
            if target not in self.targets(source):
                self.open(source, target, float("inf"))
            for g, gate in enumerate(self.gates):
                if int(gate["source"]) == source and int(gate["target"]) == target:
                    self.scars[g] = HAND_S
        outside = random.Random(sum(f * 10 ** i for i, f in enumerate(favoured)))
        for source in range(10):
            if source not in favoured and not self.targets(source) & set(favoured):
                self.open(source, outside.choice(favoured), float("inf"))
        self._apply()
        self.fixed = list(self.scars)

    def step(self, food):
        out = super().step(food)
        self.scars = list(self.fixed)
        self._apply()
        return out


def control(job):
    seed, other_seed, gain, worlds = job
    mine, theirs = route(seed * 17 + 11), route(other_seed * 17 + 11)
    total = {"own_hand": [0.0] * 5, "other_hand": [0.0] * 5, "blank": [0.0] * 5}
    for w in range(worlds):
        # home world only: the control asks whether fitting THIS world can pay
        world = g5.food(niche(seed * 17 + 11), seed * 100 + w, 2 * g5.HALF)
        for arm, agent in (("own_hand", Wired(mine, gain)), ("other_hand", Wired(theirs, gain)),
                           ("blank", g5.Ground(gain=gain, current_zone=1))):
            for k, v in enumerate(g5.live(agent, world, gain)):
                total[arm][k] += v / worlds
    return total


def run_control(seeds, worlds):
    order = g1.derangement(len(seeds), CONTROL_BOOT)
    with Pool() as pool:
        return pool.map(control, [(s, seeds[order[i]], GAIN, worlds) for i, s in enumerate(seeds)])


def main():
    if "--calibrate" in sys.argv:
        g5.main()          # G5's own rule, now in the new worlds
        return
    if "--smoke" in sys.argv:
        rows = run_control([997000 + i for i in range(6)], 2)
        assert len(rows) == 6 and all(0 < r["blank"][0] <= 256 for r in rows)
        g5.GAIN = GAIN
        g5.main()
        return
    rows = run_control([CONTROL_SEED + i for i in range(LINEAGES)], WORLDS)
    g1.BOOT_SEED = CONTROL_BOOT
    n = len(rows)
    mean = {a: sum(r[a][0] for r in rows) / n for a in rows[0]}
    test = dict(zip(("mean", "lo", "hi"),
                    g1.ci([r["own_hand"][0] - r["other_hand"][0] for r in rows])))
    passed = test["lo"] > 0 and test["mean"] >= MIN_STEPS
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "control.json").write_text(json.dumps(
        {"pass": passed, "gain": GAIN, "steps_lived": mean, "own_minus_other": test}, indent=1) + "\n")
    print("POSITIVE CONTROL", "PASS" if passed else "FAIL", json.dumps({"steps_lived": mean, "own_minus_other": test}))
    if not passed:
        print("G5 rerun not executed, as registered.")
        return
    g5.GAIN, g5.BASE_SEED, g5.BOOT_SEED, g5.HERE = GAIN, RERUN_SEED, RERUN_BOOT, HERE
    print("G5 RERUN")
    g5.main()


if __name__ == "__main__":
    main()

"""GEO-G7: use-only against outcome-shaped ground across pattern strengths.
    python3 experiments/geo_g7/run.py --calibrate   blank agents, unregistered seeds
    python3 experiments/geo_g7/run.py --smoke       mechanics only, unregistered seeds
    python3 experiments/geo_g7/run.py               registered run
See REGISTRATION.md.
"""
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g6", HERE.parent / "geo_g6" / "run.py")
g6 = importlib.util.module_from_spec(_spec)
sys.modules["geo_g6"] = g6
_spec.loader.exec_module(g6)
g5, g1 = g6.g5, g6.g1

LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)
LINEAGES, WORLDS, BASE_SEED, BOOT_SEED, SHUFFLES = 240, 16, 4800000, 4809003, 2
MECH_GAIN, MIN_STEPS = 2.0, 10.0      # MECH_GAIN: scar rate and passage credit, as G6
VALUES = (3.4, 3.2, 2.9, 2.4, 2.0)      # from --calibrate before registration
ENGINES = {"use_only": False, "outcome": True}
ARMS = ("own", "other", "random_rupture", "blank", "shuffled")


def set_level(level):
    """level 0: food is uniform noise. level 1: the G6 world."""
    g5.niche = lambda seed: [[(1 - level) * 0.1 + level * p for p in row] for row in g6.niche(seed)]


def assay(job):
    seed, other_seed, level, value, worlds = job
    set_level(level)
    total = {}
    for name, shaped in ENGINES.items():
        wound = g5.develop(seed, MECH_GAIN, shaped=shaped).wound()
        other = g5.develop(other_seed, MECH_GAIN, shaped=shaped).wound()
        wild = g5.develop(seed, MECH_GAIN, shaped=shaped, random_seed=seed).wound()
        arms = total[name] = {a: [0.0] * 5 for a in ARMS}
        for w in range(worlds):
            world = g5.test_world(seed, w)

            def record(arm, weight=1.0, **kw):
                agent = g5.Ground(gain=MECH_GAIN, shaped=shaped, current_zone=1, **kw)
                for k, v in enumerate(g5.live(agent, world, value)):
                    arms[arm][k] += weight * v / worlds

            record("own", wound=wound)
            record("other", wound=other)
            record("random_rupture", wound=wild, random_seed=seed * 100 + w)
            record("blank")
            for k in range(SHUFFLES):
                record("shuffled", 1 / SHUFFLES, wound=g5.shuffled(wound, seed * 100 + k, MECH_GAIN))
    return total


def blank_survival(value):
    alive = total = 0
    for seed in range(998000, 998064):
        for w in range(4):
            agent = g5.Ground(gain=MECH_GAIN, shaped=False, current_zone=1)
            alive += g5.live(agent, g5.test_world(seed, w), value)[1]
            total += 1
    return alive / total


def run_level(level, value, seeds, worlds, pool):
    order = g1.derangement(len(seeds), BOOT_SEED)
    return pool.map(assay, [(s, seeds[order[i]], level, value, worlds) for i, s in enumerate(seeds)])


def test(xs, ys):
    return dict(zip(("mean", "lo", "hi"), g1.ci([x - y for x, y in zip(xs, ys)])))


def main():
    if "--calibrate" in sys.argv:
        for level in LEVELS:
            set_level(level)
            for tenth in range(11, 201):
                share = blank_survival(tenth / 10)
                if share >= 0.10:
                    print("level %.2f: value %.1f (blank survival %.3f)" % (level, tenth / 10, share))
                    break
            else:
                raise SystemExit("grid exhausted at level %s" % level)
        return
    smoke = "--smoke" in sys.argv
    with Pool() as pool:
        if smoke:
            rows = run_level(1.0, VALUES[-1], [999000 + i for i in range(4)], 2, pool)
            assert all(0 < r[e]["own"][0] <= 256 for r in rows for e in ENGINES)
            print("smoke: mechanics ran on unregistered seeds")
            return
        seeds = [BASE_SEED + i for i in range(LINEAGES)]
        g1.BOOT_SEED = BOOT_SEED
        summary, raw = {}, {}
        for level, value in zip(LEVELS, VALUES):
            rows = raw[str(level)] = run_level(level, value, seeds, WORLDS, pool)

            def column(engine, arm, k=0):
                return [r[engine][arm][k] for r in rows]

            entry = {"food_value": value}
            for e in ENGINES:
                t = {b: test(column(e, "own"), column(e, b)) for b in ARMS[1:]}
                entry[e] = {
                    "steps_lived": {a: sum(column(e, a)) / LINEAGES for a in ARMS},
                    "survived_all": {a: sum(column(e, a, 1)) / LINEAGES for a in ARMS},
                    "passages_open": {a: sum(column(e, a, 4)) / LINEAGES for a in ARMS},
                    "own_minus": t,
                    "history_pays": all(t[b]["lo"] > 0 and t[b]["mean"] >= MIN_STEPS
                                        for b in ("other", "random_rupture")),
                }
            entry["use_only_minus_outcome_own"] = test(column("use_only", "own"), column("outcome", "own"))
            summary[str(level)] = entry
            print(level, json.dumps(entry), flush=True)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(raw, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

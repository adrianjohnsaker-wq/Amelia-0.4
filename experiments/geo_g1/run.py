"""GEO-G1 strata assay. See REGISTRATION.md.
    python3 experiments/geo_g1/run.py            registered run
    python3 experiments/geo_g1/run.py --smoke    mechanics only, unregistered seeds
"""
import importlib.util
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
for p in (HERE.parents[1], HERE.parent / "p316"):
    sys.path.insert(0, str(p))
from DynamicNumogram import DynamicNumogramProcess

_spec = importlib.util.spec_from_file_location("p317_run", HERE.parent / "p317" / "run.py")
p317 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p317)
sample_markov_tape, transition_matrix = p317.sample_markov_tape, p317.transition_matrix

ETA, CAP = 0.05, 0.9
DEV, PROBE, LINEAGES, SHUFFLES = 256, 64, 240, 8
BASE_SEED, BOOT_SEED, DRAWS = 4100000, 4109003, 10000


class Strata(DynamicNumogramProcess):
    def __init__(self, scars=None, **kw):
        super().__init__(**kw)
        self.base = [float(g["resistance"]) for g in self.gates]
        self.index = {str(g["id"]): i for i, g in enumerate(self.gates)}
        assert len(self.index) == len(self.gates)
        self.scars = list(scars) if scars else [0.0] * len(self.gates)
        self._apply()

    def _apply(self):
        for g, base, s in zip(self.gates, self.base, self.scars):
            g["resistance"] = base + max(0.0, CAP - base) * s

    def step(self, input_zone):
        out = super().step(input_zone)
        if out["selected_gate_id"] is not None:
            i = self.index[out["selected_gate_id"]]
            self.scars[i] += ETA * (1.0 - self.scars[i])
            self._apply()
        return out


def path(process, tape):
    process.current_zone = 1
    return [process.step(s)["to_zone"] for s in tape]


def agree(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)


def derangement(n, seed):
    rng, order = random.Random(seed), list(range(n))
    while any(i == j for i, j in enumerate(order)):
        rng.shuffle(order)
    return order


def permuted(values, seed):
    out = list(values)
    random.Random(seed).shuffle(out)
    return out


def memory_host(strain, hysteresis):
    p = DynamicNumogramProcess(current_zone=1)
    p.memory.zone_strain_history = list(strain)
    p.memory.hysteresis_tension = hysteresis
    return p


def ci(diffs):
    rng, n = random.Random(BOOT_SEED), len(diffs)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(DRAWS))
    return sum(diffs) / n, means[int(0.025 * DRAWS)], means[int(0.975 * DRAWS) - 1]


def run(seeds, probe):
    donors, donor_paths, plain = [], [], []
    for seed in seeds:
        tape = sample_markov_tape(transition_matrix(seed * 17 + 11), seed * 31 + 7, DEV)
        d, m = Strata(current_zone=seed % 10), DynamicNumogramProcess(current_zone=seed % 10)
        for s in tape:
            d.step(s)
            m.step(s)
        donors.append(list(d.scars))
        donor_paths.append(path(d, probe))
        strain, hyst = list(m.memory.zone_strain_history), m.memory.hysteresis_tension
        plain.append((strain, hyst, path(m, probe)))

    blank = path(Strata(current_zone=1), probe)
    other = derangement(len(seeds), BOOT_SEED)
    rows, own_paths = [], []
    for i, seed in enumerate(seeds):
        scars, donor = donors[i], donor_paths[i]
        own = path(Strata(scars, current_zone=1), probe)
        own_paths.append(tuple(own))
        strain, hyst, mdonor = plain[i]
        rows.append({
            "seed": seed,
            "own": agree(own, donor),
            "shuffled": sum(agree(path(Strata(permuted(scars, seed * 100 + k), current_zone=1), probe), donor)
                            for k in range(SHUFFLES)) / SHUFFLES,
            "other": agree(path(Strata(donors[other[i]], current_zone=1), probe), donor),
            "blank": agree(blank, donor),
            "mem_own": agree(path(memory_host(strain, hyst), probe), mdonor),
            "mem_shuffled": sum(agree(path(memory_host(permuted(strain, seed * 100 + k), hyst), probe), mdonor)
                                for k in range(SHUFFLES)) / SHUFFLES,
            "warp": sum(z in (3, 6) for z in donor) / len(donor),
        })
    gates = DynamicNumogramProcess().gates
    inner = [i for i, g in enumerate(gates)
             if int(g["source"]) == int(g["target"]) or {int(g["source"]), int(g["target"])} == {3, 6}]
    share = sum(sum(s[i] for i in inner) for s in donors) / sum(map(sum, donors))
    return rows, len(set(own_paths)), share


def main():
    smoke = "--smoke" in sys.argv
    seeds = range(990000, 990004) if smoke else range(BASE_SEED, BASE_SEED + LINEAGES)
    probe = sample_markov_tape(transition_matrix(4109001), 4109002, PROBE)
    rows, distinct, share = run(list(seeds), probe)
    if smoke:
        print("smoke: mechanics ran on", len(rows), "unregistered lineages")
        return
    mean = {k: sum(r[k] for r in rows) / len(rows) for k in rows[0] if k != "seed"}
    tests = {name: dict(zip(("mean", "lo", "hi"), ci([r[a] - r[b] for r in rows])))
             for name, a, b in (("own_minus_shuffled", "own", "shuffled"),
                                ("own_minus_other", "own", "other"),
                                ("memory_own_minus_shuffled", "mem_own", "mem_shuffled"))}
    passed = (tests["own_minus_shuffled"]["lo"] > 0 and tests["own_minus_other"]["lo"] > 0
              and tests["own_minus_shuffled"]["mean"] >= 0.05)
    summary = {"pass": passed, "mean_fidelity": mean, "tests": tests,
               "distinct_own_paths": distinct, "lineages": len(rows),
               "inner_gate_scar_share": share}
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps(rows) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

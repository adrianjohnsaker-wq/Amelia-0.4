"""GEO-G3 replication. See REGISTRATION.md.
    python3 experiments/geo_g3/run.py            registered run
    python3 experiments/geo_g3/run.py --smoke    mechanics only, unregistered seeds
"""
import copy
import importlib.util
import json
import random
import sys
from multiprocessing import Pool
from operator import mul
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g2", HERE.parent / "geo_g2" / "run.py")
g2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g2)
g1 = g2.g1

LINEAGES, PROBES, BASE_SEED, BOOT_SEED, DRAWS = 240, 32, 4300000, 4309003, 10000


def tape(matrix_seed, sample_seed, steps):
    return g1.sample_markov_tape(g1.transition_matrix(matrix_seed), sample_seed, steps)


def develop(seed):
    dev = tape(seed * 17 + 11, seed * 31 + 7, g2.DEV)
    donors = {"rupture": g2.Rupture(rupture=True, current_zone=seed % 10),
              "canonical": g2.Rupture(rupture=False, current_zone=seed % 10),
              "memory": g1.DynamicNumogramProcess(current_zone=seed % 10)}
    for process in donors.values():
        for s in dev:
            process.step(s)
    return donors


def assay(job):
    seed, other_seed, probes = job
    donors = develop(seed)
    other = develop(other_seed)
    cells = []
    for probe in probes:
        cell = {}
        for arm, rupture in (("rupture", True), ("canonical", False)):
            def host(wound=None):
                return g1.path(g2.Rupture(wound, rupture=rupture, current_zone=1), probe)
            wound = donors[arm].wound()
            donor = g1.path(copy.deepcopy(donors[arm]), probe)
            cell[arm] = {
                "own": g1.agree(host(wound), donor),
                "shuffled": sum(g1.agree(host(g2.shuffled(wound, seed * 100 + k)), donor)
                                for k in range(g2.SHUFFLES)) / g2.SHUFFLES,
                "other": g1.agree(host(other[arm].wound()), donor),
                "blank": g1.agree(host(), donor),
                "passages_only": g1.agree(host(([0.0] * len(wound[0]), wound[1])), donor),
            }
        memory = donors["memory"].memory
        strain, hyst = list(memory.zone_strain_history), memory.hysteresis_tension
        donor = g1.path(copy.deepcopy(donors["memory"]), probe)
        cell["memory"] = {
            "own": g1.agree(g1.path(g1.memory_host(strain, hyst), probe), donor),
            "shuffled": sum(g1.agree(g1.path(g1.memory_host(
                g1.permuted(strain, seed * 100 + k), hyst), probe), donor)
                for k in range(g2.SHUFFLES)) / g2.SHUFFLES,
        }
        cells.append(cell)
    return cells


def two_way(matrix):
    """Mean and 95% interval of matrix[lineage][probe], resampling both axes."""
    rng = random.Random(BOOT_SEED)
    n, m = len(matrix), len(matrix[0])
    means = []
    for _ in range(DRAWS):
        weights = [0] * m
        for p in rng.choices(range(m), k=m):
            weights[p] += 1
        per_lineage = [sum(map(mul, row, weights)) for row in matrix]
        means.append(sum(rng.choices(per_lineage, k=n)) / (n * m))
    means.sort()
    return {"mean": sum(map(sum, matrix)) / (n * m),
            "lo": means[int(0.025 * DRAWS)], "hi": means[int(0.975 * DRAWS) - 1]}


def main():
    smoke = "--smoke" in sys.argv
    n, m, base = (6, 2, 992000) if smoke else (LINEAGES, PROBES, BASE_SEED)
    seeds = [base + i for i in range(n)]
    probes = [tape(4310000 + 2 * p, 4310001 + 2 * p, g2.PROBE) for p in range(m)]
    if smoke:
        probes = [tape(7000 + p, 8000 + p, g2.PROBE) for p in range(m)]
    order = g1.derangement(n, BOOT_SEED)
    with Pool() as pool:
        grid = pool.map(assay, [(s, seeds[order[i]], probes) for i, s in enumerate(seeds)])
    if smoke:
        assert len(grid) == n and len(grid[0]) == m
        print("smoke: mechanics ran on unregistered seeds")
        return

    def diff(arm, a, b):
        return [[c[arm][a] - c[arm][b] for c in row] for row in grid]

    summary = {}
    for arm in ("rupture", "canonical", "memory"):
        keys = grid[0][0][arm]
        entry = {"mean_fidelity": {k: sum(c[arm][k] for row in grid for c in row) / (n * m) for k in keys}}
        for b in keys:
            if b == "own":
                continue
            d = diff(arm, "own", b)
            per_probe = [sum(row[p] for row in d) / n for p in range(m)]
            entry["own_minus_" + b] = dict(two_way(d), probe_min=min(per_probe), probe_max=max(per_probe),
                                           probes_above_zero=sum(x > 0 for x in per_probe),
                                           probes_at_least_005=sum(x >= 0.05 for x in per_probe))
        summary[arm] = entry
    r = summary["rupture"]
    summary["pass"] = (r["own_minus_shuffled"]["lo"] > 0 and r["own_minus_other"]["lo"] > 0
                       and r["own_minus_shuffled"]["mean"] >= 0.05)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "cells.json").write_text(json.dumps(grid, separators=(",", ":")) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

"""GEO-G2 strata with rupture. See REGISTRATION.md.
    python3 experiments/geo_g2/run.py            registered run
    python3 experiments/geo_g2/run.py --smoke    mechanics only, unregistered seeds
"""
import importlib.util
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("geo_g1", HERE.parent / "geo_g1" / "run.py")
g1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g1)

THETA, SHUFFLES = 0.5, 8
DEV, PROBE, LINEAGES = 256, 64, 240
BASE_SEED, BOOT_SEED = 4200000, 4209003
CANON = g1.DynamicNumogramProcess().gates
MEAN = {k: sum(float(g[k]) for g in CANON) / len(CANON)
        for k in ("flux", "permeability", "resistance")}


class Rupture(g1.Strata):
    """A wound is (scar list, [(source, target), ...]); passages follow the 29 gates."""

    def __init__(self, wound=None, rupture=True, **kw):
        super().__init__(**kw)
        self.rupture, self.passages = rupture, []
        if wound:
            scars, passages = wound
            for source, target in passages:
                self.open(source, target)
            self.scars = list(scars)
            self._apply()

    def open(self, source, target):
        gate = {"id": "rupture-%d-%d" % (source, target), "source": source,
                "target": target, "isOpen": True, **MEAN}
        self.index[gate["id"]] = len(self.gates)
        self.gates.append(gate)
        self.base.append(MEAN["resistance"])
        self.scars.append(0.0)
        self.passages.append((source, target))

    def targets(self, source):
        return {int(g["target"]) for g in self.gates if int(g["source"]) == source}

    def step(self, input_zone):
        out = super().step(input_zone)
        gate, source = out["selected_gate_id"], out["from_zone"]
        if (self.rupture and gate is not None and input_zone is not None
                and self.scars[self.index[gate]] >= THETA
                and source not in {s for s, _ in self.passages}
                and input_zone != source and input_zone not in self.targets(source)):
            self.open(source, int(input_zone))
        return out

    def wound(self):
        return list(self.scars), list(self.passages)


def shuffled(wound, seed):
    scars, passages = wound
    rng, probe = random.Random(seed), Rupture()
    scars = list(scars)
    rng.shuffle(scars)
    for source, _ in passages:
        free = [z for z in range(10) if z != source and z not in probe.targets(source)]
        probe.open(source, rng.choice(free))
    return scars, probe.passages


def run(seeds, probe, rupture):
    def host(wound=None):
        return g1.path(Rupture(wound, rupture=rupture, current_zone=1), probe)

    wounds, donor_paths = [], []
    for seed in seeds:
        tape = g1.sample_markov_tape(g1.transition_matrix(seed * 17 + 11), seed * 31 + 7, DEV)
        donor = Rupture(rupture=rupture, current_zone=seed % 10)
        for s in tape:
            donor.step(s)
        wounds.append(donor.wound())
        donor_paths.append(g1.path(donor, probe))

    blank = host()
    other = g1.derangement(len(seeds), BOOT_SEED)
    rows, own_paths = [], set()
    for i, seed in enumerate(seeds):
        donor, own = donor_paths[i], host(wounds[i])
        own_paths.add(tuple(own))
        rows.append({
            "seed": seed,
            "own": g1.agree(own, donor),
            "shuffled": sum(g1.agree(host(shuffled(wounds[i], seed * 100 + k)), donor)
                            for k in range(SHUFFLES)) / SHUFFLES,
            "other": g1.agree(host(wounds[other[i]]), donor),
            "blank": g1.agree(blank, donor),
            "passages_only": g1.agree(host(([0.0] * len(wounds[i][0]), wounds[i][1])), donor),
            "ruptures": len(wounds[i][1]),
            "warp": sum(z in (3, 6) for z in donor) / len(donor),
        })
    return rows, len(own_paths), len({tuple(sorted(w[1])) for w in wounds})


def summarise(rows, distinct_paths, distinct_wirings):
    g1.BOOT_SEED = BOOT_SEED
    mean = {k: sum(r[k] for r in rows) / len(rows) for k in rows[0] if k != "seed"}
    tests = {"own_minus_" + b: dict(zip(("mean", "lo", "hi"), g1.ci([r["own"] - r[b] for r in rows])))
             for b in ("shuffled", "other", "blank")}
    return {"mean": mean, "tests": tests, "distinct_own_paths": distinct_paths,
            "distinct_passage_sets": distinct_wirings}


def main():
    smoke = "--smoke" in sys.argv
    seeds = list(range(991000, 991008) if smoke else range(BASE_SEED, BASE_SEED + LINEAGES))
    probe = g1.sample_markov_tape(g1.transition_matrix(4209001), 4209002, PROBE)
    main_arm, canon_arm = run(seeds, probe, True), run(seeds, probe, False)
    if smoke:
        assert any(r["ruptures"] for r in main_arm[0])
        assert not any(r["ruptures"] for r in canon_arm[0])
        print("smoke: ruptures occur only in the rupture arm")
        return
    summary = {"rupture": summarise(*main_arm), "canonical": summarise(*canon_arm)}
    t = summary["rupture"]["tests"]
    summary["pass"] = (t["own_minus_shuffled"]["lo"] > 0 and t["own_minus_other"]["lo"] > 0
                       and t["own_minus_shuffled"]["mean"] >= 0.05)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "lineages.json").write_text(json.dumps({"rupture": main_arm[0], "canonical": canon_arm[0]}) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

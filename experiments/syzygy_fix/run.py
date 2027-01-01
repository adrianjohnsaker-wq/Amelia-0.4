"""Compact engine before and after the nine-sum syzygy fix.  Stdlib only:
    python3 experiments/syzygy_fix/run.py
"""
import json
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BEFORE_COMMIT = "a68eb25"          # last commit with pairs 1-6, 2-8, 3-7
NAME = "numogram_engine_compact_core.py"
TWINS = [(z, 9 - z) for z in range(10)]
SEEDS, TICKS, BURN = 200, 2000, 50


def load(source, label):
    module = types.ModuleType(label)
    exec(compile(source, label, "exec"), module.__dict__)
    return module


engines = {
    "before": load(subprocess.check_output(
        ["git", "-C", str(ROOT), "show", BEFORE_COMMIT + ":" + NAME], text=True), "before"),
    "after": load((ROOT / NAME).read_text(), "after"),
}


def exact(module):
    """Transition matrix and stationary distribution with no text input."""
    engine = module.NumogramEngine(seed=0)
    matrix = [engine._transition_probs(i) for i in range(10)]
    pi = [0.1] * 10
    for _ in range(2000):
        pi = [sum(pi[i] * matrix[i][j] for i in range(10)) for j in range(10)]
    return matrix, pi


def sampled(module, text=None):
    """Drive the public tick() and count visits and twin-to-twin steps."""
    visits, twins = [0] * 10, 0
    for seed in range(SEEDS):
        engine = module.NumogramEngine(seed=seed)
        for t in range(BURN + TICKS):
            here = engine.zone
            there = engine.tick(text=text)["zone"]
            if t >= BURN:
                visits[there] += 1
                twins += here + there == 9
    n = SEEDS * TICKS
    return [v / n for v in visits], twins / n


result = {}
for label, module in engines.items():
    linked = sorted((i, j) for i, row in enumerate(module.NumogramEngine()._build_syzygy_matrix())
                    for j, v in enumerate(row) if v >= 1.0)
    matrix, pi = exact(module)
    visits, twin_rate = sampled(module)
    result[label] = {
        "linked_pairs": sorted({(min(p), max(p)) for p in linked}),
        "all_nine_sum": linked == sorted(TWINS),
        "p_twin_by_zone": [matrix[z][9 - z] for z in range(10)],
        "exact_twin_rate": sum(pi[z] * matrix[z][9 - z] for z in range(10)),
        "exact_stationary": pi,
        "sampled_twin_rate": twin_rate,
        "sampled_visits": visits,
        "text_void_twin_rate": sampled(module, "void silence abyss")[1],
        "text_void_visits": sampled(module, "void silence abyss")[0],
    }

(Path(__file__).parent / "results.json").write_text(json.dumps(result, indent=1) + "\n")

assert not result["before"]["all_nine_sum"] and result["after"]["all_nine_sum"]
for label, r in result.items():
    assert max(abs(a - b) for a, b in zip(r["exact_stationary"], r["sampled_visits"])) < 0.005
    print(label, "pairs", r["linked_pairs"])

fmt = "  %-34s %8s %8s"
print("\n" + fmt % ("measure", "before", "after"))
for title, key in (("twin steps, exact", "exact_twin_rate"),
                   ("twin steps, sampled", "sampled_twin_rate"),
                   ("twin steps, sampled, 'void' text", "text_void_twin_rate")):
    print(fmt % (title, *("%.4f" % result[k][key] for k in ("before", "after"))))
for title, key in (("P(z -> 9-z), zone %d", "p_twin_by_zone"),
                   ("long-run share, zone %d", "exact_stationary"),
                   ("share with 'void' text, zone %d", "text_void_visits")):
    print()
    for z in range(10):
        print(fmt % (title % z, *("%.4f" % result[k][key][z] for k in ("before", "after"))))
print("\nchance level for a twin step if uniform: 0.1000")

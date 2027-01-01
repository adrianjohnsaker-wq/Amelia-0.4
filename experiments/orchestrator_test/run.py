"""Both orchestrators, old and fixed compact engine.  Stdlib only:
    python3 experiments/orchestrator_test/run.py

Part 1 runs them as shipped.  Part 2 supplies, from this harness only, what they
lack: engine initialisation, a stand-in symbolic memory, and probe modules.
"""
import importlib
import json
import math
import random
import subprocess
import sys
import tempfile
import types
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ENGINE = "numogram_engine_compact_core"
BEFORE_COMMIT = "a68eb25"
SEEDS, TURNS = 200, 200
TEXTS = [
    "Tell me about the tower and the pain in my lower back",
    "The stairwell keeps returning in a cycle",
    "What does the void want from desire",
    "Reflect on the mirror of your own becoming",
    "We weave an assemblage across the threshold",
    "Nothing much happened today",
]

print("## 1. As shipped")
for label, code in (
        ("module_affinity", "import module_affinity_orchestrator as m; print(m.process('{\"text\": \"void\"}'))"),
        ("response", "import response_orchestrator")):
    p = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, capture_output=True, text=True)
    print("  %-16s %s" % (label, (p.stdout or p.stderr).strip().splitlines()[-1]))


def source(which):
    if which == "after":
        return (ROOT / (ENGINE + ".py")).read_text()
    return subprocess.check_output(
        ["git", "-C", str(ROOT), "show", "%s:%s.py" % (BEFORE_COMMIT, ENGINE)], text=True)


def install(which):
    """Make `which` engine the one the orchestrators import; log every tick."""
    engine = types.ModuleType(ENGINE)
    exec(compile(source(which), which, "exec"), engine.__dict__)
    engine.log, real = [], engine.tick

    def tick(*a, **k):
        here = engine._engine.zone
        out = real(*a, **k)
        engine.log.append((here, engine._engine.zone))
        return out

    engine.tick = tick
    sys.modules[ENGINE] = engine
    for name in ("module_affinity_orchestrator", "response_orchestrator"):
        sys.modules.pop(name, None)
    return engine


class StandInMemory:
    def retrieve_symbolic_memories(self, symbols, context, limit):
        return {"memories": []}          # orchestrator then uses the input words

    def record_symbolic_experience(self, **_):
        pass


sys.modules["symbolic_memory_evolution"] = types.SimpleNamespace(
    SymbolicMemoryEvolutionModule=StandInMemory)

probe_dir = Path(tempfile.mkdtemp())
KEYS = ["dream", "poetic", "meta", "decision", "desire", "noise",
        "reflection", "myth", "becoming", "recursive", "numogram"]
for key in KEYS:
    (probe_dir / ("probe_%s.py" % key)).write_text(
        "def module_entry(p):\n    return {'output': None, 'metrics': {}}\n")
sys.path.insert(0, str(probe_dir))


def rates(log):
    n = len(log)
    return {"twin": sum(a + b == 9 for a, b in log) / n,
            "stay": sum(a == b for a, b in log) / n,
            "shares": [sum(b == z for _, b in log) / n for z in range(10)]}


def run_response(which, seed):
    engine = install(which)
    mod = importlib.import_module("response_orchestrator")
    orch = mod.ResponseOrchestrator()
    engine.init(seed)                     # the orchestrator seeds from the clock
    random.seed(seed)
    ok, zones, temps = 0, [], []
    for t in range(TURNS):
        r = orch.process_request({"user_text": TEXTS[t % len(TEXTS)],
                                  "base_response": "The grid holds. The spine reports the load."})
        if r["status"] == "success":
            ok += 1
            zones.append(r["debug"]["profile"]["zone"])
            temps.append(r["debug"]["control"]["temperature"])
    out = rates(engine.log)
    out.update(success=ok / TURNS, temperature=sum(temps) / len(temps),
               reply_twin=sum(a + b == 9 for a, b in zip(zones, zones[1:])) / (len(zones) - 1))
    return out


def run_affinity(which, seed):
    engine = install(which)
    mod = importlib.import_module("module_affinity_orchestrator")
    engine.init(seed)                     # missing from the orchestrator
    orch = mod.ModuleAffinityOrchestrator(mod.ModuleRegistry(str(probe_dir)), seed=seed)
    ok = matched = matchable = picked = 0
    for t in range(TURNS):
        r = orch.orchestrate_tick({"text": TEXTS[t % len(TEXTS)]})
        if r["status"] != "success":
            continue
        ok += all(x["ok"] for x in r["execution"]) and len(r["selected_modules"]) == 5
        tags = set(mod.ZONE_TAGS[r["zone"]])
        for name in orch.registry.list_all():
            if tags & set(orch.registry.get(name).tags):
                matchable += 1
                matched += name in r["selected_modules"]
    out = rates(engine.log)
    out.update(success=ok / TURNS, match_pick=matched / matchable, chance=5 / len(KEYS))
    return out


def mean_ci(xs):
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return m, 1.96 * sd / math.sqrt(len(xs))


results = {}
print("\n## 2. Harness-supported, %d seeds x %d turns" % (SEEDS, TURNS))
for title, run, keys in (
        ("response_orchestrator", run_response,
         ["success", "twin", "reply_twin", "stay", "temperature"]),
        ("module_affinity_orchestrator", run_affinity,
         ["success", "twin", "stay", "match_pick", "chance"])):
    got = {w: [run(w, s) for s in range(SEEDS)] for w in ("before", "after")}
    print("\n%s\n  %-22s %8s %8s   %s" % (title, "measure", "before", "after", "after - before (95% CI)"))
    summary = {}
    for k in keys:
        b, a = [r[k] for r in got["before"]], [r[k] for r in got["after"]]
        d, ci = mean_ci([y - x for x, y in zip(b, a)])
        print("  %-22s %8.4f %8.4f   %+.4f +/- %.4f" % (k, mean_ci(b)[0], mean_ci(a)[0], d, ci))
        summary[k] = {"before": mean_ci(b)[0], "after": mean_ci(a)[0], "diff": d, "ci95": ci}
    shift = [mean_ci([r["shares"][z] for r in got["after"]])[0]
             - mean_ci([r["shares"][z] for r in got["before"]])[0] for z in range(10)]
    print("  largest zone-share shift: %.4f" % max(map(abs, shift)))
    summary["zone_share_shift"] = shift
    results[title] = summary

(Path(__file__).parent / "results.json").write_text(json.dumps(results, indent=1) + "\n")

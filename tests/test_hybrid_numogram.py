"""python3 tests/test_hybrid_numogram.py  (stdlib only)"""
import ast
import importlib.util
import json
import random
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "experiments" / "p316")]
import AmeliaHybridNumogram as app

spec = importlib.util.spec_from_file_location("geo_g8", ROOT / "experiments" / "geo_g8" / "run.py")
g8 = importlib.util.module_from_spec(spec)
sys.modules["geo_g8"] = g8
spec.loader.exec_module(g8)


def test_matches_the_tested_engine():
    opened = 0
    for seed in range(40):
        rng = random.Random(seed)
        favoured = rng.sample(range(10), 3)
        mine, theirs = app.HybridNumogram(seed % 10), g8.Hybrid(gain=2.0, current_zone=seed % 10)
        for t in range(600):
            sensed = favoured[t % 3] if rng.random() < 0.8 else rng.randrange(10)
            a, b = mine.step(sensed), theirs.step(sensed)
            assert (a["from_zone"], a["to_zone"], a["selected_gate_id"]) == (
                b["from_zone"], b["to_zone"], b["selected_gate_id"]), (seed, t)
        assert [round(g["scar"], 9) for g in mine.gates] == [round(s, 9) for s in theirs.scars]
        opened += len(mine.passages())
    assert opened, "no passage ever opened, so ruptures went untested"


def test_restart_changes_nothing():
    rng = random.Random(1)
    tape = [rng.choice([None, 2, 5, 7]) for _ in range(400)]
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        def run(folder, restart_every):
            trail = []
            app.initialize_system(folder)
            for t, sensed in enumerate(tape):
                if restart_every and t % restart_every == 0:
                    assert json.loads(app.initialize_system(folder))["status"] != "error"
                reply = json.loads(app.transition(json.dumps({"sensed_zone": sensed})))
                assert reply["status"] == "transitioned", reply
                trail.append((reply["event"]["to"], reply["system"]["passages"]))
            return trail
        assert run(a, 0) == run(b, 37)


def test_nothing_sensed_leaves_ground_unchanged():
    process = app.HybridNumogram()
    for _ in range(100):
        process.step(None)
    assert all(g["scar"] == 0 for g in process.gates) and not process.passages()


def test_damaged_save_is_not_overwritten():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "hybrid_numogram.json"
        path.write_text("{broken")
        assert json.loads(app.initialize_system(folder))["status"] == "error"
        assert path.read_text() == "{broken"


def test_sensor():
    assert app.sense("The mirror reflects the void") == 7
    assert app.sense("I will execute the plan") is None


def test_parses_as_python_38():        # the app's Chaquopy version
    for path in (ROOT / "AmeliaHybridNumogram.py", ROOT / "experiments/p316/DynamicNumogram.py",
                 ROOT / "FullNumogram.py"):
        ast.parse(path.read_text(), feature_version=(3, 8))


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("PASS", name)

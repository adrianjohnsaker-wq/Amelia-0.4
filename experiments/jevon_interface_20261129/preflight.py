"""Engineering checks only; these do not count as study sessions."""
import hashlib
import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT), str(HERE / "third_party/jevon")]
from run import Worker, eligible_actions, MazeModel, receiver_step, EncounterProcess
from envs import maze
from jevon_adapter import JevonSource, load_runner


class Preflight(unittest.TestCase):
    def test_pinned_jevon_source_files(self):
        root = HERE / "third_party/jevon"
        manifest = json.loads((root / "SOURCE_MANIFEST.json").read_text())
        self.assertEqual(manifest["revision"], "97f78c9afc6fc949f5714d5ede85c6c66bf911ff")
        self.assertEqual(len(manifest["files"]), 15)
        for item in manifest["files"]:
            actual = hashlib.sha256((root / item["path"]).read_bytes()).hexdigest()
            self.assertEqual(actual, item["packaged_sha256"], item["path"])

    def test_pinned_p316_source(self):
        path = ROOT / "experiments/p316/DynamicNumogram.py"
        data = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        self.assertEqual(blob, "b7fbf5ff1492c83271bd278aa5c79a8fd896f28c")

    def test_source_requires_lock_before_reveal_or_final(self):
        worker = Worker()
        try:
            public = worker.request({"op": "init", "case_id": "preflight", "maze_seed": 800000017})
            self.assertNotIn("goal_index", public)
            self.assertNotIn("salt", public)
            with self.assertRaises(RuntimeError):
                worker.request({"op": "reveal"})
            model = MazeModel(public["rows"], public["candidates"])
            actions = eligible_actions(model, tuple(public["start"]))
            self.assertGreaterEqual(len(actions), 2)
            with self.assertRaises(RuntimeError):
                worker.request({"op": "final", "action": actions[0], "alternative": actions[1]})
            worker.request({"op": "lock", "sha256": "a" * 64})
            result = worker.request({"op": "final", "action": actions[0], "alternative": actions[1]})
            self.assertEqual(result["primary"]["status"], "model_choice")
            self.assertEqual(result["alternative"]["status"], "model_choice")
            self.assertNotIn("probabilities", result["primary"])
            private = worker.request({"op": "reveal"})["private"]
            canonical = json.dumps(private, sort_keys=True, separators=(",", ":"), allow_nan=False)
            self.assertEqual(hashlib.sha256(canonical.encode()).hexdigest(), public["commitment"])
        finally:
            worker.close()

    def test_real_source_responds_differently_on_two_branches(self):
        runner = load_runner(HERE / "third_party/jevon/runs/jevon-final")
        state = maze.generate_maze(size=11, topology="loops", seed=7)
        state.position = (1, 1)
        self.assertEqual(state.goal, (3, 1))
        source = JevonSource(runner, state)
        east = source.clone().intervene("east")["public"]
        south = source.clone().intervene("south")["public"]
        self.assertEqual((east["response"], south["response"]), ("west", "south"))

    def test_encounters_use_distinct_source_fields(self):
        a = EncounterProcess(current_zone=1)
        b = EncounterProcess(current_zone=1)
        x = receiver_step(a, "Intervention north. Source response west.", "aq_mesh", "x", 0)
        y = receiver_step(b, "Intervention north. Source response south.", "aq_mesh", "y", 0)
        self.assertTrue(x["transition"]["decisions"][0]["applied"])
        self.assertNotEqual(x["transition"]["decisions"][0]["attentionVector"],
                            y["transition"]["decisions"][0]["attentionVector"])
        self.assertEqual(a.step_count, 1)
        self.assertEqual(len(a.memory.events), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

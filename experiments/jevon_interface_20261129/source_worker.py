"""Separately running Jevon source. The goal is not sent before reveal."""
import hashlib
import json
import random
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "third_party" / "jevon"))
from envs import maze
from jevon_adapter import JevonSource, load_runner


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def send(obj):
    print(canonical(obj), flush=True)


def public_board(seed):
    state = maze.generate_maze(size=15, topology="loops", seed=seed)
    cells = sorted((r, c) for r in range(state.size) for c in range(state.size) if state.free((r, c)))
    center = (state.size // 2, state.size // 2)
    starts = sorted(cells, key=lambda p: (abs(p[0] - center[0]) + abs(p[1] - center[1]), p))
    for start in starts:
        trial = state.clone()
        trial.position = start
        eligible = []
        for action in trial.legal_actions():
            child = trial.clone()
            child.step(action)
            if len(child.legal_actions()) >= 2:
                eligible.append(action)
        if len(eligible) < 2:
            continue
        distance = maze.bfs_distances(state.size, state.walls, start)
        far = [p for p in cells if 16 <= distance[p] < maze.UNREACHABLE]
        if len(far) < 8:
            continue
        # Public geometry only: choose candidate goals that imply at least two
        # distinct optimal responses after the first eligible intervention.
        first = trial.clone()
        first.step(eligible[0])
        neighbours = {}
        for action in first.legal_actions():
            child = first.clone()
            child.step(action)
            neighbours[action] = maze.bfs_distances(state.size, state.walls, child.position)
        groups = {}
        for goal in far:
            best = min(neighbours, key=lambda action: (neighbours[action][goal], action))
            groups.setdefault(best, []).append(goal)
        groups = sorted((values for values in groups.values() if len(values) >= 4), key=len, reverse=True)
        if len(groups) >= 2:
            chooser = random.Random(seed ^ 0x6A09E667)
            goals = sorted(chooser.sample(groups[0], 4) + chooser.sample(groups[1], 4))
            return state, start, goals
    raise ValueError("no public start with eight sufficiently distant candidate goals")


def main():
    runner = load_runner(HERE / "third_party/jevon/runs/jevon-final")
    source = None
    private = None
    final_lock = None
    final_done = False
    send({"ok": True, "ready": True})
    for line in sys.stdin:
        try:
            req = json.loads(line)
            op = req["op"]
            if op == "init":
                case_id, seed = req["case_id"], int(req["maze_seed"])
                state, start, candidates = public_board(seed)
                goal_index = secrets.randbelow(8)
                salt = secrets.token_hex(32)
                state.position = start
                state.goal = candidates[goal_index]
                state.visited = {start}
                private = {"case_id": case_id, "goal_index": goal_index, "salt": salt}
                commitment = hashlib.sha256(canonical(private).encode()).hexdigest()
                source = JevonSource(runner, state)
                final_lock, final_done = None, False
                board = source.public_board()
                send({"ok": True, "case_id": case_id, "commitment": commitment,
                      "rows": board["rows"], "start": board["position"],
                      "candidates": {"G%d" % i: list(g) for i, g in enumerate(candidates)}})
            elif op == "step":
                if source is None or final_lock is not None:
                    raise ValueError("source is not accepting observation steps")
                result = source.intervene(req["action"])
                send({"ok": True, "public": result["public"]})
            elif op == "lock":
                if source is None or final_lock is not None:
                    raise ValueError("source not ready to accept a lock")
                lock = req["sha256"]
                if not isinstance(lock, str) or len(lock) != 64 or any(c not in "0123456789abcdef" for c in lock):
                    raise ValueError("invalid prediction lock")
                final_lock = lock
                send({"ok": True, "lock_received": final_lock})
            elif op == "final":
                if not final_lock or final_done:
                    raise ValueError("the final response requires one prior lock")
                if req["action"] == req["alternative"]:
                    raise ValueError("the paired interventions must differ")
                alternate = source.clone().intervene(req["alternative"])
                actual = source.intervene(req["action"])
                final_done = True
                send({"ok": True, "lock_sha256": final_lock,
                      "primary": actual["public"], "alternative": alternate["public"]})
            elif op == "reveal":
                if not final_done:
                    raise ValueError("cannot reveal before the locked source responses")
                send({"ok": True, "private": private})
                source, private, final_lock, final_done = None, None, None, False
            elif op == "abandon":
                source, private, final_lock, final_done = None, None, None, False
                send({"ok": True})
            elif op == "quit":
                send({"ok": True})
                return
            else:
                raise ValueError("unknown operation")
        except Exception as exc:
            send({"ok": False, "error": type(exc).__name__ + ": " + str(exc)})


if __name__ == "__main__":
    main()

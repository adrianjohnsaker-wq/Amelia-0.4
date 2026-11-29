"""Amelia 0.4 research-port / Jevon reciprocal prediction series.

This is a GitHub research run, not the live tablet. Source goals remain in a
separate process until all forecasts have been flushed and the response sent.
"""
import argparse
import collections
import copy
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / "experiments/pandemonium")]
from adapter import EncounterProcess
from encoding import encode
from maze_readout import MazeModel
import pandemonium

ACTIONS = ("north", "east", "south", "west")
ARMS = ("amelia_numogram", "matched_linguistic", "history_maze", "intervention_only")
INITIAL_ZONES = (1, 2, 4, 5, 7, 8)
BETAS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        self.file = open(path, "a", encoding="utf-8")
        self.prev = "0" * 64
        self.seq = 0

    def add(self, kind, case, data):
        self.seq += 1
        event = {"seq": self.seq, "kind": kind, "case_id": case, "time_ns": time.time_ns(),
                 "previous": self.prev, "data": data}
        self.prev = sha(event)
        self.file.write(canonical({**event, "hash": self.prev}) + "\n")
        self.file.flush()
        os.fsync(self.file.fileno())
        return self.prev

    def close(self):
        self.file.close()


class Worker:
    def __init__(self):
        self.p = subprocess.Popen([sys.executable, str(HERE / "source_worker.py")],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=None,
                                  text=True, bufsize=1)
        ready = self.p.stdout.readline()
        if not ready or not json.loads(ready).get("ready"):
            raise RuntimeError("Jevon worker did not start")

    def request(self, payload):
        self.p.stdin.write(canonical(payload) + "\n")
        self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError("Jevon worker terminated")
        result = json.loads(line)
        if not result.get("ok"):
            raise RuntimeError(result.get("error", "source error"))
        return result

    def close(self):
        try:
            self.request({"op": "quit"})
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()
            self.p.wait()
        finally:
            if self.p.stdin:
                self.p.stdin.close()
            if self.p.stdout:
                self.p.stdout.close()


def eligible_actions(model, position):
    return [a for a in model.legal_actions(position)
            if len(model.legal_actions(model.move(position, a))) >= 2]


def choose_actions(model, position, process, require_alternative=False):
    eligible = eligible_actions(model, position)
    if not eligible or (require_alternative and len(eligible) < 2):
        raise ValueError("not enough public eligible interventions")
    # An explicitly experimental action transducer, not a historical CCRU rule.
    index = int(process.current_zone) % len(eligible)
    return eligible[index], (eligible[(index + 1) % len(eligible)] if len(eligible) > 1 else None), eligible


def receiver_step(process, text, arm, case, turn):
    e = encode(text)
    pole = e["mesh_span"]
    lemur = pandemonium.lemur(pole[0], pole[1])
    if lemur["serial"] != e["mesh_serial"]:
        raise RuntimeError("Mesh serial does not match the Pandemonium catalogue")
    event = {"eventId": "%s-%s-%d" % (case, arm, turn),
             "sourceDigest": hashlib.sha256(text.encode()).hexdigest(),
             "attentionVector": e["arms"][arm]}
    zone = e["aq"]["zone"] if arm in ("aq_mesh", "aq") else e["linguistic"]["zone"]
    result = process.step(input_zone=zone, encounter=event)
    return {"transition": result, "event_id": event["eventId"], "mesh_serial": e["mesh_serial"],
            "mesh_name": lemur["name"], "mesh_span": pole,
            "linguistic_attention": e["linguistic"]["attention"]}


def arm_vectors(process, active, history, linguistic):
    # Both arms have exactly 60 scalar features; they share history/geometry.
    hot = [float(i == process.current_zone) for i in range(10)]
    deformation = list(process.deformation_tensor)
    bias = list(process.memory.read_memory_bias().bias_vector)
    visits = [v / 7.0 for v in process.zone_visit_counts]
    origins = [s["transition"]["from_zone"] / 9.0 for s in active]
    destinations = [s["transition"]["to_zone"] / 9.0 for s in active]
    meshes = [s["mesh_serial"] / 44.0 for s in active]
    admitted = sum(any(d["eventId"] == s["event_id"] and d["applied"] and d["disposition"] == "ATTEND"
                       for d in s["transition"]["decisions"]) for s in active) / 6.0
    a = hot + deformation + bias + visits + origins + destinations + meshes + [admitted, process.step_count / 6.0]
    words = []
    for h in history:
        words += [float(h["intervention"] == x) for x in ACTIONS]
        words += [float(h["response"] == x) for x in ACTIONS]
    att = [sum(e["linguistic_attention"][z] for e in linguistic) / 6 for z in range(10)]
    first, last = history[0]["before"], history[-1]["after"]
    l = words + att + [(last[0] - first[0]) / 15.0, (last[1] - first[1]) / 15.0]
    if len(a) != 60 or len(l) != 60:
        raise RuntimeError("matched feature dimensions differ")
    return a, l


def score_delta(first, second):
    a = {g["target"]: g["score"] for g in first["gate_scores"]}
    b = {g["target"]: g["score"] for g in second["gate_scores"]}
    if set(a) != set(b):
        raise ValueError("matched pre-state has different candidate gates")
    return max((abs(a[k] - b[k]) for k in a), default=0.0)


def process_state(process):
    state = {k: v for k, v in vars(process).items() if k not in ("memory", "governor")}
    state["memory"] = vars(process.memory)
    state["governor"] = vars(process.governor)
    return state


def geometry(case, beta, action):
    model = MazeModel(case["rows"], case["candidates"])
    history = [{"intervention": h["intervention"], "response": h["response"]} for h in case["history"]]
    return model.forecast(case["start"], history, action, beta=beta, arm_weight=0)


def response_dist(case, goal_p, action, beta):
    model = MazeModel(case["rows"], case["candidates"])
    position = tuple(case["history"][-1]["after"])
    after = model.move(position, action)
    result = {x: 0.0 for x in ACTIONS}
    result["stop"] = 0.0
    for goal, prob in goal_p.items():
        if after == model.candidates[goal]:
            result["stop"] += prob
        else:
            for move, v in model.action_probabilities(after, goal, beta).items():
                result[move] += prob * v
    return result


def features(case, arm, goal, beta, history_p):
    position = case["history"][-1]["after"]
    r, c = case["candidates"][goal]
    dr, dc = (r - position[0]) / 15.0, (c - position[1]) / 15.0
    model = MazeModel(case["rows"], case["candidates"])
    dist = model.distances[goal][tuple(position)] / 225.0
    common = [math.log(max(history_p[goal], 1e-12)), dr, dc, dist]
    vector = case["num_features"] if arm == "amelia_numogram" else case["ling_features"]
    return common + vector + [x * dr for x in vector] + [x * dc for x in vector]


def fit(calibration):
    scores = []
    for beta in BETAS:
        loss = 0.0
        for case in calibration:
            model = MazeModel(case["rows"], case["candidates"])
            goal = case["truth_goal"]
            for h in case["history"]:
                p = model.action_probabilities(tuple(h["after_intervention"]), goal, beta)
                loss -= math.log(max(p[h["response"]], 1e-12))
        scores.append((loss, beta))
    beta = min(scores)[1]
    result = {"beta": beta, "beta_candidates": list(BETAS), "calibration_history_logloss": scores,
              "feature_count": 184, "classifier": "standardised L2 logistic regression, C=0.3",
              "arms": {}}
    for arm in ("amelia_numogram", "matched_linguistic"):
        xs, ys = [], []
        for case in calibration:
            hp = geometry(case, beta, case["action"])["goal_probabilities"]
            for goal in sorted(case["candidates"]):
                xs.append(features(case, arm, goal, beta, hp))
                ys.append(int(goal == case["truth_goal"]))
        scaler = StandardScaler().fit(xs)
        clf = LogisticRegression(C=0.3, max_iter=2000, random_state=0).fit(scaler.transform(xs), ys)
        result["arms"][arm] = {"mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(),
                               "coef": clf.coef_[0].tolist(), "intercept": float(clf.intercept_[0])}
    return result


def arm_goal_probs(case, arm, fit_result, history_p):
    params = fit_result["arms"][arm]
    names = sorted(case["candidates"])
    x = np.asarray([features(case, arm, goal, fit_result["beta"], history_p) for goal in names])
    z = (x - np.asarray(params["mean"])) / np.asarray(params["scale"])
    raw = expit(z @ np.asarray(params["coef"]) + params["intercept"]) + 1e-12
    raw /= raw.sum()
    return {k: float(v) for k, v in zip(names, raw)}


def forecasts(case, fitted):
    beta = fitted["beta"]
    hist = geometry(case, beta, case["action"])["goal_probabilities"]
    n = len(hist)
    goals = {"history_maze": hist, "intervention_only": {k: 1.0 / n for k in hist}}
    for arm in ("amelia_numogram", "matched_linguistic"):
        goals[arm] = arm_goal_probs(case, arm, fitted, hist)
    result = {}
    for arm in ARMS:
        gp = goals[arm]
        choice = min(gp, key=lambda k: (-gp[k], k))
        result[arm] = {"goal_probabilities": gp,
                       "response_probabilities": response_dist(case, gp, case["action"], beta),
                       "alternative_response_probabilities": response_dist(case, gp, case["alternative"], beta),
                       "interpretation": "The pattern is most consistent with candidate %s at %s (%.3f); based on six observed interventions and responses." %
                                         (choice, case["candidates"][choice], gp[choice])}
    return result


def attempt(worker, journal, phase, index, fitted):
    case_id = "%s-%05d" % (phase, index)
    maze_seed = (810000000 if phase == "calibration" else 820000000) + index
    journal.add("attempt", case_id, {"phase": phase, "maze_seed": maze_seed})
    try:
        init = worker.request({"op": "init", "case_id": case_id, "maze_seed": maze_seed})
        case = {"case_id": case_id, "phase": phase, "maze_seed": maze_seed,
                "commitment": init["commitment"], "rows": init["rows"], "start": init["start"],
                "candidates": init["candidates"], "history": []}
        journal.add("source_commitment", case_id, {k: case[k] for k in ("commitment", "rows", "start", "candidates")})
        model = MazeModel(case["rows"], case["candidates"])
        start_zone = INITIAL_ZONES[index % len(INITIAL_ZONES)]
        active = EncounterProcess(current_zone=start_zone)
        shadow = EncounterProcess(current_zone=start_zone)
        state_a, state_l = process_state(active), process_state(shadow)
        if sha(state_a) != sha(state_l):
            raise ValueError("initial active and linguistic shadow states differ")
        journal.add("matched_initial_state", case_id, {"active_sha256": sha(state_a),
                    "shadow_sha256": sha(state_l), "state": state_a})
        traces_a, traces_l, local_controls, position = [], [], [], tuple(case["start"])
        for turn in range(6):
            action_zone = active.current_zone
            intervention, _, legal = choose_actions(model, position, active)
            before = list(position)
            reply = worker.request({"op": "step", "action": intervention})["public"]
            if reply["status"] != "model_choice":
                raise ValueError("source ended or had no model choice")
            if tuple(reply["position_before"]) != position:
                raise ValueError("source position disagrees with public history")
            after_push = model.move(position, intervention)
            if tuple(reply["position_after_intervention"]) != after_push:
                raise ValueError("source did not apply the intervention")
            position = model.move(after_push, reply["response"])
            if tuple(reply["position_after_response"]) != position:
                raise ValueError("source did not apply its reported response")
            text = "Intervention %s. Source response %s." % (intervention, reply["response"])
            neutral = copy.deepcopy(active).step(input_zone=None, encounter=None)
            aq_only = receiver_step(copy.deepcopy(active), text, "aq", case_id, turn)["transition"]
            a = receiver_step(active, text, "aq_mesh", case_id, turn)
            l = receiver_step(shadow, text, "linguistic", case_id, turn)
            local = {"neutral_destination": neutral["to_zone"], "aq_only_destination": aq_only["to_zone"],
                     "active_destination": a["transition"]["to_zone"],
                     "max_gate_score_delta_vs_neutral": score_delta(a["transition"], neutral),
                     "max_gate_score_delta_vs_aq_only": score_delta(a["transition"], aq_only)}
            item = {"intervention": intervention, "response": reply["response"], "before": before,
                    "after_intervention": list(after_push), "after": list(position),
                    "source_public_reply": reply, "eligible": legal, "input_text": text,
                    "action_origin_zone": action_zone}
            case["history"].append(item)
            traces_a.append(a)
            traces_l.append(l)
            local_controls.append(local)
            journal.add("interaction", case_id, {"turn": turn, "history": item,
                        "active": a, "linguistic_shadow": l, "local_counterfactual": local})
        if not all(any(d["eventId"] == x["event_id"] and d["disposition"] == "ATTEND" and d["applied"]
                       for d in x["transition"]["decisions"]) for x in traces_a):
            raise ValueError("an active encounter was not admitted")
        action, alt, eligible = choose_actions(model, position, active, require_alternative=True)
        case.update({"action": action, "alternative": alt, "eligible": eligible,
                     "num_features": arm_vectors(active, traces_a, case["history"], traces_l)[0],
                     "ling_features": arm_vectors(active, traces_a, case["history"], traces_l)[1],
                     "receiver_start_zone": start_zone, "receiver_final_zone": active.current_zone,
                     "local_controls": local_controls,
                     "active_path": [[x["transition"]["from_zone"], x["transition"]["to_zone"]] for x in traces_a],
                     "mesh_names": [x["mesh_name"] for x in traces_a]})
        # Pre-outcome public-geometry screen: avoid cases where the next response
        # is almost determined even without observing the source's history.
        # This fixes the evaluation population to nontrivial choice points.
        uniform = {k: 1.0 / len(case["candidates"]) for k in case["candidates"]}
        ceiling = max(response_dist(case, uniform, action, beta=4.0).values())
        screen = {"uniform_goal_max_response_probability": ceiling, "fixed_beta": 4.0,
                  "maximum": 0.9, "eligible": ceiling <= 0.9}
        journal.add("eligibility_screen", case_id, screen)
        if not screen["eligible"]:
            raise ValueError("public-geometry response ceiling screen")
        if fitted:
            prediction = forecasts(case, fitted)
        else:
            prediction = {"calibration_only": "source goal and response are released only after this lock"}
        lock_payload = {"case_id": case_id, "phase": phase, "action": action, "alternative": alt,
                        "action_origin_zone": active.current_zone, "action_rule": "zone modulo eligible interventions",
                        "history_sha256": sha(case["history"]), "forecasts": prediction}
        lock_sha = sha(lock_payload)
        journal.add("prediction_lock", case_id, {"sha256": lock_sha, "payload": lock_payload})
        worker.request({"op": "lock", "sha256": lock_sha})
        journal.add("source_request_intent", case_id, {"lock_sha256": lock_sha, "action": action, "alternative": alt})
        source = worker.request({"op": "final", "action": action, "alternative": alt})
        journal.add("source_responses", case_id, source)
        reveal = worker.request({"op": "reveal"})["private"]
        journal.add("source_reveal", case_id, {"reveal": reveal})
        if sha(reveal) != case["commitment"] or reveal["case_id"] != case_id:
            raise RuntimeError("source commitment mismatch")
        goal = "G%d" % int(reveal["goal_index"])
        case.update({"forecasts": prediction, "truth_goal": goal, "reveal": reveal,
                     "truth_response": source["primary"]["response"],
                     "alt_response": source["alternative"]["response"], "source_outcome": source})
        if source["primary"]["status"] != "model_choice" or source["alternative"]["status"] != "model_choice":
            raise ValueError("a final branch was terminal or had no model choice")
        # Deliver the primary fresh response through the same headless process.
        text = "Intervention %s. Source response %s." % (action, case["truth_response"])
        final_receiver = receiver_step(active, text, "aq_mesh", case_id, 6)
        case["final_receiver"] = final_receiver
        journal.add("outcome_and_reveal", case_id, {"reveal": reveal, "truth_goal": goal,
                    "truth_response": case["truth_response"], "alt_response": case["alt_response"],
                    "final_receiver": final_receiver})
        return case
    except Exception as exc:
        journal.add("incomplete", case_id, {"reason": type(exc).__name__ + ": " + str(exc)})
        try:
            worker.request({"op": "abandon"})
        except Exception:
            raise RuntimeError("source worker unavailable") from exc
        return None


def choose(p):
    return min(p, key=lambda k: (-p[k], k))


def wilson(successes, n):
    z = 1.959963984540054
    p = successes / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, mid - radius), min(1.0, mid + radius)]


def analyse(cases):
    n = len(cases)
    out = {"n": n, "arms": {}, "paired_comparison": None,
           "realised_goal_counts": dict(collections.Counter(c["truth_goal"] for c in cases)),
           "local_source_route_changes": sum(x["active_destination"] != x["neutral_destination"] for c in cases for x in c["local_controls"]),
           "local_mesh_route_changes_vs_aq": sum(x["active_destination"] != x["aq_only_destination"] for c in cases for x in c["local_controls"]),
           "local_mesh_gate_score_changes_vs_aq": sum(x["max_gate_score_delta_vs_aq_only"] > 1e-12 for c in cases for x in c["local_controls"]),
           "local_counterfactual_steps": 6 * n,
           "source_distinct_responses": sum(c["truth_response"] != c["alt_response"] for c in cases),
           "final_admitted": sum(any(d["eventId"] == c["final_receiver"]["event_id"] and d["applied"] and d["disposition"] == "ATTEND"
                                      for d in c["final_receiver"]["transition"]["decisions"]) for c in cases)}
    if not n:
        return out
    bits = {}
    for arm in ARMS:
        rows = [c["forecasts"][arm] for c in cases]
        rb = [int(choose(f["response_probabilities"]) == c["truth_response"]) for f, c in zip(rows, cases)]
        gb = [int(choose(f["goal_probabilities"]) == c["truth_goal"]) for f, c in zip(rows, cases)]
        alt = [int(choose(f["alternative_response_probabilities"]) == c["alt_response"]) for f, c in zip(rows, cases)]
        brier = [sum((v - int(k == c["truth_response"])) ** 2 for k, v in f["response_probabilities"].items())
                 for f, c in zip(rows, cases)]
        bits[arm] = rb
        out["arms"][arm] = {"response_correct": sum(rb), "goal_correct": sum(gb),
                            "response_wilson_95_interval": wilson(sum(rb), n),
                            "goal_wilson_95_interval": wilson(sum(gb), n),
                            "alternative_correct": sum(alt), "mean_brier": sum(brier) / n}
    a, b = bits["amelia_numogram"], bits["matched_linguistic"]
    wins = sum(x == 1 and y == 0 for x, y in zip(a, b))
    losses = sum(x == 0 and y == 1 for x, y in zip(a, b))
    rng = random.Random(20261129)
    boot = sorted(sum(a[i] - b[i] for i in (rng.randrange(n) for _ in range(n))) / n for _ in range(10000))
    out["paired_comparison"] = {"contrast": "amelia_numogram minus matched_linguistic",
        "accuracy_difference": (sum(a) - sum(b)) / n, "wins": wins, "losses": losses,
        "exact_mcnemar_p": float(binomtest(wins, wins + losses).pvalue) if wins + losses else 1.0,
        "bootstrap_95_percentile_interval": [boot[249], boot[9749]], "bootstrap_seed": 20261129}
    out["first_three_cases"] = [{"case_id": c["case_id"],
        "history": [{"intervention": h["intervention"], "response": h["response"]} for h in c["history"]],
        "amelia_path": c["active_path"], "mesh_names": c["mesh_names"],
        "intervention": c["action"], "alternative": c["alternative"],
        "amelia_goal_hypothesis": choose(c["forecasts"]["amelia_numogram"]["goal_probabilities"]),
        "linguistic_goal_hypothesis": choose(c["forecasts"]["matched_linguistic"]["goal_probabilities"]),
        "actual_goal": c["truth_goal"],
        "amelia_response_prediction": choose(c["forecasts"]["amelia_numogram"]["response_probabilities"]),
        "linguistic_response_prediction": choose(c["forecasts"]["matched_linguistic"]["response_probabilities"]),
        "actual_response": c["truth_response"], "alternative_response": c["alt_response"]} for c in cases[:3]]
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calibration", type=int, default=96)
    parser.add_argument("--evaluation", type=int, default=80)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.calibration < 2 or args.evaluation < 1:
        raise ValueError("at least two calibration and one evaluation session required")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    journal = Journal(out / "journal.jsonl")
    pandemonium.validate()
    evidence_files = [ROOT / "FullNumogram.py", ROOT / "experiments/p316/DynamicNumogram.py",
                      ROOT / "experiments/pandemonium/pandemonium.py",
                      ROOT / "experiments/pandemonium/pandemonium-45.json",
                      *sorted(HERE.glob("*.py")), HERE / "PLAN.md",
                      HERE / "third_party/jevon/SOURCE_MANIFEST.json"]
    manifest = {"github_sha": os.environ.get("GITHUB_SHA"), "python": sys.version.split()[0],
                "numpy": np.__version__, "source_revision": "97f78c9afc6fc949f5714d5ede85c6c66bf911ff",
                "source_model_sha256": "42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f",
                "files": [{"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                          for p in evidence_files]}
    (out / "manifest.json").write_text(canonical(manifest) + "\n")
    journal.add("run_manifest", None, {"sha256": hashlib.sha256((out / "manifest.json").read_bytes()).hexdigest()})
    worker = Worker()
    try:
        cal = []
        for index in range(args.calibration * 5):
            result = attempt(worker, journal, "calibration", index, None)
            if result:
                cal.append(result)
            if len(cal) == args.calibration:
                break
        if len(cal) != args.calibration:
            raise RuntimeError("calibration did not reach the requested completed sessions")
        fitted = fit(cal)
        fitted_path = out / "fitted_readers.json"
        fitted_path.write_text(canonical(fitted) + "\n")
        with fitted_path.open("rb") as f:
            os.fsync(f.fileno())
        journal.add("readers_frozen", None, {"fitted_sha256": hashlib.sha256(fitted_path.read_bytes()).hexdigest(),
                    "calibration_complete": len(cal)})
        test = []
        for index in range(args.evaluation * 5):
            result = attempt(worker, journal, "evaluation", index, fitted)
            if result:
                test.append(result)
            if len(test) == args.evaluation:
                break
        result = analyse(test)
        events = [json.loads(line) for line in journal.path.read_text().splitlines()]
        attempts = collections.Counter(e["data"]["phase"] for e in events if e["kind"] == "attempt")
        reasons = collections.Counter(e["data"]["reason"] for e in events if e["kind"] == "incomplete")
        result.update({"status": "complete" if len(test) == args.evaluation else "incomplete",
            "source": "Jevon, known maze model; separate process", "scope": "Amelia 0.4 P3.16 research port, not tablet",
            "calibration_complete": len(cal), "evaluation_target": args.evaluation,
            "attempted_by_phase": dict(attempts), "incomplete_reasons": dict(reasons), "journal_head_sha256": journal.prev,
            "interpretation": "Task-specific prospective prediction; not evidence of consciousness or an unknown Outside intelligence."})
        (out / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, indent=2, sort_keys=True), flush=True)
        if len(test) != args.evaluation:
            raise RuntimeError("evaluation did not reach the requested completed sessions")
    finally:
        worker.close()
        journal.close()


if __name__ == "__main__":
    main()

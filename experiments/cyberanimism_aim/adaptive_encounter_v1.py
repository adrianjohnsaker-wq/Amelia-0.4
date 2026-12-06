#!/usr/bin/env python3
"""AIM — To test whether an information pattern has persistent state, memory of
interaction, and a reproducible response to intervention beyond static,
shuffled or yoked controls, across fresh sessions and independent source
families.

This run uses two known, mechanism-distinct repository source families. It is
not a candidate-source or metaphysical test. Amelia's decision layer is the
repository's real tensor Numogram plus its real ProcessFieldMemory module.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
R7 = REPO / "experiments" / "cybergothic" / "engine_r7"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(R7))

import Numogram  # noqa: E402
from digit_world import DigitWorld  # noqa: E402
from pilot_stop_screen import create_world  # noqa: E402

AIM = (
    "AIM — To test whether an information pattern has persistent state, memory of interaction, "
    "and a reproducible response to intervention beyond static, shuffled or yoked controls, "
    "across fresh sessions and independent source families."
)

BLOCKS = 80
RANDOMIZATION_SEED = 2026120601
SOURCE_SEED_START = {"pfm": 91001, "r7": 101001}
CONDITIONS = ("live", "yoked", "shuffled", "static", "reset")
CUE_ZONES = (1, 3, 6, 8)
PROBE_ZONES = (0, 2, 5, 7)
BASE_TIME = 20.0
WINDOW = 6.0
PAUSE = 8.0
COMMON_PROBE_HORIZON = 8.0
COUNTERFACTUAL_HORIZON = 8.0
INTERACTIVE_ACTIONS = 4
R7_EVENT_CHANNELS = ("move", "infection", "birth", "death", "fission",
                     "field_harvest", "meltdown", "reconstitute")
PFM_EVENT_CHANNELS = ("RECURRENCE", "SYZYGETIC_CONJUNCTION",
                      "TERMINAL_INGRESSION", "INTENSIVE_CROSSING",
                      "TRANSITIONAL_PREHENSION")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value):
    if isinstance(value, bytes):
        payload = value
    elif isinstance(value, str):
        payload = value.encode("utf-8")
    else:
        payload = canonical(value).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_pfm(namespace):
    path = REPO / "ProcessFieldMemory.py"
    spec = importlib.util.spec_from_file_location("pfm_" + namespace, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load ProcessFieldMemory.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalized(values):
    vals = [max(0.0, float(x)) for x in values]
    total = sum(vals)
    if total <= 1e-15:
        return [1.0 / len(vals)] * len(vals)
    return [x / total for x in vals]


def entropy(values):
    p = normalized(values)
    return -sum(x * math.log(max(x, 1e-12)) for x in p)


def response_features(observation):
    """Primary output features; explicit event counters are excluded."""
    return (normalized(observation["activity"]) +
            normalized(observation["secondary"]))


def flatten_state(features):
    return [float(x) for key in sorted(features) for x in features[key]]


def state_group_distances(left, right):
    return {key: (sum(abs(float(a) - float(b)) for a, b in zip(left[key], right[key])) /
                  max(1, len(left[key])))
            for key in sorted(left)}


def pfm_event_type(origin, destination):
    if destination == origin:
        return "RECURRENCE"
    if origin + destination == 9:
        return "SYZYGETIC_CONJUNCTION"
    if destination in (0, 9):
        return "TERMINAL_INGRESSION"
    if abs(destination - origin) >= 5:
        return "INTENSIVE_CROSSING"
    return "TRANSITIONAL_PREHENSION"


class PFMSource:
    """P3.11's 10×10 process field, isolated as a source-side mechanism."""
    family = "pfm"

    def __init__(self, seed, frozen=False):
        self.seed = int(seed)
        self.module = load_pfm("source_{}_{}".format(seed, time.time_ns()))
        self.current_zone = 3
        self.last_raw = None
        self.event_types = Counter()
        self.frozen = bool(frozen)

    def observe(self):
        if self.last_raw is None:
            profile = [0.0] * 10
            destination_counts = [0.0] * 10
        else:
            profile = [float(x) for x in self.last_raw["current_zone_profile"]]
            counts = self.module._STATE["transition_counts"]
            destination_counts = [
                float(sum(count for path, count in counts.items()
                          if int(path.split(">", 1)[1]) == zone))
                for zone in range(10)
            ]
        return {"activity": profile,
                "secondary": destination_counts,
                "events": [float(self.event_types[k]) for k in PFM_EVENT_CHANNELS]}

    def apply(self, zone, active=True):
        if self.frozen or not active:
            return {"applied": False, "raw": None}
        zone = int(zone)
        origin = int(self.current_zone)
        etype = pfm_event_type(origin, zone)
        transition = {"from": origin, "to": zone, "fallback": False,
                      "probabilities": [0.0] * 10}
        payload = {"schema": "amelia-adaptive-encounter-pfm-input-v1",
                   "transition": transition,
                   "event_plan": {"event_type": etype}}
        self.last_raw = json.loads(self.module.amelia_event(canonical(payload)))
        self.current_zone = zone
        self.event_types[etype] += 1
        return {"applied": True, "raw": self.last_raw}

    def advance(self, duration):
        return {"observation": self.observe(), "raw_events": []}

    def snapshot(self):
        return {"state": copy.deepcopy(self.module._STATE),
                "current_zone": self.current_zone,
                "last_raw": copy.deepcopy(self.last_raw),
                "event_types": dict(self.event_types)}

    def restore(self, checkpoint):
        self.module._STATE = copy.deepcopy(checkpoint["state"])
        self.current_zone = int(checkpoint["current_zone"])
        self.last_raw = copy.deepcopy(checkpoint["last_raw"])
        self.event_types = Counter(checkpoint["event_types"])

    def state_digest(self):
        return sha256(self.snapshot())

    def native_state_features(self):
        """Source-owned PFM state; excludes hashes, counters, and prose."""
        state = self.module._STATE
        tensor = [float(x) for row in state["tensor"] for x in row]
        path_counts = [float(state["transition_counts"].get(f"{i}>{j}", 0))
                       for i in range(10) for j in range(10)]
        path_total = sum(path_counts)
        path_frequency = ([x / path_total for x in path_counts]
                          if path_total else [0.0] * len(path_counts))
        last = state.get("last_transition")
        last_path = [0.0] * 100
        if last is not None:
            last_path[int(last["from"]) * 10 + int(last["to"])] = 1.0
        return {"pfm_field_tensor": tensor,
                "pfm_path_frequency": path_frequency,
                "pfm_last_transition": last_path}


class R7Source:
    """DigitWorld ecological source with fresh state and zone-resource actions."""
    family = "r7"

    def __init__(self, seed, frozen=False):
        self.seed = int(seed)
        self.frozen = bool(frozen)
        self.world = create_world(self.seed, DigitWorld)
        self.world.advance(until_time=BASE_TIME)
        self.last_observation = self._observation([0] * 10, self.world.log, 0)

    def _observation(self, actions, events, start):
        occupancy = [sum(1 for a in self.world.agents.values() if a.zone == z)
                     for z in range(10)]
        primary = actions if sum(actions) else occupancy
        counts = Counter(e.get("event") for e in events[start:])
        return {"activity": [float(x) for x in primary],
                "secondary": [float(x) for x in occupancy],
                "events": [float(counts[k]) for k in R7_EVENT_CHANNELS]}

    def observe(self):
        return copy.deepcopy(self.last_observation)

    def apply(self, zone, active=True):
        if self.frozen:
            return {"applied": False, "raw": None}
        zone = int(zone)
        before = float(self.world.resources[zone])
        if active:
            # A fixed-dose pulse avoids the zero-floor saturation of repeated
            # full depletion, making the same zone intervention repeatable.
            self.world.resources[zone] = max(0.0, before - 1.0)
            self.world.emit("research_intervention", zone=zone,
                            dose=1.0, prior_resource=round(before, 9),
                            post_resource=round(self.world.resources[zone], 9))
            return {"applied": True,
                    "raw": {"zone": zone, "dose": 1.0,
                            "before": before, "after": self.world.resources[zone]}}
        self.world.emit("research_sham", zone=zone, prior_resource=round(before, 9))
        return {"applied": False, "raw": {"zone": zone, "resource": before}}

    def advance(self, duration):
        if self.frozen:
            return {"observation": self.observe(), "raw_events": []}
        actions_before = dict(self.world.zone_actions)
        log_start = len(self.world.log)
        self.world.advance(until_time=self.world.now + float(duration))
        action_delta = [int(self.world.zone_actions.get(z, 0) - actions_before.get(z, 0))
                        for z in range(10)]
        raw_events = copy.deepcopy(self.world.log[log_start:])
        self.last_observation = self._observation(action_delta, self.world.log, log_start)
        return {"observation": self.observe(), "raw_events": raw_events}

    def snapshot(self):
        return {"state": copy.deepcopy(self.world.snapshot()),
                "events": copy.deepcopy(self.world.log),
                "last_observation": copy.deepcopy(self.last_observation),
                "frozen": self.frozen, "seed": self.seed}

    def restore(self, checkpoint):
        self.world = DigitWorld.restore(copy.deepcopy(checkpoint["state"]),
                                        copy.deepcopy(checkpoint["events"]))
        self.last_observation = copy.deepcopy(checkpoint["last_observation"])
        self.frozen = bool(checkpoint["frozen"])

    def state_digest(self):
        return sha256({"state": self.world.snapshot(),
                       "events": self.world.log,
                       "last_observation": self.last_observation})

    def native_state_features(self):
        """Ecology-owned state channels; no log hashes or provenance fields."""
        world = self.world
        occupancy = [0.0] * 10
        energy = [0.0] * 10
        digit_counts = [[0.0] * 10 for _ in range(10)]
        digit_totals = [0.0] * 10
        for agent in world.agents.values():
            z = int(agent.zone)
            occupancy[z] += 1.0
            energy[z] += float(agent.energy)
            for digit in agent.genome:
                digit_counts[z][int(digit)] += 1.0
                digit_totals[z] += 1.0
        population_total = sum(occupancy)
        occupancy_profile = ([x / population_total for x in occupancy]
                             if population_total else [0.0] * 10)
        energy_profile = [energy[z] / max(occupancy[z], 1.0) / 15.0
                          for z in range(10)]
        digit_profile = [digit_counts[z][d] / max(digit_totals[z], 1.0)
                         for z in range(10) for d in range(10)]
        learned = []
        for z in range(10):
            for prior in range(3):
                row = [float(x) for x in world.transitions_learned[z][prior]]
                total = sum(row)
                learned.extend([x / total if total else 0.0 for x in row])
        regime = [float(int(world.regime[z]) == d)
                  for z in range(10) for d in range(3)]
        return {
            "r7_resource_pools": [float(x) / 8.0 for x in world.resources],
            "r7_population_by_zone": occupancy_profile,
            "r7_mean_energy_by_zone": energy_profile,
            "r7_metabolic_field": [float(x) / 2.5
                                   for row in world.field for x in row],
            "r7_environment_regime": regime,
            "r7_learned_transition_rows": learned,
            "r7_genome_digit_distribution": digit_profile,
        }


def create_source(family, seed, frozen=False):
    if family == "pfm":
        return PFMSource(seed, frozen=frozen)
    if family == "r7":
        return R7Source(seed, frozen=frozen)
    raise ValueError("unknown family: " + family)


class AmeliaController:
    """Actual 0.4 tensor Numogram and PFM with an explicit online response model."""
    def __init__(self, seed):
        if Numogram.torch is None:
            raise RuntimeError("the actual Numogram requires pinned PyTorch; no surrogate is allowed")
        self.system = Numogram.TensorBasedNumogramSystem(seed=int(seed), dimension=3)
        self.pfm = load_pfm("amelia_{}_{}".format(seed, time.time_ns()))
        self.zone = 3
        self.action_n = [0] * 10
        self.action_outcomes = [[0.0] * 10 for _ in range(10)]
        self.last_pfm = None

    def _forecast(self, profile, action):
        prior = normalized(profile)
        alpha = 2.0
        raw = [alpha * prior[z] + self.action_outcomes[action][z] + 0.01
               for z in range(10)]
        return normalized(raw)

    def decide(self, observation):
        profile = normalized(observation["activity"])
        secondary_profile = normalized(observation["secondary"])
        event_profile = normalized(observation["events"])
        uncertainty = [1.0 / math.sqrt(1.0 + self.action_n[z]) for z in range(10)]
        mean_uncertainty = sum(uncertainty) / 10.0
        zone_bias = [((profile[z] - 0.1) * 0.12) +
                     ((secondary_profile[z] - 0.1) * 0.06) +
                     ((uncertainty[z] - mean_uncertainty) * 0.02)
                     for z in range(10)]
        context = {"zone_bias": zone_bias}
        origin = int(self.zone)
        probabilities, fallback = self.system.predict_transitions(origin, context)
        if fallback:
            raise RuntimeError("Numogram transition fallback invalidates an encounter")
        forecasts = {str(z): self._forecast(profile, z)
                     for z in range(10)
                     if bool(self.system.topology_mask[origin, z].item())}
        event = self.system.transition(origin, context)
        if event["fallback"]:
            raise RuntimeError("Numogram transition fallback invalidates an encounter")
        self.zone = int(event["to"])
        contribution = {
            "schema": "amelia-p3.11-module-event-v1",
            "transition": {"from": origin, "to": self.zone},
            "event_plan": {"event_type": pfm_event_type(origin, self.zone)},
        }
        self.last_pfm = json.loads(self.pfm.amelia_event(canonical(contribution)))
        decision = {
            "origin": origin, "action": self.zone,
            "numogram_probabilities": [round(float(x), 9) for x in probabilities.tolist()],
            "source_context": profile,
            "source_secondary_context": secondary_profile,
            "source_event_distribution": event_profile,
            "uncertainty": uncertainty,
            "forecasts": forecasts,
            "interpretation": {
                "dominant_source_zone": int(max(range(10), key=lambda z: profile[z])),
                "dominant_secondary_zone": int(max(range(10), key=lambda z: secondary_profile[z])),
                "source_entropy": round(entropy(profile), 9),
                "secondary_entropy": round(entropy(secondary_profile), 9),
                "event_entropy": round(entropy(event_profile), 9),
                "numogram_transition": {"from": origin, "to": self.zone},
                "pfm_history_depth": int(self.last_pfm["history_depth"]),
                "pfm_path_count": int(self.last_pfm["prior_same_path_count"]),
            },
        }
        decision["forecast_commitment"] = sha256(decision)
        return decision

    def observe_result(self, intended_action, observation):
        action = int(intended_action)
        outcome = normalized(observation["activity"])
        self.action_n[action] += 1
        for z in range(10):
            self.action_outcomes[action][z] += outcome[z]

    def forecast_baseline(self, observation):
        return normalized(observation["activity"])


def log_loss(prediction, outcome):
    q = normalized(prediction)
    y = normalized(outcome)
    return -sum(y[z] * math.log(max(q[z], 1e-12)) for z in range(10))


def brier(prediction, outcome):
    q = normalized(prediction)
    y = normalized(outcome)
    return sum((q[z] - y[z]) ** 2 for z in range(10))


def total_variation(a, b):
    x, y = normalized(a), normalized(b)
    return 0.5 * sum(abs(x[z] - y[z]) for z in range(10))


def run_adaptive_session(family, seed, block, cue_zone, probe_zone, condition,
                         donor_actions=None, shuffled_actions=None,
                         assigned_final_action=None):
    frozen = condition == "static"
    source = create_source(family, seed, frozen=frozen)
    initial_source_state_sha256 = source.state_digest()
    controller = AmeliaController(seed ^ 0xA6E11A)
    rows = []
    observation = source.observe()
    delivered = []
    shadow_actions = []

    # Five history slots: the randomized cue, then four source-contingent turns.
    if condition in ("live", "yoked", "shuffled"):
        cue = source.apply(cue_zone, active=True)
        cue_advance = source.advance(WINDOW)
        observation = cue_advance["observation"]
        delivered.append(int(cue_zone))
        rows.append({"turn": 0, "kind": "randomized_cue", "cue_zone": int(cue_zone),
                     "delivered_zone": int(cue_zone), "source_action": cue,
                     "source_observation": observation,
                     "raw_source_events": cue_advance["raw_events"]})
    else:
        # Static and reset controls receive the same number of observation slots.
        idle = source.advance(WINDOW)
        observation = idle["observation"]
        rows.append({"turn": 0, "kind": "matched_no_input", "source_observation": observation,
                     "raw_source_events": idle["raw_events"]})

    for turn in range(INTERACTIVE_ACTIONS):
        decision = controller.decide(observation)
        intended = int(decision["action"])
        shadow_actions.append(intended)
        if condition == "live":
            applied = intended
        elif condition == "yoked":
            applied = int(donor_actions[turn])
        elif condition == "shuffled":
            applied = int(shuffled_actions[turn])
        else:
            applied = None
        if applied is None:
            action_result = {"applied": False, "raw": None}
        else:
            action_result = source.apply(applied, active=True)
            delivered.append(applied)
        step = source.advance(WINDOW)
        new_observation = step["observation"]
        scored_action = applied if applied is not None else intended
        forecast = decision["forecasts"].get(str(scored_action),
                                             controller.forecast_baseline(observation))
        result_row = {
            "turn": turn + 1, "kind": "adaptive_exchange",
            "observation_before": observation,
            "interpretation": decision["interpretation"],
            "intended_action": intended, "delivered_action": applied,
            "forecast_for_delivered_action": forecast if applied is not None else None,
            "forecast_action_zone": scored_action if applied is not None else None,
            "forecast_sha256": decision["forecast_commitment"],
            "source_action": action_result,
            "source_observation": new_observation,
            "raw_source_events": step["raw_events"],
            "log_loss": (log_loss(forecast, new_observation["activity"])
                         if applied is not None else None),
            "baseline_log_loss": (log_loss(controller.forecast_baseline(observation),
                                            new_observation["activity"])
                                  if applied is not None else None),
            "brier": (brier(forecast, new_observation["activity"])
                      if applied is not None else None),
        }
        rows.append(result_row)
        if applied is not None:
            controller.observe_result(applied, new_observation)
        observation = new_observation

    before_pause = source.observe()
    pre_pause_state_features = source.native_state_features()
    pause = source.advance(PAUSE)
    after_pause = pause["observation"]
    post_pause_state_features = source.native_state_features()

    # Amelia seals forecasts under every possible probe before the independent
    # common probe is delivered. The same block-level probe is used in all arms.
    probe_decision = controller.decide(after_pause)
    common_forecast = probe_decision["forecasts"].get(str(int(probe_zone)),
                                                       controller.forecast_baseline(after_pause))
    probe_forecast_sha = probe_decision["forecast_commitment"]
    common_action = source.apply(probe_zone, active=True)
    common_step = source.advance(COMMON_PROBE_HORIZON)
    common_observation = common_step["observation"]
    common_log_loss = log_loss(common_forecast, common_observation["activity"])
    controller.observe_result(probe_zone, common_observation)

    # In live sessions Amelia selects the final intervention from the new reply.
    # That exact zone is then yoked across the matched control sessions so the
    # active/sham contrasts hold intervention identity constant.
    r_decision = controller.decide(common_observation)
    local_final_action = int(r_decision["action"])
    r_action = (local_final_action if assigned_final_action is None
                else int(assigned_final_action))
    r_forecast = r_decision["forecasts"].get(str(r_action),
                                               controller.forecast_baseline(common_observation))
    sealed_r = {"action": r_action, "selected_by": ("this_session_amelia"
                                                          if assigned_final_action is None
                                                          else "matched_live_session_amelia"),
                "local_amelia_proposal": local_final_action,
                "forecast": r_forecast,
                "forecast_sha256": r_decision["forecast_commitment"],
                "decision_time_ns": time.time_ns()}
    branch_state = source.snapshot()
    branch_randomization_seed = seed ^ 0xB12A ^ (CONDITIONS.index(condition) << 12)
    branch_order = ["active", "sham"]
    random.Random(branch_randomization_seed).shuffle(branch_order)
    branches = {}
    for branch in branch_order:
        source.restore(branch_state)
        active = branch == "active"
        action_result = source.apply(r_action, active=active)
        step = source.advance(COUNTERFACTUAL_HORIZON)
        out = step["observation"]
        branches[branch] = {
            "observation": out,
            "raw_source_events": step["raw_events"],
            "action_result": action_result,
            "log_loss": log_loss(r_forecast if active else controller.forecast_baseline(common_observation),
                                 out["activity"]),
            "brier": brier(r_forecast if active else controller.forecast_baseline(common_observation),
                            out["activity"]),
            "state_sha256": source.state_digest(),
        }

    return {
        "block": int(block), "family": family, "condition": condition,
        "seed": int(seed), "cue_zone": int(cue_zone), "probe_zone": int(probe_zone),
        "initial_source_state_sha256": initial_source_state_sha256,
        "condition_seed_unit": "fresh source session nested in matched seed block",
        "delivered_history": delivered,
        "amelia_shadow_actions": shadow_actions,
        "turns": rows,
        "pre_pause_observation": before_pause,
        "post_pause_observation": after_pause,
        "pre_pause_native_state": pre_pause_state_features,
        "post_pause_native_state": post_pause_state_features,
        "pause_raw_events": pause["raw_events"],
        "common_probe": {
            "zone": int(probe_zone), "forecast": common_forecast,
            "forecast_sha256": probe_forecast_sha,
            "action_result": common_action, "observation": common_observation,
            "raw_source_events": common_step["raw_events"],
            "log_loss": common_log_loss,
        },
        "amelia_selected_probe": sealed_r,
        "matched_final_probe_zone": r_action,
        "counterfactual_branch_order": branch_order,
        "branch_randomization_seed": branch_randomization_seed,
        "counterfactual_branches": branches,
        "source_state_sha256_after_common_probe": sha256(branch_state),
    }


def centroid_accuracy(rows, feature_key="history_probe"):
    labels = sorted({int(r["cue_zone"]) for r in rows})
    blocks = sorted({int(r["block"]) for r in rows})
    if len(labels) < 2 or len(blocks) < 5:
        return {"accuracy": None, "n": len(rows), "reason": "insufficient classes or blocks"}
    vectors = {int(r["block"]): response_features(r[feature_key]) for r in rows}
    correct = 0
    correct_by_block = {}
    predictions = {}
    confusion = {str(lab): {str(pred): 0 for pred in labels} for lab in labels}
    for held in blocks:
        train_blocks = [b for b in blocks if b != held]
        train_labels = {int(r["block"]): int(r["cue_zone"]) for r in rows
                        if int(r["block"]) in train_blocks}
        means = [sum(v[j] for v in (vectors[b] for b in train_blocks)) / len(train_blocks)
                 for j in range(len(vectors[held]))]
        variances = [sum((vectors[b][j] - means[j]) ** 2 for b in train_blocks) / len(train_blocks)
                     for j in range(len(means))]
        scales = [math.sqrt(v) if v > 1e-12 else 1.0 for v in variances]
        centroids = {}
        for label in labels:
            members = [vectors[b] for b in train_blocks if train_labels[b] == label]
            if not members:
                continue
            scaled = [[(v[j] - means[j]) / scales[j] for j in range(len(means))]
                      for v in members]
            centroids[label] = [sum(v[j] for v in scaled) / len(scaled)
                                for j in range(len(means))]
        x = [(vectors[held][j] - means[j]) / scales[j] for j in range(len(means))]
        pred = min(centroids, key=lambda lab: (sum((x[j] - centroids[lab][j]) ** 2
                                                   for j in range(len(x))), lab))
        actual = next(int(r["cue_zone"]) for r in rows if int(r["block"]) == held)
        confusion[str(actual)][str(pred)] += 1
        hit = int(pred == actual)
        correct += hit
        correct_by_block[str(held)] = hit
        predictions[str(held)] = int(pred)
    return {"accuracy": correct / len(blocks), "correct": correct, "n": len(blocks),
            "classes": labels, "confusion": confusion, "chance": 1 / len(labels),
            "correct_by_block": correct_by_block, "predictions_by_block": predictions}


def bootstrap_mean(values, seed=70001, reps=2000):
    vals = [float(x) for x in values]
    if not vals:
        return {"mean": None, "ci95": [None, None], "n": 0}
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        sample = [vals[rng.randrange(len(vals))] for _ in vals]
        draws.append(statistics.mean(sample))
    draws.sort()
    return {"mean": statistics.mean(vals), "ci95": [draws[int(.025 * reps)], draws[min(reps - 1, int(.975 * reps))]],
            "n": len(vals)}


def sign_flip_vector_test(vectors, seed=70002, reps=4000):
    if not vectors:
        return {"mean_vector": [], "norm": None, "p_two_sided": None, "n": 0}
    dim = len(vectors[0])
    mean_vector = [statistics.mean(v[j] for v in vectors) for j in range(dim)]
    observed = math.sqrt(sum(x * x for x in mean_vector))
    rng = random.Random(seed)
    exceed = 0
    for _ in range(reps):
        signs = [1.0 if rng.random() < .5 else -1.0 for _ in vectors]
        perm = [sum(signs[i] * vectors[i][j] for i in range(len(vectors))) / len(vectors)
                for j in range(dim)]
        exceed += int(math.sqrt(sum(x * x for x in perm)) >= observed)
    return {"mean_vector": mean_vector, "mean_vector_norm": observed,
            "p_two_sided": (exceed + 1) / (reps + 1), "n": len(vectors)}


def sign_flip_scalar_test(values, seed=70003, reps=10000, alternative="two-sided"):
    vals = [float(x) for x in values]
    if not vals:
        return {"mean": None, "p": None, "n": 0}
    observed = statistics.mean(vals)
    rng = random.Random(seed)
    exceed = 0
    for _ in range(reps):
        statistic = statistics.mean((1.0 if rng.random() < .5 else -1.0) * x for x in vals)
        if alternative == "greater":
            exceed += int(statistic >= observed)
        elif alternative == "less":
            exceed += int(statistic <= observed)
        else:
            exceed += int(abs(statistic) >= abs(observed))
    return {"mean": observed, "p": (exceed + 1) / (reps + 1), "n": len(vals),
            "alternative": alternative}


def paired_accuracy_contrast(first, second, seed):
    first_hits = first["correct_by_block"]
    second_hits = second["correct_by_block"]
    blocks = sorted(first_hits, key=int)
    differences = [first_hits[b] - second_hits[b] for b in blocks]
    result = bootstrap_mean(differences, seed=seed)
    result["sign_flip_test"] = sign_flip_scalar_test(
        differences, seed=seed + 1, alternative="greater")
    return result


def mean_vector(vectors):
    return [statistics.mean(row[j] for row in vectors)
            for j in range(len(vectors[0]))] if vectors else []


def cosine(left, right):
    a = math.sqrt(sum(x * x for x in left))
    b = math.sqrt(sum(x * x for x in right))
    if a <= 1e-15 or b <= 1e-15:
        return None
    return sum(x * y for x, y in zip(left, right)) / (a * b)


def analyze_family(family_rows):
    conditions = {}
    for condition in CONDITIONS:
        rows = [r for r in family_rows if r["condition"] == condition]
        decode_rows = [{"block": r["block"], "cue_zone": r["cue_zone"],
                        "history_probe": r["common_probe"]["observation"]} for r in rows]
        branch_vectors = []
        branch_tv = []
        prediction_gain = []
        for row in rows:
            active = response_features(row["counterfactual_branches"]["active"]["observation"])
            sham = response_features(row["counterfactual_branches"]["sham"]["observation"])
            branch_vectors.append([active[j] - sham[j] for j in range(len(active))])
            branch_tv.append(total_variation(row["counterfactual_branches"]["active"]["observation"]["activity"],
                                             row["counterfactual_branches"]["sham"]["observation"]["activity"]))
            prediction_gain.append(
                row["counterfactual_branches"]["sham"]["log_loss"] -
                row["counterfactual_branches"]["active"]["log_loss"])
        conditions[condition] = {
            "history_cue_prediction": centroid_accuracy(decode_rows),
            "active_sham_profile_tv": bootstrap_mean(branch_tv, seed=71000 + CONDITIONS.index(condition)),
            "active_sham_multichannel_vector": sign_flip_vector_test(branch_vectors,
                                                                      seed=72000 + CONDITIONS.index(condition)),
            "active_sham_split_half_direction_cosine": cosine(
                mean_vector(branch_vectors[::2]), mean_vector(branch_vectors[1::2])),
            "amelia_forecast_gain_vs_persistence_baseline": bootstrap_mean(
                prediction_gain, seed=73000 + CONDITIONS.index(condition)),
            "mean_online_log_loss": bootstrap_mean(
                [step["log_loss"] for r in rows for step in r["turns"]
                 if step["kind"] == "adaptive_exchange" and step["log_loss"] is not None],
                seed=74000 + CONDITIONS.index(condition)),
        }
    by_block = {c: {int(r["block"]): r for r in family_rows if r["condition"] == c}
                for c in CONDITIONS}
    blocks = sorted(by_block["live"])
    for block in blocks:
        hashes = {by_block[c][block]["initial_source_state_sha256"] for c in CONDITIONS}
        if len(hashes) != 1:
            raise RuntimeError(f"matched source initialization differs in {family} block {block}")
        final_zones = {by_block[c][block]["matched_final_probe_zone"] for c in CONDITIONS}
        if len(final_zones) != 1:
            raise RuntimeError(f"matched final probe intervention differs in {family} block {block}")

    # P: compare source-owned state after an uninterrupted no-input pause, then
    # compare source-native output to the same held-out probe against no-history reset.
    p_state_pre = []
    retention_ratios = []
    p_state_deltas = {control: [] for control in ("shuffled", "yoked", "static", "reset")}
    p_group_dists = {key: [] for key in
                     by_block["live"][blocks[0]]["post_pause_native_state"]}
    for block in blocks:
        live, reset = by_block["live"][block], by_block["reset"][block]
        pre = [a - b for a, b in zip(flatten_state(live["pre_pause_native_state"]),
                                     flatten_state(reset["pre_pause_native_state"]))]
        p_state_pre.append(pre)
        for key, distance in state_group_distances(live["post_pause_native_state"],
                                                   reset["post_pause_native_state"]).items():
            p_group_dists[key].append(distance)
        for control in p_state_deltas:
            other = by_block[control][block]
            delta = [a - b for a, b in zip(flatten_state(live["post_pause_native_state"]),
                                           flatten_state(other["post_pause_native_state"]))]
            p_state_deltas[control].append(delta)
        post_reset = p_state_deltas["reset"][-1]
        pre_norm = math.sqrt(sum(x * x for x in pre))
        post_norm = math.sqrt(sum(x * x for x in post_reset))
        retention_ratios.append(post_norm / pre_norm if pre_norm > 1e-15 else 0.0)
    p_state_pre_test = sign_flip_vector_test(p_state_pre, seed=75101, reps=2000)
    p_state_control_tests = {
        control: sign_flip_vector_test(vectors, seed=75102 + i, reps=2000)
        for i, (control, vectors) in enumerate(p_state_deltas.items())
    }
    p_group_summary = {key: bootstrap_mean(values, seed=75110 + i)
                       for i, (key, values) in enumerate(sorted(p_group_dists.items()))}

    # M: held-out source response to the same probe must retain randomized cue
    # content better under live interaction than under shuffled/yoked histories.
    memory_contrasts = {}
    live_memory = conditions["live"]["history_cue_prediction"]
    for i, control in enumerate(("shuffled", "yoked", "reset", "static")):
        memory_contrasts["live_minus_" + control] = paired_accuracy_contrast(
            live_memory, conditions[control]["history_cue_prediction"], 75200 + i * 10)

    # R: the randomized active-versus-sham branches use identical intervention
    # zones and matched post-probe source states. Test both the live effect and
    # its difference from each control's effect direction.
    effects = {}
    for condition in CONDITIONS:
        effects[condition] = {}
        for block in blocks:
            row = by_block[condition][block]
            active = response_features(row["counterfactual_branches"]["active"]["observation"])
            sham = response_features(row["counterfactual_branches"]["sham"]["observation"])
            effects[condition][block] = [active[j] - sham[j] for j in range(len(active))]
    r_live_test = sign_flip_vector_test([effects["live"][b] for b in blocks],
                                        seed=75301, reps=2000)
    r_control_contrasts = {}
    for i, control in enumerate(("shuffled", "yoked", "static", "reset")):
        deltas = [[effects["live"][b][j] - effects[control][b][j]
                   for j in range(len(effects["live"][b]))] for b in blocks]
        r_control_contrasts["live_minus_" + control] = sign_flip_vector_test(
            deltas, seed=75310 + i, reps=2000)

    # Pairwise matched state/profile contrasts help show whether the post-pause
    # result is unique to live contingency or a generic effect of elapsed time.
    output_contrasts = {}
    for i, control in enumerate(("shuffled", "yoked", "static", "reset")):
        deltas = [[a - b for a, b in zip(
            response_features(by_block["live"][block]["common_probe"]["observation"]),
            response_features(by_block[control][block]["common_probe"]["observation"]))]
            for block in blocks]
        output_contrasts["live_minus_" + control] = sign_flip_vector_test(
            deltas, seed=75400 + i, reps=2000)

    p_joint = max(
        *(v["p_two_sided"] for v in p_state_control_tests.values()),
        *(v["p_two_sided"] for v in output_contrasts.values()))
    m_joint = max(v["sign_flip_test"]["p"] for v in memory_contrasts.values())
    r_joint = max(r_live_test["p_two_sided"],
                  *(v["p_two_sided"] for v in r_control_contrasts.values()))
    live_effect_mean = mean_vector([effects["live"][b] for b in blocks])
    split = len(blocks) // 2
    first_half = mean_vector([effects["live"][b] for b in blocks[:split]])
    second_half = mean_vector([effects["live"][b] for b in blocks[split:]])
    return {
        "sessions": len(family_rows), "matched_blocks": len(blocks),
        "initial_source_state_match_rate": 1.0,
        "matched_final_intervention_rate": 1.0,
        "conditions": conditions,
        "P_persistent_state": {
            "persistence_mode": "native same-process continuity through an 8-unit no-input pause; no checkpoint used before held-out probe",
            "native_state_group_distances_live_vs_reset": p_group_summary,
            "pre_pause_state_live_minus_reset": p_state_pre_test,
            "post_pause_state_live_minus_controls": p_state_control_tests,
            "held_out_probe_output_live_minus_controls": output_contrasts,
            "post_to_pre_state_contrast_norm_ratio": bootstrap_mean(retention_ratios, seed=75104),
            "joint_p_unadjusted": p_joint,
        },
        "M_memory_of_interaction": {
            "held_out_probe_memory_task": "predict randomized initial cue zone from the source-native output to the same post-pause probe; leave-one-block-out",
            "contrasts": memory_contrasts,
            "joint_p_unadjusted": m_joint,
        },
        "R_reproducible_intervention_response": {
            "active_sham_response_in_live": r_live_test,
            "active_sham_effect_live_minus_controls": r_control_contrasts,
            "split_half_direction_cosine": cosine(first_half, second_half),
            "mean_effect_vector_norm": math.sqrt(sum(x * x for x in live_effect_mean)),
            "post_pause_output_live_minus_controls": output_contrasts,
            "joint_p_unadjusted": r_joint,
        },
        "inference_unit": "matched fresh source-session block; repeated turns and counterfactual branches are nested",
        "source_native_state_channels": sorted(p_group_dists),
    }


def holm_adjust(p_values):
    """Holm family-wise adjustment, preserving the supplied key names."""
    ordered = sorted(p_values.items(), key=lambda item: item[1])
    m = len(ordered)
    adjusted = {}
    running = 0.0
    for rank, (key, p_value) in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * float(p_value)))
        adjusted[key] = running
    return adjusted


def classify_components(family_summaries):
    tests = {}
    for family, summary in family_summaries.items():
        for component in ("P", "M", "R"):
            section = {"P": "P_persistent_state", "M": "M_memory_of_interaction",
                       "R": "R_reproducible_intervention_response"}[component]
            tests[family + "_" + component] = summary[section]["joint_p_unadjusted"]
    adjusted = holm_adjust(tests)
    for family, summary in family_summaries.items():
        p_data = summary["P_persistent_state"]
        m_data = summary["M_memory_of_interaction"]
        r_data = summary["R_reproducible_intervention_response"]
        p_state_positive = all(v["mean_vector_norm"] > 0
                               for v in p_data["post_pause_state_live_minus_controls"].values())
        p_output_positive = all(v["mean_vector_norm"] > 0
                                for v in p_data["held_out_probe_output_live_minus_controls"].values())
        p_ok = adjusted[family + "_P"] < 0.05 and p_state_positive and p_output_positive
        m_accuracy = summary["conditions"]["live"]["history_cue_prediction"]["accuracy"]
        m_chance = summary["conditions"]["live"]["history_cue_prediction"]["chance"]
        m_directions = [v["mean"] > 0 for v in m_data["contrasts"].values()]
        m_ok = adjusted[family + "_M"] < 0.05 and m_accuracy > m_chance and all(m_directions)
        r_ok = (adjusted[family + "_R"] < 0.05 and
                r_data["active_sham_response_in_live"]["mean_vector_norm"] > 0 and
                (r_data["split_half_direction_cosine"] or 0.0) > 0)
        for component, passed in (("P", p_ok), ("M", m_ok), ("R", r_ok)):
            summary[component + "_classification"] = {
                "status": "supported_in_this_family" if passed else "not_supported_by_registered_rule",
                "holm_adjusted_joint_p": adjusted[family + "_" + component],
                "threshold": 0.05,
            }
    return adjusted


def make_block_plan(family):
    randomization_seed = RANDOMIZATION_SEED + (0 if family == "pfm" else 1)
    rng = random.Random(randomization_seed)
    plan = []
    cue_schedule = list(CUE_ZONES) * (BLOCKS // len(CUE_ZONES))
    probe_schedule = list(PROBE_ZONES) * (BLOCKS // len(PROBE_ZONES))
    rng.shuffle(cue_schedule)
    rng.shuffle(probe_schedule)
    for block in range(BLOCKS):
        control_order = [c for c in CONDITIONS if c != "live"]
        rng.shuffle(control_order)
        plan.append({"block": block,
                     "randomization_seed": randomization_seed,
                     "cue_zone": cue_schedule[block],
                     "probe_zone": probe_schedule[block],
                     "source_seed": SOURCE_SEED_START[family] + block,
                     "control_execution_order": control_order})
    return plan


def run_family(family, ledger=None):
    if Numogram.torch is None:
        raise RuntimeError("Torch unavailable; actual Amelia Numogram cannot run")
    plan = make_block_plan(family)
    rows = []
    live_schedules = {}
    live_final_actions = {}
    emitted = 0

    def preserve(row):
        nonlocal emitted
        rows.append(row)
        if ledger is not None:
            ledger.write(canonical(row) + "\n")
            emitted += 1
            if emitted % 10 == 0:
                ledger.flush()

    for item in plan:
        block = item["block"]
        live = run_adaptive_session(family, item["source_seed"], block,
                                    item["cue_zone"], item["probe_zone"], "live")
        live_schedules[block] = list(live["amelia_shadow_actions"])
        live_final_actions[block] = int(live["amelia_selected_probe"]["action"])
        live["final_probe_action_from_live_block"] = live_final_actions[block]
        live["planned_control_order"] = list(item["control_execution_order"])
        live["randomization_seed"] = item["randomization_seed"]
        preserve(live)
        if block % 10 == 9:
            print(f"{family}: live blocks {block + 1}/{BLOCKS}", flush=True)
    for item in plan:
        block = item["block"]
        donor_block = (block + 37) % BLOCKS
        donor_actions = live_schedules[donor_block]
        shuffled_actions = list(live_schedules[block])
        shuffle_rng = random.Random(RANDOMIZATION_SEED + block + (17 if family == "r7" else 0))
        original_actions = list(shuffled_actions)
        if len(set(shuffled_actions)) > 1:
            for _ in range(100):
                shuffle_rng.shuffle(shuffled_actions)
                if shuffled_actions != original_actions:
                    break
        else:
            shuffle_rng.shuffle(shuffled_actions)
        for condition in item["control_execution_order"]:
            row = run_adaptive_session(family, item["source_seed"], block,
                                       item["cue_zone"], item["probe_zone"], condition,
                                       donor_actions=donor_actions,
                                       shuffled_actions=shuffled_actions,
                                       assigned_final_action=live_final_actions[block])
            row["yoke_donor_block"] = donor_block if condition == "yoked" else None
            row["final_probe_action_from_live_block"] = live_final_actions[block]
            row["shuffled_order_changed"] = (shuffled_actions != original_actions)
            row["planned_control_order"] = list(item["control_execution_order"])
            row["randomization_seed"] = item["randomization_seed"]
            row["shuffle_randomization_seed"] = RANDOMIZATION_SEED + block + (17 if family == "r7" else 0)
            preserve(row)
        if block % 10 == 9:
            print(f"{family}: matched blocks {block + 1}/{BLOCKS}", flush=True)
    return rows


def selftest():
    """Interface smoke check only; never counted as an experimental session."""
    for family in ("pfm", "r7"):
        source = create_source(family, 999001, frozen=False)
        before = source.observe()
        active = source.apply(6, active=True)
        advanced = source.advance(1.0)
        checkpoint = source.snapshot()
        source.restore(checkpoint)
        assert len(before["activity"]) == 10
        assert len(advanced["observation"]["secondary"]) == 10
        assert isinstance(active["applied"], bool)
    if Numogram.torch is None:
        print(canonical({"status": "PASS", "kind": "source interface smoke only",
                         "actual_numogram_instantiated": False,
                         "families": ["pfm", "r7"]}))
        return
    controller = AmeliaController(123456)
    decision = controller.decide({"activity": [1] + [0] * 9,
                                  "secondary": [0] * 10, "events": [0] * 5})
    assert 0 <= decision["action"] < 10
    assert len(decision["forecasts"][str(decision["action"])]) == 10
    print(canonical({"status": "PASS", "kind": "Numogram and source interface smoke",
                     "actual_numogram_instantiated": True}))


def run(out_dir):
    if Numogram.torch is None:
        raise RuntimeError("actual Amelia Numogram needs PyTorch; no substitute is permitted")
    out_dir.mkdir(parents=True, exist_ok=True)
    start_ns = time.time_ns()
    all_rows = []
    family_summaries = {}
    raw_path = out_dir / "ADAPTIVE_ENCOUNTER_V1_RAW_2026-12-06.jsonl.gz"
    with gzip.open(raw_path, "wt", encoding="utf-8", newline="\n") as ledger:
        for family in ("pfm", "r7"):
            print(f"Starting source family: {family}", flush=True)
            rows = run_family(family, ledger=ledger)
            all_rows.extend(rows)
            print(f"Completed source family: {family}; sessions={len(rows)}", flush=True)
    for family in ("pfm", "r7"):
        family_summaries[family] = analyze_family([r for r in all_rows if r["family"] == family])
    adjusted = classify_components(family_summaries)
    for family, summary in family_summaries.items():
        (out_dir / (family + "_summary.json")).write_text(
            json.dumps(summary, sort_keys=True, indent=2) + "\n")
    full_fit = all(
        family_summaries[family][component + "_classification"]["status"] == "supported_in_this_family"
        for family in family_summaries for component in ("P", "M", "R"))
    summary = {
        "schema": "CYBERANIMISM_ADAPTIVE_ENCOUNTER_V1_RESULT",
        "AIM": AIM,
        "status": "complete",
        "interpretive_scope": "full-AIM behavioral test on two known engineered source families; not an unknown-source or Outside test",
        "not_tested": ["unknown or biological source families", "the Outside", "retrocausality", "consciousness"],
        "Amelia": "repository Numogram.TensorBasedNumogramSystem plus ProcessFieldMemory; no LLM relay",
        "AIM_fit_gate": {
            "P_persistent_state": "direct source-native state vectors and held-out post-pause behavior; uninterrupted same-process no-input pause",
            "M_memory_of_interaction": "randomized cue content scored from source-native output after common held-out probe; live contrasted with shuffled, yoked, reset, and static",
            "R_intervention_response": "active-versus-sham branches from matched source state; exact Amelia-selected intervention zone yoked across conditions; live contrasted with controls",
            "Amelia_live_participation": "real TensorBasedNumogramSystem and ProcessFieldMemory; each source output conditions the next live decision",
            "fresh_sessions": "80 matched blocks per family, five fresh source sessions per block; 800 sessions total",
            "independent_source_families": ["ProcessFieldMemory P3.11", "Cybergothic DigitWorld engine r7"],
            "fit_status": "all six AIM-fit elements directly implemented and recorded; classification still depends on registered outcome tests",
        },
        "families": family_summaries,
        "design": {"blocks_per_family": BLOCKS, "conditions": list(CONDITIONS),
                   "interactions_per_live_session": INTERACTIVE_ACTIONS,
                   "unit_of_inference": "matched seed block",
                   "matched_initial_state": "all five conditions start from independent fresh instances with the same source seed within each block",
                   "no_input_pause": PAUSE,
                   "common_held_out_probe_horizon": COMMON_PROBE_HORIZON,
                   "counterfactual_branch_horizon": COUNTERFACTUAL_HORIZON,
                   "multiple_testing": "Holm adjustment across the six family-by-component joint tests; each joint test is the maximum component-contrast p-value"},
        "cross_family_behavioral_classification": (
            "supported_for_these_two_engineered_families" if full_fit else
            "not_supported_by_registered_rule"),
        "holm_adjusted_component_p_values": adjusted,
        "source_session_count": len(all_rows),
        "started_ns": start_ns,
        "completed_ns": time.time_ns(),
        "raw_ledger_sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
    }
    (out_dir / "ADAPTIVE_ENCOUNTER_V1_SUMMARY_2026-12-06.json").write_text(
        json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print("ADAPTIVE_ENCOUNTER_V1=" + canonical(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--out", type=Path, default=ROOT / "adaptive_encounter_v1")
    args = parser.parse_args()
    if args.selftest:
        selftest()
    else:
        run(args.out)

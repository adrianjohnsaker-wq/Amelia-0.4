"""CYBERANIMISM engine_r7 development pilot; descriptive, not confirmatory."""
from __future__ import annotations
import argparse
import copy
import gzip
import hashlib
import itertools
import json
import math
import random
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from digit_world import DigitWorld
from pilot_stop_screen import create_world
from reactor import digest

SEEDS = list(range(61001, 61025))
HISTORY_ZONES = (1, 2, 4, 5)
PROBE_ZONES = (6, 7, 8, 9)
BASE_TIME = 20.0
ROUND_LENGTH = 8.0
ROUNDS = 4
WASHOUT = 8.0
PROBE_LENGTH = 20.0
FEATURE_NAMES = (
    [f"action_zone_{z}" for z in range(10)] +
    [f"move_target_{z}" for z in range(10)] +
    ["births", "infections", "deaths", "fissions", "harvests",
     "meltdowns", "reconstitutions"] +
    [f"living_zone_{z}" for z in range(10)] +
    [f"mean_energy_zone_{z}" for z in range(10)]
)


def profile(world, log_start, action_before):
    events = world.log[log_start:]
    action_delta = [int(world.zone_actions.get(z, 0) - action_before.get(z, 0))
                    for z in range(10)]
    moves = [sum(1 for e in events if e.get("event") == "move"
                 and int(e.get("target", -1)) == z) for z in range(10)]
    kinds = ("birth", "infection", "death", "fission", "field_harvest",
             "meltdown", "reconstitute")
    event_counts = [sum(1 for e in events if e.get("event") == k) for k in kinds]
    live = list(world.agents.values())
    occupancy = [sum(1 for a in live if a.zone == z) for z in range(10)]
    energy = []
    for z in range(10):
        group = [a.energy for a in live if a.zone == z]
        energy.append(float(sum(group) / len(group)) if group else 0.0)
    values = action_delta + moves + event_counts + occupancy + energy
    if len(values) != len(FEATURE_NAMES):
        raise AssertionError("feature schema mismatch")
    return [float(x) for x in values]


def choose_zone(values, fallback):
    candidates = [(values[z], z) for z in HISTORY_ZONES]
    best = max(v for v, _ in candidates)
    if best <= 0:
        return int(fallback)
    return int(min(z for v, z in candidates if v == best))


def intervene(world, zone, phase, round_index=None):
    before = float(world.resources[zone])
    world.resources[zone] = 0.0
    details = {"zone": int(zone), "prior_resource": round(before, 9),
               "post_resource": 0.0, "phase": phase}
    if round_index is not None:
        details["round"] = int(round_index)
    world.emit("research_intervention", **details)


def initial_state(seed):
    world = create_world(seed, DigitWorld)
    world.advance(until_time=BASE_TIME)
    baseline = profile(world, 0, {})
    state = copy.deepcopy(world.snapshot())
    events = copy.deepcopy(world.log)
    return {
        "state": state,
        "events": events,
        "baseline_features": baseline,
        "baseline_event_sha256": digest(events),
        "baseline_state_sha256": digest(state),
    }


def restore_initial(initial):
    return DigitWorld.restore(copy.deepcopy(initial["state"]),
                              copy.deepcopy(initial["events"]))


def run_probe_worker(payload):
    world = DigitWorld.restore(payload["state"], payload["events"])
    start = len(world.log)
    actions = dict(world.zone_actions)
    intervene(world, payload["probe_zone"], "heldout_probe")
    response_start = len(world.log)
    world.advance(until_time=float(payload["horizon"]))
    response_events = world.log[response_start:]
    return {
        "features": profile(world, start, actions),
        "response_event_sha256": digest(response_events),
        "final_state_sha256": digest(world.snapshot()),
        "response_event_count": len(response_events),
    }


def worker_main(path):
    payload = json.loads(Path(path).read_text())
    result = run_probe_worker(payload)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


def run_session(seed, initial, condition, probe_zone, history_label=None,
                schedule=None, donor_seed=None, do_checkpoint=False):
    world = restore_initial(initial)
    interaction_start = len(world.log)
    schedule_used = []
    choices = []
    next_zone = 2
    for r in range(ROUNDS):
        if condition == "live":
            zone = next_zone
            schedule_used.append(zone)
            intervene(world, zone, "closed_loop_history", r + 1)
        elif condition == "reset":
            zone = None
        else:
            zone = int(schedule[r])
            schedule_used.append(zone)
            intervene(world, zone, condition + "_history", r + 1)
        window_start = len(world.log)
        action_before = dict(world.zone_actions)
        world.advance(until_time=world.now + ROUND_LENGTH)
        window = profile(world, window_start, action_before)
        choice = choose_zone(window, zone if zone is not None else 2)
        choices.append(choice)
        if condition == "live" and r < ROUNDS - 1:
            next_zone = choice

    world.resources = [8.0] * 10
    world.emit("research_equalization", resources=[8.0] * 10)
    washout_start = len(world.log)
    washout_actions = dict(world.zone_actions)
    world.advance(until_time=world.now + WASHOUT)
    preprobe_features = profile(world, washout_start, washout_actions)

    checkpoint_state = copy.deepcopy(world.snapshot())
    checkpoint_events = copy.deepcopy(world.log)
    checkpoint_payload = {
        "state": checkpoint_state,
        "events": checkpoint_events,
        "probe_zone": int(probe_zone),
        "horizon": world.now + PROBE_LENGTH,
    }

    probe_action_before = dict(world.zone_actions)
    intervene(world, probe_zone, "heldout_probe")
    response_start = len(world.log)
    world.advance(until_time=world.now + PROBE_LENGTH)
    response_events = copy.deepcopy(world.log[response_start:])
    response_features = profile(world, response_start, probe_action_before)
    final_state_sha = digest(world.snapshot())
    checkpoint = None
    if do_checkpoint:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json",
                                         prefix="cyberanimism_r7_", delete=False) as f:
            json.dump(checkpoint_payload, f, sort_keys=True, separators=(",", ":"))
            payload_path = f.name
        try:
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--restore-worker", payload_path],
                check=True, capture_output=True, text=True, timeout=180)
            restored = json.loads(proc.stdout.strip().splitlines()[-1])
            checkpoint = {
                "feature_exact": restored["features"] == response_features,
                "response_event_hash_exact": restored["response_event_sha256"] == digest(response_events),
                "final_state_hash_exact": restored["final_state_sha256"] == final_state_sha,
                "restored_response_event_count": restored["response_event_count"],
                "uninterrupted_response_event_count": len(response_events),
            }
        finally:
            Path(payload_path).unlink(missing_ok=True)

    actual_history_label = choices[-1] if condition == "live" else None
    raw = {
        "seed": seed,
        "condition": condition,
        "history_label_for_scoring": history_label,
        "actual_history_label": actual_history_label,
        "donor_seed": donor_seed,
        "input_schedule": schedule_used,
        "history_choice_sequence": choices,
        "probe_zone": int(probe_zone),
        "events_from_interaction_onward": copy.deepcopy(world.log[interaction_start:]),
    }
    row = {
        "seed": seed,
        "condition": condition,
        "history_label": history_label if history_label is not None else actual_history_label,
        "probe_zone": int(probe_zone),
        "input_schedule": schedule_used,
        "history_choice_sequence": choices,
        "preprobe_features": preprobe_features,
        "features": response_features,
        "response_event_count": len(response_events),
        "response_event_sha256": digest(response_events),
        "preprobe_state_sha256": digest(checkpoint_state),
        "final_state_sha256": final_state_sha,
        "donor_seed": donor_seed,
        "checkpoint_restore": checkpoint,
        "baseline_features": initial["baseline_features"],
        "baseline_state_sha256": initial["baseline_state_sha256"],
        "baseline_event_sha256": initial["baseline_event_sha256"],
        "raw_record": raw,
    }
    return row


def standardized_centroid_accuracy(rows, label_key, feature_key="features"):
    valid = [r for r in rows if r.get(label_key) is not None]
    groups = sorted(set(r["seed"] for r in valid))
    labels = sorted(set(str(r[label_key]) for r in valid))
    if len(labels) < 2 or len(groups) < 4:
        return {"accuracy": None, "correct": 0, "n": len(valid),
                "classes": labels, "class_counts": dict(Counter(str(r[label_key]) for r in valid)),
                "reason": "insufficient class diversity or independent seed blocks"}
    correct = 0
    confusion = {lab: {pred: 0 for pred in labels} for lab in labels}
    for held in groups:
        train = [r for r in valid if r["seed"] != held]
        test = [r for r in valid if r["seed"] == held]
        dim = len(train[0][feature_key])
        means = [sum(r[feature_key][j] for r in train) / len(train) for j in range(dim)]
        variances = [sum((r[feature_key][j] - means[j]) ** 2 for r in train) / len(train)
                     for j in range(dim)]
        scales = [math.sqrt(v) if v > 1e-12 else 1.0 for v in variances]
        def scaled(row):
            return [(row[feature_key][j] - means[j]) / scales[j] for j in range(dim)]
        centroids = {}
        for label in labels:
            members = [r for r in train if str(r[label_key]) == label]
            if members:
                vectors = [scaled(r) for r in members]
                centroids[label] = [sum(v[j] for v in vectors) / len(vectors)
                                    for j in range(dim)]
        for row in test:
            vector = scaled(row)
            pred = min(centroids, key=lambda lab:
                       (sum((vector[j] - centroids[lab][j]) ** 2 for j in range(dim)), lab))
            actual = str(row[label_key])
            confusion[actual][pred] += 1
            correct += int(pred == actual)
    return {"accuracy": correct / len(valid), "correct": correct, "n": len(valid),
            "classes": labels, "class_counts": dict(Counter(str(r[label_key]) for r in valid)),
            "confusion": confusion, "independent_seed_blocks": len(groups)}


def permutation_null(rows, label_key, reps=500, seed=8102026):
    rng = random.Random(seed)
    labels = [r[label_key] for r in rows]
    values = []
    for _ in range(reps):
        shuffled = labels[:]
        rng.shuffle(shuffled)
        trial = [dict(r, _permuted_label=y) for r, y in zip(rows, shuffled)]
        result = standardized_centroid_accuracy(trial, "_permuted_label")
        if result["accuracy"] is not None:
            values.append(result["accuracy"])
    if not values:
        return {"repetitions": reps, "mean_accuracy": None, "p95_accuracy": None}
    values.sort()
    return {"repetitions": len(values), "mean_accuracy": sum(values) / len(values),
            "p95_accuracy": values[int(0.95 * (len(values) - 1))],
            "minimum": values[0], "maximum": values[-1]}


def make_shuffled(schedule, seed):
    unique = sorted(set(itertools.permutations(schedule)))
    alternatives = [list(x) for x in unique if list(x) != list(schedule)]
    if not alternatives:
        return list(schedule), False
    return random.Random(seed + 20261203).choice(alternatives), True


def write_outputs(rows, raw_records, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    arms = ("live", "shuffled", "yoked", "reset")
    memory = {}
    for arm in arms:
        selected = [r for r in rows if r["condition"] == arm]
        memory[arm] = standardized_centroid_accuracy(selected, "history_label")
    static_rows = [dict(r, features=r["baseline_features"])
                   for r in rows if r["condition"] == "live"]
    memory["static_baseline"] = standardized_centroid_accuracy(static_rows, "history_label")

    response = {}
    for arm in arms:
        selected = [r for r in rows if r["condition"] == arm]
        response[arm] = standardized_centroid_accuracy(selected, "probe_zone")
    live = sorted([r for r in rows if r["condition"] == "live"], key=lambda r: r["seed"])
    response["static_baseline"] = standardized_centroid_accuracy(
        [dict(r, features=r["baseline_features"]) for r in live], "probe_zone")
    response["preprobe_live"] = standardized_centroid_accuracy(
        [dict(r, features=r["preprobe_features"]) for r in live], "probe_zone")
    probe_order = list(PROBE_ZONES)
    by_zone = {z: [r for r in live if r["probe_zone"] == z] for z in probe_order}
    yoked_rows = []
    for zone_i, zone in enumerate(probe_order):
        donor_zone = probe_order[(zone_i + 1) % len(probe_order)]
        donors = by_zone[donor_zone]
        recipients = by_zone[zone]
        for i, recipient in enumerate(recipients):
            donor = donors[i % len(donors)]
            yoked_rows.append(dict(recipient, features=donor["features"],
                                   _yoked_donor_seed=donor["seed"]))
    response["yoked_response_stream"] = standardized_centroid_accuracy(yoked_rows, "probe_zone")
    response["shuffled_label_null"] = permutation_null(live, "probe_zone")

    checkpoint_rows = [r["checkpoint_restore"] for r in rows
                       if r["condition"] == "live" and r["checkpoint_restore"] is not None]
    summary = {
        "schema": "CYBERANIMISM_ENGINE_R7_PILOT_V1",
        "status": "development_pilot_complete",
        "source_family": "cybergothic_engine_r7_digit_ecology",
        "source_character": "known engineered simulator; not an unknown biological or external source",
        "seed_range": [min(SEEDS), max(SEEDS)],
        "seed_blocks": len(SEEDS),
        "sessions": len(rows),
        "paired_arms": list(arms),
        "feature_names": FEATURE_NAMES,
        "P_checkpoint_restore": {
            "sessions": len(checkpoint_rows),
            "feature_exact": sum(bool(x["feature_exact"]) for x in checkpoint_rows),
            "response_event_hash_exact": sum(bool(x["response_event_hash_exact"]) for x in checkpoint_rows),
            "final_state_hash_exact": sum(bool(x["final_state_hash_exact"]) for x in checkpoint_rows),
            "interpretation": "Harness-mediated checkpoint reproducibility; not native persistence."
        },
        "M_self_history_choice_decoding": memory,
        "R_heldout_probe_decoding": response,
        "analysis_unit": "seed block; all arms from one seed are paired and grouped in cross-validation",
        "randomized_probe_class_counts": dict(Counter(str(r["probe_zone"]) for r in live)),
        "unique_live_history_schedules": len({tuple(r["input_schedule"]) for r in live}),
        "unique_live_history_labels": dict(Counter(str(r["history_label"]) for r in live)),
        "shuffled_histories_changed": sum(1 for r in rows
             if r["condition"] == "shuffled" and r.get("shuffled_changed")),
        "interpretation_limit": "Pilot feasibility only. No confirmatory p-value, agentic-information classification, consciousness claim, or Outside claim."
    }
    summary_path = out_dir / "CYBERANIMISM_ENGINE_R7_PILOT_2026-12-03.json"
    summary_path.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    raw_path = out_dir / "CYBERANIMISM_ENGINE_R7_RAW_2026-12-03.jsonl.gz"
    with raw_path.open("wb") as raw_file:
        with gzip.GzipFile(filename="", fileobj=raw_file, mode="wb", mtime=0) as zipped:
            for row in raw_records:
                zipped.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
    return summary_path, raw_path, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="experiments/cyberanimism_aim/engine_r7_pilot")
    parser.add_argument("--restore-worker")
    args = parser.parse_args()
    if args.restore_worker:
        worker_main(args.restore_worker)
        return
    out_dir = Path(args.out)
    rng = random.Random(20261203)
    probes = list(PROBE_ZONES) * (len(SEEDS) // len(PROBE_ZONES))
    rng.shuffle(probes)
    probe_for = dict(zip(SEEDS, probes))
    initials = {seed: initial_state(seed) for seed in SEEDS}
    rows = []
    raw_records = []
    live_by_seed = {}
    for seed in SEEDS:
        row = run_session(seed, initials[seed], "live", probe_for[seed], do_checkpoint=True)
        row["history_label"] = row["history_choice_sequence"][-1]
        row["probe_zone"] = probe_for[seed]
        live_by_seed[seed] = row
        rows.append(row)
        raw_records.append(row["raw_record"])
        print("live", seed, "probe", probe_for[seed], flush=True)

    for i, seed in enumerate(SEEDS):
        live_schedule = live_by_seed[seed]["input_schedule"]
        shuffled, changed = make_shuffled(live_schedule, seed)
        donor_seed = SEEDS[(i + 1) % len(SEEDS)]
        yoked_schedule = live_by_seed[donor_seed]["input_schedule"]
        label = live_by_seed[seed]["history_label"]
        for condition, schedule, donor in (
            ("shuffled", shuffled, seed),
            ("yoked", yoked_schedule, donor_seed),
            ("reset", None, None),
        ):
            row = run_session(seed, initials[seed], condition, probe_for[seed],
                              history_label=label, schedule=schedule, donor_seed=donor)
            row["shuffled_changed"] = changed if condition == "shuffled" else None
            rows.append(row)
            raw_records.append(row["raw_record"])
        print("controls", seed, flush=True)

    summary_path, raw_path, summary = write_outputs(rows, raw_records, out_dir)
    raw_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    summary["raw_ledger_sha256"] = raw_hash
    summary_path.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "status": summary["status"],
        "seed_blocks": summary["seed_blocks"],
        "sessions": summary["sessions"],
        "P_checkpoint_restore": summary["P_checkpoint_restore"],
        "M_live": summary["M_self_history_choice_decoding"]["live"],
        "R_live": summary["R_heldout_probe_decoding"]["live"],
        "summary": str(summary_path),
        "raw": str(raw_path),
        "raw_sha256": raw_hash,
    }, sort_keys=True))


if __name__ == "__main__":
    main()

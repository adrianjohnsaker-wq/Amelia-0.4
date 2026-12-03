"""CYBERANIMISM engine_r7 V2 development pilot.

AIM — To test whether an information pattern has persistent state, memory of interaction, and a reproducible response to intervention beyond static, shuffled or yoked controls, across fresh sessions and independent source families.
"""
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

ENGINE_DIR = Path(__file__).resolve().parents[1] / "cybergothic" / "engine_r7"
sys.path.insert(0, str(ENGINE_DIR))
from digit_world import DigitWorld
from pilot_stop_screen import create_world
from reactor import digest

SEEDS = list(range(62101, 62165))
HISTORY_ZONES = (1, 2, 4, 5)
PROBE_ZONES = (6, 7, 8, 9)
BASE_TIME = 20.0
ROUND_LENGTH = 8.0
WASHOUT = 8.0
PROBE_BINS = 4
PROBE_BIN_LENGTH = 5.0
HISTORIES = (
    (1, 2, 4, 5), (2, 4, 5, 1), (4, 5, 1, 2), (5, 1, 2, 4),
    (1, 5, 4, 2), (2, 1, 5, 4), (4, 2, 1, 5), (5, 4, 2, 1),
)
HISTORY_IDS = {tuple(x): i for i, x in enumerate(HISTORIES)}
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
    living = list(world.agents.values())
    occupancy = [sum(1 for a in living if a.zone == z) for z in range(10)]
    energy = []
    for z in range(10):
        group = [a.energy for a in living if a.zone == z]
        energy.append(float(sum(group) / len(group)) if group else 0.0)
    values = action_delta + moves + event_counts + occupancy + energy
    if len(values) != len(FEATURE_NAMES):
        raise AssertionError("feature schema mismatch")
    return [float(x) for x in values]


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
    return {
        "state": copy.deepcopy(world.snapshot()),
        "events": copy.deepcopy(world.log),
        "baseline_features": baseline,
        "baseline_event_sha256": digest(world.log),
        "baseline_state_sha256": digest(world.snapshot()),
    }


def run_history(seed, initial, condition, assigned_schedule, donor_schedule=None,
                donor_seed=None):
    world = DigitWorld.restore(copy.deepcopy(initial["state"]),
                               copy.deepcopy(initial["events"]))
    start_interaction = len(world.log)
    actions = dict(world.zone_actions)
    if condition == "live":
        schedule = list(assigned_schedule)
    elif condition == "shuffled":
        schedule = list(assigned_schedule[1:]) + [assigned_schedule[0]]
    elif condition == "yoked":
        schedule = list(donor_schedule)
    elif condition == "reset":
        schedule = []
    else:
        raise ValueError(condition)

    round_features = []
    if condition == "reset":
        world.advance(until_time=world.now + ROUND_LENGTH * len(HISTORY_ZONES))
        round_features.append(profile(world, start_interaction, actions))
    else:
        for i, zone in enumerate(schedule):
            intervene(world, zone, condition + "_history", i + 1)
            window_start = len(world.log)
            actions = dict(world.zone_actions)
            world.advance(until_time=world.now + ROUND_LENGTH)
            round_features.append(profile(world, window_start, actions))

    world.resources = [8.0] * 10
    world.emit("research_equalization", resources=[8.0] * 10)
    wash_start = len(world.log)
    actions = dict(world.zone_actions)
    world.advance(until_time=world.now + WASHOUT)
    preprobe = profile(world, wash_start, actions)
    checkpoint_state = copy.deepcopy(world.snapshot())
    checkpoint_events = copy.deepcopy(world.log)
    actual_id = HISTORY_IDS[tuple(schedule)] if schedule else None
    return {
        "seed": seed,
        "condition": condition,
        "assigned_history_id": HISTORY_IDS[tuple(assigned_schedule)],
        "actual_history_id": actual_id,
        "schedule": schedule,
        "donor_seed": donor_seed,
        "round_features": round_features,
        "preprobe_features": preprobe,
        "preprobe_state": checkpoint_state,
        "preprobe_events": checkpoint_events,
        "preprobe_state_sha256": digest(checkpoint_state),
        "interaction_event_sha256": digest(world.log[start_interaction:]),
        "raw_history_events": copy.deepcopy(world.log[start_interaction:]),
        "baseline_features": initial["baseline_features"],
    }


def probe_from_checkpoint(state, events, probe_zone, active):
    world = DigitWorld.restore(copy.deepcopy(state), copy.deepcopy(events))
    if active:
        intervene(world, probe_zone, "heldout_active_probe")
    else:
        world.emit("research_intervention_sham", zone=int(probe_zone),
                   phase="heldout_sham_probe")
    response_start = len(world.log)
    bin_features = []
    for _ in range(PROBE_BINS):
        log_start = len(world.log)
        actions = dict(world.zone_actions)
        world.advance(until_time=world.now + PROBE_BIN_LENGTH)
        bin_features.append(profile(world, log_start, actions))
    response_events = world.log[response_start:]
    return {
        "features": [x for row in bin_features for x in row],
        "bin_features": bin_features,
        "response_event_sha256": digest(response_events),
        "final_state_sha256": digest(world.snapshot()),
        "response_event_count": len(response_events),
        "raw_response_events": copy.deepcopy(response_events),
    }


def worker_main(path):
    payload = json.loads(Path(path).read_text())
    result = probe_from_checkpoint(payload["state"], payload["events"],
                                   payload["probe_zone"], payload["active"])
    print(json.dumps({k: result[k] for k in (
        "features", "response_event_sha256", "final_state_sha256",
        "response_event_count")}, sort_keys=True, separators=(",", ":")))


def run_probe(history, probe_zone, active, checkpoint_check=False):
    result = probe_from_checkpoint(history["preprobe_state"],
                                   history["preprobe_events"],
                                   probe_zone, active)
    checkpoint = None
    if checkpoint_check:
        payload = {
            "state": history["preprobe_state"],
            "events": history["preprobe_events"],
            "probe_zone": probe_zone,
            "active": active,
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json",
                                         prefix="cyberanimism_r7_v2_", delete=False) as f:
            json.dump(payload, f, sort_keys=True, separators=(",", ":"))
            payload_path = f.name
        try:
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()),
                 "--restore-worker", payload_path],
                check=True, capture_output=True, text=True, timeout=180)
            restored = json.loads(proc.stdout.strip().splitlines()[-1])
            checkpoint = {
                "feature_exact": restored["features"] == result["features"],
                "response_event_hash_exact":
                    restored["response_event_sha256"] == result["response_event_sha256"],
                "final_state_hash_exact":
                    restored["final_state_sha256"] == result["final_state_sha256"],
            }
        finally:
            Path(payload_path).unlink(missing_ok=True)
    result["checkpoint_restore"] = checkpoint
    return result


def standardized_centroid_accuracy(rows, label_key, feature_key="features",
                                   group_key="seed"):
    valid = [r for r in rows if r.get(label_key) is not None]
    groups = sorted(set(r[group_key] for r in valid))
    labels = sorted(set(str(r[label_key]) for r in valid))
    if len(labels) < 2 or len(groups) < 8:
        return {"accuracy": None, "correct": 0, "n": len(valid),
                "classes": labels,
                "class_counts": dict(Counter(str(r[label_key]) for r in valid)),
                "reason": "insufficient class diversity or independent seed blocks"}
    correct = 0
    confusion = {lab: {pred: 0 for pred in labels} for lab in labels}
    for held in groups:
        train = [r for r in valid if r[group_key] != held]
        test = [r for r in valid if r[group_key] == held]
        dim = len(train[0][feature_key])
        means = [sum(r[feature_key][j] for r in train) / len(train)
                 for j in range(dim)]
        variances = [sum((r[feature_key][j] - means[j]) ** 2 for r in train)
                     / len(train) for j in range(dim)]
        scales = [math.sqrt(v) if v > 1e-12 else 1.0 for v in variances]
        def scaled(row):
            return [(row[feature_key][j] - means[j]) / scales[j]
                    for j in range(dim)]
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
                       (sum((vector[j] - centroids[lab][j]) ** 2
                            for j in range(dim)), lab))
            actual = str(row[label_key])
            confusion[actual][pred] += 1
            correct += int(pred == actual)
    return {"accuracy": correct / len(valid), "correct": correct, "n": len(valid),
            "classes": labels,
            "class_counts": dict(Counter(str(r[label_key]) for r in valid)),
            "confusion": confusion, "independent_seed_blocks": len(groups)}


def permutation_null(rows, label_key, reps=500, seed=8122026):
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


def vector_cosine(a, b):
    aa = math.sqrt(sum(x*x for x in a))
    bb = math.sqrt(sum(x*x for x in b))
    if aa <= 1e-12 or bb <= 1e-12:
        return 0.0
    return sum(x*y for x, y in zip(a, b)) / (aa*bb)


def response_reproducibility(rows, scales):
    output = {}
    zones = sorted(set(r["probe_zone"] for r in rows))
    for zone in zones:
        selected = [r for r in rows if r["probe_zone"] == zone]
        deltas = []
        for row in selected:
            d = [(a-b)/scales[j] for j, (a,b) in
                 enumerate(zip(row["active_features"], row["sham_features"]))]
            deltas.append(d)
        leave_one_out = []
        for i, d in enumerate(deltas):
            peers = [x for j,x in enumerate(deltas) if j != i]
            mean = [sum(x[k] for x in peers)/len(peers) for k in range(len(d))]
            leave_one_out.append(vector_cosine(d, mean))
        mean_delta = [sum(x[k] for x in deltas)/len(deltas)
                      for k in range(len(deltas))]
        output[str(zone)] = {
            "paired_seed_blocks": len(selected),
            "mean_delta_rms": math.sqrt(sum(x*x for x in mean_delta)/len(mean_delta)),
            "mean_leave_one_out_directional_cosine": sum(leave_one_out)/len(leave_one_out),
        }
    return output


def analyze(histories, probes, assigned_ids, donor_ids, baseline_by_seed):
    memory = {}
    arms = ("live", "shuffled", "yoked", "reset")
    for arm in arms:
        selected = [h for h in histories if h["condition"] == arm]
        actual_rows = [dict(h, features=h["preprobe_features"],
                            target_history_id=h["actual_history_id"])
                       for h in selected if h["actual_history_id"] is not None]
        memory[arm + "_actual_received_sequence"] = standardized_centroid_accuracy(
            actual_rows, "target_history_id")
        own_rows = [dict(h, features=h["preprobe_features"],
                         target_history_id=h["assigned_history_id"])
                    for h in selected]
        memory[arm + "_assigned_own_sequence"] = standardized_centroid_accuracy(
            own_rows, "target_history_id")

    reset_rows = [dict(h, features=h["preprobe_features"],
                       target_history_id=h["assigned_history_id"])
                  for h in histories if h["condition"] == "reset"]
    static_rows = [
        {"seed": seed, "features": baseline_by_seed[seed],
         "target_history_id": assigned_ids[seed]}
        for seed in sorted(assigned_ids)
    ]
    memory["reset_own_assignment"] = standardized_centroid_accuracy(
        reset_rows, "target_history_id")
    memory["static_baseline"] = standardized_centroid_accuracy(
        static_rows, "target_history_id")
    memory["shuffle_label_null_live"] = permutation_null(
        [dict(h, features=h["preprobe_features"],
              target_history_id=h["assigned_history_id"])
         for h in histories if h["condition"] == "live"],
        "target_history_id")

    response = {}
    for arm in arms:
        pairs = [p for p in probes if p["condition"] == arm]
        rows = []
        for p in pairs:
            rows.append({"seed": p["seed"], "features": p["active_features"],
                         "probe_status": "active"})
            rows.append({"seed": p["seed"], "features": p["sham_features"],
                         "probe_status": "sham"})
        response[arm + "_active_vs_sham"] = standardized_centroid_accuracy(
            rows, "probe_status")
        response[arm + "_randomized_probe_zone_active"] = standardized_centroid_accuracy(
            [{"seed": p["seed"], "features": p["active_features"],
              "probe_zone": p["probe_zone"]} for p in pairs],
            "probe_zone")
        sham_scales = []
        for p in pairs:
            sham_scales.append(p["sham_features"])
        dim = len(sham_scales[0]) if sham_scales else 1
        means = [sum(v[j] for v in sham_scales)/len(sham_scales)
                 for j in range(dim)] if sham_scales else [0.0]*dim
        variances = [sum((v[j]-means[j])**2 for v in sham_scales)/len(sham_scales)
                     for j in range(dim)] if sham_scales else [1.0]*dim
        scales = [math.sqrt(v) if v > 1e-12 else 1.0 for v in variances]
        response[arm + "_paired_response_reproducibility"] = response_reproducibility(
            pairs, scales)
        live_pairs = [p for p in pairs if arm == "live"]
        response[arm + "_active_vs_sham_label_null"] = permutation_null(
            [{"seed": p["seed"], "features": p["active_features"],
              "probe_status": "active"} for p in pairs] +
            [{"seed": p["seed"], "features": p["sham_features"],
              "probe_status": "sham"} for p in pairs],
            "probe_status")
    checkpoint_rows = [p["checkpoint_restore"] for p in probes
                       if p["condition"] == "live"
                       and p["checkpoint_restore"] is not None]
    return {
        "M_history_memory": memory,
        "R_intervention_response": response,
        "P_checkpoint_restore": {
            "sessions": len(checkpoint_rows),
            "feature_exact": sum(bool(x["feature_exact"]) for x in checkpoint_rows),
            "response_event_hash_exact":
                sum(bool(x["response_event_hash_exact"]) for x in checkpoint_rows),
            "final_state_hash_exact":
                sum(bool(x["final_state_hash_exact"]) for x in checkpoint_rows),
            "interpretation":
                "Harness-mediated checkpoint reproducibility across a fresh Python process; not native persistence."
        }
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="experiments/cyberanimism_aim/engine_r7_v2")
    parser.add_argument("--restore-worker")
    args = parser.parse_args()
    if args.restore_worker:
        worker_main(args.restore_worker)
        return

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261204)
    assignments = list(HISTORIES) * (len(SEEDS)//len(HISTORIES))
    rng.shuffle(assignments)
    assigned = dict(zip(SEEDS, assignments))
    assigned_ids = {s: HISTORY_IDS[tuple(seq)] for s, seq in assigned.items()}
    probes = list(PROBE_ZONES) * (len(SEEDS)//len(PROBE_ZONES))
    rng.shuffle(probes)
    probe_for = dict(zip(SEEDS, probes))
    initials = {seed: initial_state(seed) for seed in SEEDS}
    baseline_by_seed = {s: initials[s]["baseline_features"] for s in SEEDS}
    ordered_seeds = sorted(SEEDS)
    donor_for = {s: ordered_seeds[(i+1) % len(ordered_seeds)]
                 for i,s in enumerate(ordered_seeds)}

    histories = []
    history_by_seed_arm = {}
    for seed in SEEDS:
        donor = donor_for[seed]
        schedules = {
            "live": (assigned[seed], None, None),
            "shuffled": (assigned[seed], None, None),
            "yoked": (assigned[seed], assigned[donor], donor),
            "reset": (assigned[seed], None, None),
        }
        for arm, (own_schedule, donor_schedule, donor_seed) in schedules.items():
            h = run_history(seed, initials[seed], arm, own_schedule,
                            donor_schedule, donor_seed)
            histories.append(h)
            history_by_seed_arm[(seed, arm)] = h
        print("history", seed, flush=True)

    probes_out = []
    raw_records = []
    for seed in SEEDS:
        probe_zone = probe_for[seed]
        for arm in ("live", "shuffled", "yoked", "reset"):
            h = history_by_seed_arm[(seed, arm)]
            active = run_probe(h, probe_zone, True,
                               checkpoint_check=(arm == "live"))
            sham = run_probe(h, probe_zone, False)
            probes_out.append({
                "seed": seed, "condition": arm, "probe_zone": probe_zone,
                "assigned_history_id": h["assigned_history_id"],
                "actual_history_id": h["actual_history_id"],
                "active_features": active["features"],
                "sham_features": sham["features"],
                "active_response_event_sha256": active["response_event_sha256"],
                "sham_response_event_sha256": sham["response_event_sha256"],
                "active_final_state_sha256": active["final_state_sha256"],
                "sham_final_state_sha256": sham["final_state_sha256"],
                "checkpoint_restore": active["checkpoint_restore"],
            })
            raw_records.append({
                "seed": seed, "condition": arm,
                "assigned_history_id": h["assigned_history_id"],
                "actual_history_id": h["actual_history_id"],
                "schedule": h["schedule"], "donor_seed": h["donor_seed"],
                "probe_zone": probe_zone,
                "history_state_sha256": h["preprobe_state_sha256"],
                "interaction_event_sha256": h["interaction_event_sha256"],
                "history_round_features": h["round_features"],
                "preprobe_features": h["preprobe_features"],
                "active_features_by_bin": active["bin_features"],
                "sham_features_by_bin": sham["bin_features"],
                "active_response_event_sha256": active["response_event_sha256"],
                "sham_response_event_sha256": sham["response_event_sha256"],
                "checkpoint_restore": active["checkpoint_restore"],
                "history_events": h["raw_history_events"],
                "active_response_events": active["raw_response_events"],
                "sham_response_events": sham["raw_response_events"],
            })
        print("probes", seed, flush=True)

    # Preserve the full session ledger before running the slower classifiers.
    # If an analysis step fails, the already-completed source sessions remain auditable.
    raw_path = out_dir / "CYBERANIMISM_ENGINE_R7_V2_RAW_2026-12-03.jsonl.gz"
    with raw_path.open("wb") as raw_file:
        with gzip.GzipFile(filename="", fileobj=raw_file, mode="wb", mtime=0) as zipped:
            for row in raw_records:
                zipped.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
    raw_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()

    analysis = analyze(histories, probes_out, assigned_ids,
                       {s: assigned_ids[donor_for[s]] for s in SEEDS},
                       baseline_by_seed)
    summary = {
        "schema": "CYBERANIMISM_ENGINE_R7_V2_DEVELOPMENT_PILOT",
        "execution_repair": "fresh-seed rerun after V2 analysis reducer KeyError; endpoints unchanged",
        "status": "development_pilot_complete",
        "source_family": "cybergothic_engine_r7_digit_ecology",
        "source_character": "known engineered simulator; distinct from Amelia PFM, not an unknown biological or external source",
        "seed_range": [min(SEEDS), max(SEEDS)],
        "seed_blocks": len(SEEDS),
        "history_sessions": len(histories),
        "paired_active_sham_probe_pairs": len(probes_out),
        "total_probe_continuations": 2*len(probes_out),
        "history_ids_per_class": len(SEEDS)//len(HISTORIES),
        "history_id_counts": dict(Counter(str(x) for x in assigned_ids.values())),
        "probe_zone_counts": dict(Counter(str(x) for x in probe_for.values())),
        "history_zone_order": list(HISTORY_ZONES),
        "probe_zone_set": list(PROBE_ZONES),
        "feature_names_per_time_bin": FEATURE_NAMES,
        "probe_bins": PROBE_BINS,
        "probe_bin_length": PROBE_BIN_LENGTH,
        "conditions": ["live", "shuffled", "yoked", "reset"],
        "design_note": (
            "The V1 single action-zone memory label was non-estimable because a deterministic tie-break "
            "collapsed all 24 labels to zone 1. V2 uses balanced randomized ordered histories, all 47 "
            "predeclared behavioural channels, and paired active versus no-op sham probes. The four arms "
            "share each seed's initial checkpoint; seed is the independent cluster."
        ),
        **analysis,
        "interpretation_limit": (
            "Developmental pilot only. P is harness-mediated persistence. M estimates whether post-washout "
            "behaviour carries the received sequence beyond static/reset/yoked controls. R estimates paired "
            "active-versus-sham response and cross-seed repeatability. No confirmatory test, agentic-information "
            "classification, consciousness claim, Outside claim, or retrocausality claim."
        )
    }
    summary_path = out_dir / "CYBERANIMISM_ENGINE_R7_V2_2026-12-03.json"
    summary["raw_ledger_sha256"] = raw_hash
    summary_path.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "status": summary["status"], "seed_blocks": summary["seed_blocks"],
        "history_sessions": summary["history_sessions"],
        "paired_probe_pairs": summary["paired_active_sham_probe_pairs"],
        "P_checkpoint_restore": summary["P_checkpoint_restore"],
        "M_live": summary["M_history_memory"]["live_actual_received_sequence"],
        "R_live": summary["R_intervention_response"]["live_active_vs_sham"],
        "raw_sha256": raw_hash, "summary": str(summary_path), "raw": str(raw_path),
    }, sort_keys=True))


if __name__ == "__main__":
    main()


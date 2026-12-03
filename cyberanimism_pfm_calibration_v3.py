#!/usr/bin/env python3
"""ProcessFieldMemory behavioral assay calibration; not a confirmatory study.

Each source-session uses a fresh Python process for each matched condition.
Scored outputs are public current_zone_profile vectors only. State hashes and
counters are provenance, never response features.
"""
import copy
import hashlib
import json
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PFM = ROOT / "ProcessFieldMemory.py"
SESSIONS = 32
N_CLASSES = 8
PROBE_MAP = [(z, (z + 2) % 10) for z in range(8)]
PROBE_SET = set(PROBE_MAP)
HISTORY_LENGTH = 8


def run_child(request):
    proc = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--worker"],
        input=json.dumps(request, separators=(",", ":")),
        text=True, capture_output=True, check=True,
    )
    return json.loads(proc.stdout)


def worker():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ProcessFieldMemory", str(PFM))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    request = json.loads(sys.stdin.read())
    initial = request.get("restore_state")
    if initial is not None:
        module._STATE = copy.deepcopy(initial)
    else:
        module._STATE = {
            "invocation": 0,
            "tensor": [[0.0 for _ in range(10)] for _ in range(10)],
            "transition_counts": {},
            "last_transition": None,
        }

    def apply(event):
        payload = {
            "transition": {"from": int(event[0]), "to": int(event[1])},
            "event_plan": {"event_type": "CALIBRATION"},
        }
        return json.loads(module.amelia_event(json.dumps(payload, sort_keys=True)))

    history_profiles = []
    for event in request.get("history", []):
        result = apply(event)
        history_profiles.append(result["current_zone_profile"])
    baseline = (
        history_profiles[-1]
        if history_profiles
        else module._profile(module._STATE["tensor"])
    )
    checkpoint = copy.deepcopy(module._STATE)

    branch_profiles = []
    branch_repeats = []
    for branch in request.get("branches", []):
        module._STATE = copy.deepcopy(checkpoint)
        result = None
        for event in branch:
            result = apply(event)
        branch_profiles.append(
            result["current_zone_profile"] if result else baseline
        )
        module._STATE = copy.deepcopy(checkpoint)
        repeated = None
        for event in branch:
            repeated = apply(event)
        branch_repeats.append(
            repeated["current_zone_profile"] if repeated else baseline
        )

    result = {
        "baseline": baseline,
        "checkpoint": checkpoint,
        "branches": branch_profiles,
        "branch_repeats": branch_repeats,
        "state_digest": hashlib.sha256(json.dumps(
            checkpoint, sort_keys=True, separators=(",", ":")
        ).encode()).hexdigest(),
    }
    print(json.dumps(result, separators=(",", ":")))


def l2(a, b):
    return math.sqrt(sum((float(x) - float(y)) ** 2 for x, y in zip(a, b)))


def nearest_centroid(train_x, train_y, x):
    classes = sorted(set(train_y))
    centers = {
        c: [
            sum(float(row[k]) for row, label in zip(train_x, train_y) if label == c)
            / sum(label == c for label in train_y)
            for k in range(len(x))
        ]
        for c in classes
    }
    return min(classes, key=lambda c: (l2(x, centers[c]), c))


def session_accuracy(features, labels):
    correct = 0
    for i, x in enumerate(features):
        train_x = [features[j] for j in range(len(features)) if j != i]
        train_y = [labels[j] for j in range(len(labels)) if j != i]
        correct += nearest_centroid(train_x, train_y, x) == labels[i]
    return {"correct": correct, "n": len(labels), "accuracy": correct / len(labels)}


def grouped_intervention_accuracy(session_features, session_labels):
    correct = 0
    n = 0
    for held in range(len(session_features)):
        train_x, train_y = [], []
        for s, rows in enumerate(session_features):
            if s == held:
                continue
            train_x.extend(rows)
            train_y.extend(session_labels[s])
        for x, label in zip(session_features[held], session_labels[held]):
            correct += nearest_centroid(train_x, train_y, x) == label
            n += 1
    return {"correct": correct, "n": n, "accuracy": correct / n}


def matrix_for_probe_order(response, order):
    return {probe_id: response[position] for position, probe_id in enumerate(order)}


def flatten_by_probe(response, order):
    mapping = matrix_for_probe_order(response, order)
    return [value for probe_id in range(len(PROBE_MAP)) for value in mapping[probe_id]]


def delta_rows(profiles, baseline):
    return [[float(x) - float(b) for x, b in zip(row, baseline)] for row in profiles]


def make_history(session, class_id):
    rng = random.Random(940_000 + session)
    anchor = (class_id, (class_id + 5) % 10)
    events = [anchor, anchor]
    while len(events) < HISTORY_LENGTH:
        event = (rng.randrange(10), rng.randrange(10))
        if event not in PROBE_SET and event != anchor:
            events.append(event)
    rng.shuffle(events)
    return events


def main():
    rng = random.Random(20261203)
    histories = [make_history(s, s % N_CLASSES) for s in range(SESSIONS)]
    probe_orders = []
    live_rows, restored_rows, blank_rows = [], [], []
    shuffled_rows, yoked_rows = [], []
    session_records = []

    for s, history in enumerate(histories):
        class_id = s % N_CLASSES
        order = list(range(len(PROBE_MAP)))
        rng.shuffle(order)
        probe_orders.append(order)
        branches = [[PROBE_MAP[i]] for i in order]

        live = run_child({"history": history, "branches": branches})
        restored = run_child({
            "restore_state": live["checkpoint"],
            "branches": branches,
        })
        blank = run_child({"branches": branches})

        shuffled_history = history[:]
        random.Random(31_000 + s).shuffle(shuffled_history)
        shuffled = run_child({"history": shuffled_history, "branches": branches})
        yoke_index = (s + 1) % SESSIONS
        yoked = run_child({
            "history": histories[yoke_index],
            "branches": branches,
        })

        live_delta = delta_rows(live["branches"], live["baseline"])
        restored_delta = delta_rows(restored["branches"], restored["baseline"])
        blank_delta = delta_rows(blank["branches"], blank["baseline"])
        shuffled_delta = delta_rows(shuffled["branches"], shuffled["baseline"])
        yoked_delta = delta_rows(yoked["branches"], yoked["baseline"])

        live_rows.append({
            "state": live["baseline"],
            "post": live["branches"],
            "delta_ordered": live_delta,
            "post_by_probe": flatten_by_probe(live["branches"], order),
            "delta_by_probe": flatten_by_probe(live_delta, order),
        })
        restored_rows.append({
            "state": restored["baseline"],
            "post": restored["branches"],
            "delta_ordered": restored_delta,
            "post_by_probe": flatten_by_probe(restored["branches"], order),
            "delta_by_probe": flatten_by_probe(restored_delta, order),
        })
        blank_rows.append({
            "state": blank["baseline"],
            "post": blank["branches"],
            "delta_ordered": blank_delta,
            "post_by_probe": flatten_by_probe(blank["branches"], order),
            "delta_by_probe": flatten_by_probe(blank_delta, order),
        })
        shuffled_rows.append({
            "state": shuffled["baseline"],
            "post": shuffled["branches"],
            "delta_ordered": shuffled_delta,
            "post_by_probe": flatten_by_probe(shuffled["branches"], order),
            "delta_by_probe": flatten_by_probe(shuffled_delta, order),
        })
        yoked_rows.append({
            "state": yoked["baseline"],
            "post": yoked["branches"],
            "delta_ordered": yoked_delta,
            "post_by_probe": flatten_by_probe(yoked["branches"], order),
            "delta_by_probe": flatten_by_probe(yoked_delta, order),
        })

        restore_error = max(
            abs(float(a) - float(b))
            for ra, rb in zip(live["branches"], restored["branches"])
            for a, b in zip(ra, rb)
        )
        repeat_error = max(
            abs(float(a) - float(b))
            for ra, rb in zip(live["branches"], live["branch_repeats"])
            for a, b in zip(ra, rb)
        )
        blank_distance = sum(
            l2(a, b) for a, b in zip(live["branches"], blank["branches"])
        ) / len(PROBE_MAP)
        session_records.append({
            "session": s,
            "history_class": class_id,
            "yoked_source_session": yoke_index,
            "yoked_history_class": yoke_index % N_CLASSES,
            "history": history,
            "probe_order": order,
            "live_baseline_profile": live["baseline"],
            "shuffled_baseline_profile": shuffled["baseline"],
            "yoked_baseline_profile": yoked["baseline"],
            "checkpoint_restore_max_abs_error": restore_error,
            "same_checkpoint_probe_repeat_max_abs_error": repeat_error,
            "blank_restart_mean_profile_distance": blank_distance,
            "checkpoint_digest": live["state_digest"],
        })

    history_labels = [s % N_CLASSES for s in range(SESSIONS)]
    yoked_labels = [((s + 1) % SESSIONS) % N_CLASSES for s in range(SESSIONS)]
    static_rows = [
        {
            "state": live_rows[s]["state"],
            "post_by_probe": live_rows[s]["state"] * len(PROBE_MAP),
            "delta_by_probe": [0.0] * (10 * len(PROBE_MAP)),
        }
        for s in range(SESSIONS)
    ]

    memory = {
        "history_state_profile": {
            "live": session_accuracy([r["state"] for r in live_rows], history_labels),
            "shuffled": session_accuracy([r["state"] for r in shuffled_rows], history_labels),
            "yoked_actual_history_label": session_accuracy([r["state"] for r in yoked_rows], yoked_labels),
            "yoked_recipient_label": session_accuracy([r["state"] for r in yoked_rows], history_labels),
            "reset": session_accuracy([r["state"] for r in blank_rows], history_labels),
        },
        "heldout_response_profile": {
            "live": session_accuracy([r["post_by_probe"] for r in live_rows], history_labels),
            "shuffled": session_accuracy([r["post_by_probe"] for r in shuffled_rows], history_labels),
            "yoked_actual_history_label": session_accuracy([r["post_by_probe"] for r in yoked_rows], yoked_labels),
            "yoked_recipient_label": session_accuracy([r["post_by_probe"] for r in yoked_rows], history_labels),
            "reset": session_accuracy([r["post_by_probe"] for r in blank_rows], history_labels),
            "static": session_accuracy([r["post_by_probe"] for r in static_rows], history_labels),
        },
        "history_modulated_response_delta": {
            "live": session_accuracy([r["delta_by_probe"] for r in live_rows], history_labels),
            "shuffled": session_accuracy([r["delta_by_probe"] for r in shuffled_rows], history_labels),
            "yoked_actual_history_label": session_accuracy([r["delta_by_probe"] for r in yoked_rows], yoked_labels),
            "yoked_recipient_label": session_accuracy([r["delta_by_probe"] for r in yoked_rows], history_labels),
            "reset": session_accuracy([r["delta_by_probe"] for r in blank_rows], history_labels),
            "static": session_accuracy([r["delta_by_probe"] for r in static_rows], history_labels),
        },
    }

    # True condition: output from each session is paired to that session's randomized
    # intervention IDs. Shuffled breaks response pairing within a session. Yoked
    # transfers another session's ordered response stream to the current schedule.
    true_labels = [order[:] for order in probe_orders]
    shuffled_labels = []
    for s, order in enumerate(probe_orders):
        labels = order[:]
        random.Random(51_000 + s).shuffle(labels)
        shuffled_labels.append(labels)
    yoked_features = [
        live_rows[(s + 1) % SESSIONS]["delta_ordered"]
        for s in range(SESSIONS)
    ]
    static_features = [
        [[0.0] * 10 for _ in order]
        for order in probe_orders
    ]
    intervention = {
        "live": grouped_intervention_accuracy(
            [r["delta_ordered"] for r in live_rows], true_labels
        ),
        "restored": grouped_intervention_accuracy(
            [r["delta_ordered"] for r in restored_rows], true_labels
        ),
        "reset": grouped_intervention_accuracy(
            [r["delta_ordered"] for r in blank_rows], true_labels
        ),
        "shuffled_pairing": grouped_intervention_accuracy(
            [r["delta_ordered"] for r in live_rows], shuffled_labels
        ),
        "yoked_response_stream": grouped_intervention_accuracy(
            yoked_features, true_labels
        ),
        "static": grouped_intervention_accuracy(
            static_features, true_labels
        ),
    }

    result = {
        "schema": "CYBERANIMISM_PFM_CALIBRATION_V3",
        "status": "calibration only; not a confirmatory cyberanimism result",
        "source_family": {
            "name": "Amelia ProcessFieldMemory.py (P3.11 integration assay)",
            "source_sha256": hashlib.sha256(PFM.read_bytes()).hexdigest(),
            "declared_persistence_scope": "python_process_session",
        },
        "design": {
            "fresh_source_sessions": SESSIONS,
            "history_classes": N_CLASSES,
            "heldout_intervention_bank": PROBE_MAP,
            "events_per_history": HISTORY_LENGTH,
            "scored_features": [
                "public current_zone_profile",
                "profile change relative to the pre-probe history state",
            ],
            "controls": [
                "blank reset",
                "dose-preserving shuffled history",
                "yoked history",
                "static response",
                "within-session shuffled intervention-response pairing",
                "cross-session yoked response stream",
            ],
            "restart": "new Python process; explicit state restore versus blank import",
            "cross_validation": "leave one source-session out; intervention decoding groups all probes by session",
        },
        "P_persistent_state": {
            "checkpoint_restore_exact_sessions": sum(
                x["checkpoint_restore_max_abs_error"] <= 1e-12 for x in session_records
            ),
            "repeated_probe_exact_sessions": sum(
                x["same_checkpoint_probe_repeat_max_abs_error"] <= 1e-12 for x in session_records
            ),
            "n_sessions": SESSIONS,
            "blank_restart_mean_distance": sum(
                x["blank_restart_mean_profile_distance"] for x in session_records
            ) / SESSIONS,
            "interpretation": (
                "Cold-start restoration is exact only when the experimenter restores a private state snapshot. "
                "The shipped PFM module itself is process-session local."
            ),
        },
        "M_interaction_memory": memory,
        "R_intervention_response": intervention,
        "session_records": session_records,
        "raw_features": {
            "live": live_rows,
            "restored": restored_rows,
            "blank_reset": blank_rows,
            "shuffled_history": shuffled_rows,
            "yoked_history": yoked_rows,
            "static": static_rows,
            "randomized_intervention_order": probe_orders,
        },
        "interpretation_limit": (
            "This known, hand-engineered module calibrates the measurement. "
            "It is not an independent unknown source and does not establish consciousness or the Outside."
        ),
    }
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":"))
    result["result_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    out = ROOT / "CYBERANIMISM_PFM_CALIBRATION_2026-12-03.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "output": str(out),
        "P": result["P_persistent_state"],
        "M": result["M_interaction_memory"],
        "R": result["R_intervention_response"],
        "result_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker()
    else:
        main()

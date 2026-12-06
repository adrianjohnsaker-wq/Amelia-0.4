#!/usr/bin/env python3
"""Fresh-seed AQ–Numogram / DigitWorld development assay.

This is a one-family component assay. It does not claim a full AIM classification.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_DIR = ROOT / "experiments" / "cybergothic" / "engine_r7"
P316_DIR = ROOT / "experiments" / "p316"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(P316_DIR))
sys.path.insert(0, str(ENGINE_DIR))

from FullNumogram import FULL_NUMOGRAM_GATES
from DynamicNumogram import DynamicNumogramProcess
from digit_world import DigitWorld
from pilot_stop_screen import create_world

AIM = (
    "AIM — To test whether an information pattern has persistent state, memory "
    "of interaction, and a reproducible response to intervention beyond static, "
    "shuffled or yoked controls, across fresh sessions and independent source families."
)

SEEDS = tuple(range(62301, 62325))
BASE_TIME = 20.0
SHOCK_PAUSE = 4.0
RECOVERY_ROUNDS = 4
ROUND_LENGTH = 4.0
WASHOUT = 8.0
RECOVERY_SHOCK_DOSE = 1.0
TRANSFER_DOSE = 0.5
DOSE_SWEEP = (0.0, 0.5, 1.0, 2.0, 4.0)
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 20261206
LETTER_VALUES = {chr(ord("A") + i): 10 + i for i in range(26)}
DIGIT_WORDS = ("ZERO", "ONE", "TWO", "THREE", "FOUR",
               "FIVE", "SIX", "SEVEN", "EIGHT", "NINE")
ARMS = ("canonical", "random_aq", "direct", "rewired",
        "yoked", "shuffled", "sham", "no_shock")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def digital_root(value: int) -> int:
    value = int(value)
    return 0 if value == 0 else 1 + ((value - 1) % 9)


def aq_value(token: str, letter_values: dict[str, int] | None = None) -> tuple[int, int]:
    token = token.upper()
    if not token or not token.isascii() or not token.isalnum():
        raise ValueError("AQ token must be nonempty ASCII letters/digits only")
    mapping = LETTER_VALUES if letter_values is None else letter_values
    total = 0
    for char in token:
        if "0" <= char <= "9":
            total += ord(char) - ord("0")
        elif char in mapping:
            total += int(mapping[char])
        else:
            raise ValueError("unsupported AQ character: " + char)
    return total, digital_root(total)


def random_letter_values(seed: int) -> dict[str, int]:
    letters = list(LETTER_VALUES)
    values = list(LETTER_VALUES.values())
    random.Random(seed).shuffle(values)
    return dict(zip(letters, values))


def dominant_zone(counts: list[int] | tuple[int, ...]) -> int:
    return min(range(10), key=lambda z: (-int(counts[z]), z))


def observe(world) -> dict[str, object]:
    counts = [0] * 10
    energy = [0.0] * 10
    for agent in world.agents.values():
        counts[int(agent.zone)] += 1
        energy[int(agent.zone)] += float(agent.energy)
    total = sum(counts)
    occupancy = [count / total for count in counts] if total else [0.0] * 10
    mean_energy = [
        energy[z] / counts[z] if counts[z] else 0.0 for z in range(10)
    ]
    return {
        "counts": counts,
        "occupancy": occupancy,
        "dominant_zone": dominant_zone(counts),
        "living": total,
        "resources": [round(float(x), 9) for x in world.resources],
        "mean_energy": [round(x, 9) for x in mean_energy],
        "actions": int(world.actions),
        "time": round(float(world.now), 9),
    }


def total_variation(left: list[float], right: list[float]) -> float:
    return 0.5 * sum(abs(float(a) - float(b)) for a, b in zip(left, right))


def graph_degrees(gates: list[dict[str, object]]) -> tuple[tuple[int, ...], tuple[int, ...], int]:
    outdegree = [0] * 10
    indegree = [0] * 10
    self_loops = 0
    for edge in gates:
        source, target = int(edge["source"]), int(edge["target"])
        outdegree[source] += 1
        indegree[target] += 1
        self_loops += int(source == target)
    return tuple(outdegree), tuple(indegree), self_loops


def rewire_graph(seed: int, swaps: int = 80) -> tuple[list[dict[str, object]], dict[str, object]]:
    gates = copy.deepcopy(FULL_NUMOGRAM_GATES)
    original_edges = {(int(g["source"]), int(g["target"])) for g in gates}
    original_degree = graph_degrees(gates)
    rng = random.Random(seed)
    accepted = 0
    attempts = 0
    while accepted < swaps and attempts < swaps * 300:
        attempts += 1
        i, j = rng.sample(range(len(gates)), 2)
        e1, e2 = gates[i], gates[j]
        s1, t1 = int(e1["source"]), int(e1["target"])
        s2, t2 = int(e2["source"]), int(e2["target"])
        if s1 == s2 or t1 == t2 or s1 == t1 or s2 == t2:
            continue
        new1, new2 = (s1, t2), (s2, t1)
        if new1[0] == new1[1] or new2[0] == new2[1] or new1 == new2:
            continue
        occupied = {
            (int(g["source"]), int(g["target"]))
            for k, g in enumerate(gates) if k not in (i, j)
        }
        if new1 in occupied or new2 in occupied:
            continue
        e1["target"] = t2
        e2["target"] = t1
        e1["id"] = "rewired-{}-{}-{}".format(s1, t2, i)
        e2["id"] = "rewired-{}-{}-{}".format(s2, t1, j)
        e1["label"] = "degree-matched control"
        e2["label"] = "degree-matched control"
        accepted += 1
    final_edges = {(int(g["source"]), int(g["target"])) for g in gates}
    final_degree = graph_degrees(gates)
    syzygy_edges = {(z, 9 - z) for z in range(10)}
    removed_syzygies = len((original_edges & syzygy_edges) - (final_edges & syzygy_edges))
    audit = {
        "edge_count": len(gates),
        "accepted_swaps": accepted,
        "attempts": attempts,
        "degree_signature_preserved": original_degree == final_degree,
        "self_loop_count_preserved": original_degree[2] == final_degree[2],
        "edge_set_changed": original_edges != final_edges,
        "syzygy_edges_removed": removed_syzygies,
        "sha256": sha256_bytes(json.dumps(
            sorted(final_edges), separators=(",", ":")
        ).encode("utf-8")),
    }
    if not (audit["degree_signature_preserved"] and
            audit["self_loop_count_preserved"] and
            audit["edge_set_changed"] and accepted >= swaps // 2):
        raise RuntimeError("degree-preserving graph rewire failed its freeze gate")
    return gates, audit


def checkpoint(seed: int) -> dict[str, object]:
    world = create_world(seed, DigitWorld)
    world.advance(until_time=BASE_TIME)
    state = copy.deepcopy(world.snapshot())
    events = copy.deepcopy(world.log)
    return {
        "seed": seed,
        "state": state,
        "events": events,
        "baseline": observe(world),
        "baseline_state_sha256": sha256_bytes(json.dumps(
            state, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
        "baseline_events_sha256": sha256_bytes(json.dumps(
            events, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
    }


def run_dose_sweep(initial: dict[str, object]) -> list[dict[str, object]]:
    rows = []
    for dose in DOSE_SWEEP:
        world = DigitWorld.restore(copy.deepcopy(initial["state"]),
                                   copy.deepcopy(initial["events"]))
        baseline = initial["baseline"]
        z = int(baseline["dominant_zone"])
        start = len(world.log)
        before = float(world.resources[z])
        removed = min(float(dose), before)
        world.resources[z] = before - removed
        world.emit("aq_collapse_calibration",
                   dose_requested=float(dose), dose_delivered=removed,
                   zone=z, resource_before=round(before, 9),
                   resource_after=round(float(world.resources[z]), 9))
        world.advance(until_time=world.now + SHOCK_PAUSE)
        after = observe(world)
        rows.append({
            "seed": int(initial["seed"]),
            "dose_requested": float(dose),
            "dose_delivered": round(removed, 9),
            "shock_zone": z,
            "postshock_total_variation": total_variation(
                baseline["occupancy"], after["occupancy"]),
            "living_after": int(after["living"]),
            "new_events": copy.deepcopy(world.log[start:]),
        })
    return rows


def transfer_resources(world, target: int, phase: str, round_index: int,
                       amount: float = TRANSFER_DOSE) -> dict[str, object]:
    donor = 9 - int(target)
    before_donor = float(world.resources[donor])
    before_target = float(world.resources[target])
    resource_total_before = sum(float(x) for x in world.resources)
    delivered = min(float(amount), max(0.0, before_donor),
                    max(0.0, 8.0 - before_target))
    world.resources[donor] = before_donor - delivered
    world.resources[target] = before_target + delivered
    resource_total_after = sum(float(x) for x in world.resources)
    if abs(resource_total_after - resource_total_before) > 1e-8:
        raise RuntimeError("syzygy transfer violated resource conservation")
    details = {
        "event": "aq_syzygy_resource_transfer",
        "phase": phase,
        "round": int(round_index),
        "source_zone": donor,
        "target_zone": int(target),
        "requested": float(amount),
        "delivered": round(delivered, 9),
        "donor_before": round(before_donor, 9),
        "target_before": round(before_target, 9),
        "donor_after": round(float(world.resources[donor]), 9),
        "target_after": round(float(world.resources[target]), 9),
        "resource_total_before": round(resource_total_before, 9),
        "resource_total_after": round(resource_total_after, 9),
    }
    world.emit("aq_syzygy_resource_transfer", **{
        k: v for k, v in details.items() if k != "event"
    })
    return details


def apply_route(controller, arm: str, source_zone: int,
                mapping: dict[str, int] | None) -> dict[str, object]:
    token = DIGIT_WORDS[source_zone]
    raw_sum, canonical_root = aq_value(token)
    if arm == "direct":
        input_zone = source_zone
    elif arm == "random_aq":
        if mapping is None:
            raise ValueError("random AQ arm requires a letter mapping")
        _, input_zone = aq_value(token, mapping)
    else:
        input_zone = canonical_root
    decision = controller.step(input_zone)
    return {
        "source_zone": source_zone,
        "token": token,
        "aq_sum": raw_sum,
        "canonical_aq_zone": canonical_root,
        "controller_input_zone": input_zone,
        "proposed_target": int(decision["to_zone"]),
        "selected_gate_id": decision["selected_gate_id"],
        "controller_step": int(controller.step_count),
        "memory_hysteresis": float(decision["memory_hysteresis"]),
        "governor": decision["governor"],
    }


def run_session(initial: dict[str, object], arm: str,
                donor_schedule: list[int] | None = None,
                random_map_seed: int | None = None,
                graph_seed: int | None = None) -> dict[str, object]:
    if arm not in ARMS:
        raise ValueError("unknown arm: " + arm)
    seed = int(initial["seed"])
    world = DigitWorld.restore(copy.deepcopy(initial["state"]),
                               copy.deepcopy(initial["events"]))
    baseline = initial["baseline"]
    initial_log_len = len(world.log)
    shock_zone = int(baseline["dominant_zone"])
    shock_before = float(world.resources[shock_zone])
    shock_delivered = 0.0
    if arm != "no_shock":
        shock_delivered = min(RECOVERY_SHOCK_DOSE, max(0.0, shock_before))
        world.resources[shock_zone] = shock_before - shock_delivered
        world.emit("aq_collapse_shock", zone=shock_zone,
                   requested=RECOVERY_SHOCK_DOSE,
                   delivered=round(shock_delivered, 9),
                   resource_before=round(shock_before, 9),
                   resource_after=round(float(world.resources[shock_zone]), 9),
                   seed=seed)
    world.advance(until_time=world.now + SHOCK_PAUSE)
    postshock = observe(world)
    postshock_distance = total_variation(
        baseline["occupancy"], postshock["occupancy"])

    gates = None
    rewire_audit = None
    if arm == "rewired":
        gates, rewire_audit = rewire_graph(int(graph_seed))
    controller = DynamicNumogramProcess(
        gates=gates,
        pfm_feedback=True,
        current_zone=0,
    )
    letter_map = random_letter_values(int(random_map_seed)) if arm == "random_aq" else None
    interventions = []
    target_schedule = []
    for round_index in range(RECOVERY_ROUNDS):
        before = observe(world)
        route = apply_route(controller, arm, int(before["dominant_zone"]), letter_map)
        proposed = int(route["proposed_target"])
        if arm in ("yoked", "shuffled"):
            if donor_schedule is None or len(donor_schedule) != RECOVERY_ROUNDS:
                raise ValueError(arm + " arm requires a complete donor schedule")
            applied = int(donor_schedule[round_index])
        else:
            applied = proposed
        target_schedule.append(applied)
        if arm == "sham":
            transfer = {
                "target_zone": applied,
                "source_zone": 9 - applied,
                "requested": TRANSFER_DOSE,
                "delivered": 0.0,
                "phase": "sham" if arm == "sham" else arm,
                "round": round_index + 1,
            }
            world.emit("aq_recovery_sham", **transfer)
        else:
            transfer = transfer_resources(
                world, applied, "recovery_" + arm, round_index + 1
            )
        response_start = len(world.log)
        world.advance(until_time=world.now + ROUND_LENGTH)
        after = observe(world)
        response_events = world.log[response_start:]
        route.update({
            "arm": arm,
            "round": round_index + 1,
            "applied_target": applied,
            "target_was_overridden": bool(applied != proposed),
            "transfer_delivered": float(transfer["delivered"]),
            "dominant_zone_after": int(after["dominant_zone"]),
            "forecast_hit": bool(int(after["dominant_zone"]) == proposed),
            "occupancy_after": after["occupancy"],
            "tv_from_baseline_after": total_variation(
                baseline["occupancy"], after["occupancy"]),
            "living_after": int(after["living"]),
            "time_after": float(after["time"]),
            "response_event_count": len(response_events),
            "source_event_count": len(world.log) - initial_log_len,
            "last_event": response_events[-1] if response_events else None,
        })
        interventions.append(route)

    world.advance(until_time=world.now + WASHOUT)
    final = observe(world)
    final_distance = total_variation(baseline["occupancy"], final["occupancy"])
    event_counts = Counter(
        str(e.get("event")) for e in world.log[initial_log_len:]
    )
    new_events = copy.deepcopy(world.log[initial_log_len:])
    end_state = copy.deepcopy(world.snapshot())
    return {
        "seed": seed,
        "arm": arm,
        "shock_zone": shock_zone,
        "shock_requested": 0.0 if arm == "no_shock" else RECOVERY_SHOCK_DOSE,
        "shock_delivered": round(shock_delivered, 9),
        "postshock_total_variation": postshock_distance,
        "baseline_occupancy": baseline["occupancy"],
        "postshock_occupancy": postshock["occupancy"],
        "recovery_actions": interventions,
        "target_schedule": target_schedule,
        "final_occupancy": final["occupancy"],
        "final_total_variation": final_distance,
        "recovery_amount": postshock_distance - final_distance,
        "living_baseline": baseline["living"],
        "living_final": final["living"],
        "infections": int(event_counts["infection"]),
        "vector_infections": int(event_counts["vector_infection"]),
        "births": int(event_counts["birth"]),
        "fissions": int(event_counts["fission"]),
        "reconstitutions": int(event_counts["reconstitute"]),
        "deaths": int(event_counts["death"]),
        "meltdowns": int(event_counts["meltdown"]),
        "events_sha256": sha256_bytes(json.dumps(
            new_events, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
        "baseline_state_sha256": initial["baseline_state_sha256"],
        "rewire_audit": rewire_audit,
        "random_letter_map": letter_map,
        "raw_events": new_events,
        "final_state": end_state,
    }


def bootstrap_mean_ci(values: list[float], seed: int) -> dict[str, float | int | None]:
    if not values:
        return {"mean": None, "low95": None, "high95": None, "n_blocks": 0}
    mean = statistics.fmean(values)
    if len(values) == 1:
        return {"mean": mean, "low95": None, "high95": None, "n_blocks": 1}
    rng = random.Random(seed)
    means = []
    for _ in range(BOOTSTRAP_REPS):
        sample = [values[rng.randrange(len(values))] for _ in values]
        means.append(statistics.fmean(sample))
    means.sort()
    low = means[int(0.025 * (len(means) - 1))]
    high = means[int(0.975 * (len(means) - 1))]
    return {"mean": mean, "low95": low, "high95": high,
            "n_blocks": len(values)}


def summarize(dose_rows: list[dict[str, object]],
              sessions: list[dict[str, object]]) -> dict[str, object]:
    by_arm = {arm: [r for r in sessions if r["arm"] == arm] for arm in ARMS}
    metrics = ("postshock_total_variation", "final_total_variation",
               "recovery_amount", "living_final", "infections",
               "vector_infections", "births", "forecast_hit_rate",
               "mean_transfer_delivered")
    arm_summary = {}
    for arm, rows in by_arm.items():
        arm_summary[arm] = {"n_seed_blocks": len(rows)}
        for metric in metrics:
            if metric == "forecast_hit_rate":
                values = [
                    statistics.fmean(float(x["forecast_hit"])
                                     for x in r["recovery_actions"])
                    for r in rows
                ]
            elif metric == "mean_transfer_delivered":
                values = [
                    statistics.fmean(float(x["transfer_delivered"])
                                     for x in r["recovery_actions"])
                    for r in rows
                ]
            else:
                values = [float(r[metric]) for r in rows]
            arm_summary[arm][metric] = bootstrap_mean_ci(
                values, BOOTSTRAP_SEED + sum(map(ord, arm + metric))
            )
    paired = {}
    canonical = {int(r["seed"]): r for r in by_arm["canonical"]}
    for arm in ARMS:
        if arm == "canonical":
            continue
        other = {int(r["seed"]): r for r in by_arm[arm]}
        shared = sorted(set(canonical) & set(other))
        paired[arm] = {
            "n_seed_blocks": len(shared),
            "final_tv_difference_canonical_minus_control": bootstrap_mean_ci(
                [float(canonical[s]["final_total_variation"])
                 - float(other[s]["final_total_variation"]) for s in shared],
                BOOTSTRAP_SEED + 100 + sum(map(ord, arm))
            ),
            "recovery_difference_canonical_minus_control": bootstrap_mean_ci(
                [float(canonical[s]["recovery_amount"])
                 - float(other[s]["recovery_amount"]) for s in shared],
                BOOTSTRAP_SEED + 200 + sum(map(ord, arm))
            ),
            "forecast_accuracy_difference_canonical_minus_control": bootstrap_mean_ci(
                [
                    statistics.fmean(float(x["forecast_hit"])
                                     for x in canonical[s]["recovery_actions"])
                    - statistics.fmean(float(x["forecast_hit"])
                                       for x in other[s]["recovery_actions"])
                    for s in shared
                ],
                BOOTSTRAP_SEED + 300 + sum(map(ord, arm))
            ),
        }

    doses = {}
    for dose in DOSE_SWEEP:
        vals = [float(r["postshock_total_variation"]) for r in dose_rows
                if float(r["dose_requested"]) == dose]
        doses[str(dose)] = bootstrap_mean_ci(
            vals, BOOTSTRAP_SEED + int(dose * 1000) + 500
        )
    no_shock = [float(r["postshock_total_variation"]) for r in dose_rows
                if float(r["dose_requested"]) == 0.0]
    dose1 = [float(r["postshock_total_variation"]) for r in dose_rows
             if float(r["dose_requested"]) == RECOVERY_SHOCK_DOSE]
    dose1_pairs = []
    dose_by_seed = {int(r["seed"]): float(r["postshock_total_variation"])
                    for r in dose_rows if float(r["dose_requested"]) == RECOVERY_SHOCK_DOSE}
    natural_by_seed = {int(r["seed"]): float(r["postshock_total_variation"])
                       for r in dose_rows if float(r["dose_requested"]) == 0.0}
    for seed in sorted(set(dose_by_seed) & set(natural_by_seed)):
        dose1_pairs.append(dose_by_seed[seed] - natural_by_seed[seed])

    return {
        "schema": "AQ_NUMOGRAM_COLLAPSE_R7_DEVELOPMENT_V1",
        "status": "development_calibration_only",
        "aim": AIM,
        "source_family": "Cybergothic DigitWorld r7",
        "seed_blocks": list(SEEDS),
        "arms": list(ARMS),
        "settings": {
            "baseline_time": BASE_TIME,
            "shock_pause": SHOCK_PAUSE,
            "recovery_rounds": RECOVERY_ROUNDS,
            "round_length": ROUND_LENGTH,
            "washout": WASHOUT,
            "recovery_shock_dose": RECOVERY_SHOCK_DOSE,
            "transfer_dose": TRANSFER_DOSE,
            "dose_sweep": list(DOSE_SWEEP),
            "token_codebook": list(DIGIT_WORDS),
        },
        "dose_sweep": doses,
        "shock_vs_natural_drift_at_1_unit": bootstrap_mean_ci(
            dose1_pairs, BOOTSTRAP_SEED + 999
        ),
        "mean_no_shock_tv": statistics.fmean(no_shock) if no_shock else None,
        "mean_1_unit_tv": statistics.fmean(dose1) if dose1 else None,
        "arms_summary": arm_summary,
        "paired_contrasts": paired,
        "interpretation": (
            "Development results only. Do not use these sessions as confirmatory "
            "evidence, tune-and-test on the same seeds, or classify the full AIM."
        ),
    }


def write_outputs(out_dir: Path, initial_states: list[dict[str, object]],
                  dose_rows: list[dict[str, object]],
                  sessions: list[dict[str, object]]) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    checkpoints_path = out_dir / "R7_BASELINE_CHECKPOINTS.jsonl.gz"
    raw_path = out_dir / "AQ_NUMOGRAM_COLLAPSE_R7_RAW.jsonl.gz"
    with gzip.open(checkpoints_path, "wt", encoding="utf-8") as f:
        for row in initial_states:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with gzip.open(raw_path, "wt", encoding="utf-8") as f:
        for row in dose_rows:
            f.write(json.dumps({"record_type": "dose_sweep", **row},
                               sort_keys=True, separators=(",", ":")) + "\n")
        for row in sessions:
            f.write(json.dumps({"record_type": "recovery_session", **row},
                               sort_keys=True, separators=(",", ":")) + "\n")
    result = summarize(dose_rows, sessions)
    result["raw_files"] = {
        checkpoints_path.name: {
            "sha256": sha256_file(checkpoints_path),
            "size_bytes": checkpoints_path.stat().st_size,
        },
        raw_path.name: {
            "sha256": sha256_file(raw_path),
            "size_bytes": raw_path.stat().st_size,
        },
    }
    summary_path = out_dir / "AQ_NUMOGRAM_COLLAPSE_R7_SUMMARY.json"
    summary_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                            encoding="utf-8")
    report_path = out_dir / "AQ_NUMOGRAM_COLLAPSE_R7_REPORT.md"
    lines = [
        AIM, "",
        "# AQ–Numogram / DigitWorld r7 development report", "",
        "**Classification:** development calibration only; one engineered source family; not a full AIM test.", "",
        "## Dose sweep", "",
        "| Requested resource depletion | Mean TV distance | 95% block-bootstrap interval |",
        "|---:|---:|---:|",
    ]
    for dose in DOSE_SWEEP:
        row = result["dose_sweep"][str(dose)]
        low, high = row["low95"], row["high95"]
        interval = "not estimable" if low is None else "[{:.4f}, {:.4f}]".format(low, high)
        lines.append("| {} | {:.4f} | {} |".format(dose, row["mean"], interval))
    lines += ["", "## Matched recovery arms", "",
              "| Arm | Final TV distance | Recovery amount | Forecast hit rate |",
              "|---|---:|---:|---:|"]
    for arm in ARMS:
        row = result["arms_summary"][arm]
        cols = [row[k]["mean"] for k in (
            "final_total_variation", "recovery_amount", "forecast_hit_rate")]
        lines.append("| {} | {:.4f} | {:.4f} | {:.4f} |".format(
            arm, *cols
        ))
    lines += ["", "## Scope", "",
              "The source is the repository's virtual DigitWorld ecology. The result can describe intervention effects in this engine. It cannot establish physical-world malleability, biological agency, the Tree of Life mapping, retrocausality, or the full behavioural AIM.",
              "The seed block is the unit of inference; repeated intervention rounds are nested. All intervals are descriptive bootstrap intervals for development, not confirmatory tests.", ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    result["summary_sha256"] = sha256_file(summary_path)
    result["report_sha256"] = sha256_file(report_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out_dir = Path(args.out)
    # Formula and graph fixture checks run before source sessions.
    if aq_value("UNITY") != (134, 8):
        raise AssertionError("AQ fixture UNITY=134->8 failed")
    if len(FULL_NUMOGRAM_GATES) != 29:
        raise AssertionError("expected the repository's 29-gate Numogram")
    if digital_root(0) != 0 or digital_root(9) != 9 or digital_root(18) != 9:
        raise AssertionError("digital-root boundary fixture failed")
    rewire_preflight = [rewire_graph(seed + 820000)[1] for seed in SEEDS]
    if any(not row["degree_signature_preserved"] for row in rewire_preflight):
        raise AssertionError("degree-preserving control failed before source sessions")

    initial_states = [checkpoint(seed) for seed in SEEDS]
    if initial_states:
        left = DigitWorld.restore(copy.deepcopy(initial_states[0]["state"]),
                                  copy.deepcopy(initial_states[0]["events"]))
        right = DigitWorld.restore(copy.deepcopy(initial_states[0]["state"]),
                                   copy.deepcopy(initial_states[0]["events"]))
        left.advance(until_time=left.now + 2.0)
        right.advance(until_time=right.now + 2.0)
        if left.snapshot() != right.snapshot() or left.log != right.log:
            raise AssertionError("baseline restore is not deterministic")
    dose_rows = []
    for initial in initial_states:
        dose_rows.extend(run_dose_sweep(initial))

    canonical = {
        int(initial["seed"]): run_session(initial, "canonical")
        for initial in initial_states
    }
    seed_rng = random.Random(2026120606)
    donor_order = list(SEEDS)
    seed_rng.shuffle(donor_order)
    donor_for = {
        seed: donor_order[(i + 1) % len(donor_order)]
        for i, seed in enumerate(donor_order)
    }
    sessions = [canonical[seed] for seed in SEEDS]
    for initial in initial_states:
        seed = int(initial["seed"])
        random_seed = seed + 810000
        graph_seed = seed + 820000
        canonical_targets = list(canonical[seed]["target_schedule"])
        shuffled_targets = canonical_targets[1:] + canonical_targets[:1]
        yoked_seed = donor_for[seed]
        yoked_targets = list(canonical[yoked_seed]["target_schedule"])
        sessions.append(run_session(
            initial, "random_aq", random_map_seed=random_seed
        ))
        sessions.append(run_session(
            initial, "direct"
        ))
        sessions.append(run_session(
            initial, "rewired", graph_seed=graph_seed
        ))
        sessions.append(run_session(
            initial, "yoked", donor_schedule=yoked_targets
        ))
        sessions.append(run_session(
            initial, "shuffled", donor_schedule=shuffled_targets
        ))
        sessions.append(run_session(initial, "sham"))
        sessions.append(run_session(initial, "no_shock"))

    result = write_outputs(out_dir, initial_states, dose_rows, sessions)
    print(json.dumps({
        "status": result["status"],
        "seed_blocks": len(SEEDS),
        "arms": len(ARMS),
        "dose_sweep_rows": len(dose_rows),
        "session_rows": len(sessions),
        "raw_files": result["raw_files"],
        "summary_sha256": result["summary_sha256"],
        "report_sha256": result["report_sha256"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

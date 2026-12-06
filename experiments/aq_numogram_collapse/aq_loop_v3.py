#!/usr/bin/env python3
"""AQ -> P3.16 Numogram -> DigitWorld closed-loop development assay."""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_DIR = ROOT / "experiments" / "aq_numogram_collapse"
ENGINE_DIR = ROOT / "experiments" / "cybergothic" / "engine_r7"
P316_DIR = ROOT / "experiments" / "p316"
for path in (ROOT, P316_DIR, ENGINE_DIR, EXPERIMENT_DIR):
    sys.path.insert(0, str(path))

from FullNumogram import FULL_NUMOGRAM_GATES
from DynamicNumogram import DynamicNumogramProcess
from aq_material_actuator_v2 import (
    StressDigitWorld, observe, total_variation, sha256_bytes, sha256_file
)
from pilot_stop_screen import create_world

AIM = (
    "AIM — To test whether an information pattern has persistent state, memory "
    "of interaction, and a reproducible response to intervention beyond static, "
    "shuffled or yoked controls, across fresh sessions and independent source families."
)
SEEDS = tuple(range(62501, 62525))
BASE_TIME = 20.0
STRESS_DURATION = 8.0
RECOVERY_ROUNDS = 4
ROUND_LENGTH = 4.0
WASHOUT = 8.0
TRANSFER_DOSE = 0.5
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 20261208
DIGIT_WORDS = ("ZERO", "ONE", "TWO", "THREE", "FOUR",
               "FIVE", "SIX", "SEVEN", "EIGHT", "NINE")
LETTER_VALUES = {chr(ord("A") + i): 10 + i for i in range(26)}
ARMS = ("state_aq", "word_aq", "random_aq", "direct", "rewired",
        "yoked", "shuffled", "sham", "no_stress")


def digital_root(value: int) -> int:
    value = int(value)
    return 0 if value == 0 else 1 + ((value - 1) % 9)


def aq_value(token: str, mapping: dict[str, int] | None = None) -> tuple[int, int]:
    token = token.upper()
    if not token or not token.isascii() or not token.isalnum():
        raise ValueError("AQ token must contain ASCII letters and digits only")
    table = LETTER_VALUES if mapping is None else mapping
    total = 0
    for char in token:
        if "0" <= char <= "9":
            total += ord(char) - ord("0")
        elif char in table:
            total += int(table[char])
        else:
            raise ValueError("unsupported AQ character: " + char)
    return total, digital_root(total)


def base36(value: int) -> str:
    value = int(value)
    if value < 0:
        raise ValueError("base36 source fields must be nonnegative")
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if value == 0:
        return "0"
    out = []
    while value:
        value, digit = divmod(value, 36)
        out.append(digits[digit])
    return "".join(reversed(out))


def random_letter_values(seed: int) -> dict[str, int]:
    letters = list(LETTER_VALUES)
    values = list(LETTER_VALUES.values())
    random.Random(seed).shuffle(values)
    return dict(zip(letters, values))


def graph_degrees(gates: list[dict[str, object]]) -> tuple[tuple[int, ...], tuple[int, ...], int]:
    outdegree = [0] * 10
    indegree = [0] * 10
    loops = 0
    for gate in gates:
        source, target = int(gate["source"]), int(gate["target"])
        outdegree[source] += 1
        indegree[target] += 1
        loops += int(source == target)
    return tuple(outdegree), tuple(indegree), loops


def rewire_graph(seed: int, swaps: int = 80) -> tuple[list[dict[str, object]], dict[str, object]]:
    gates = copy.deepcopy(FULL_NUMOGRAM_GATES)
    before = {(int(g["source"]), int(g["target"])) for g in gates}
    degree_before = graph_degrees(gates)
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
        occupied = {(int(g["source"]), int(g["target"]))
                    for k, g in enumerate(gates) if k not in (i, j)}
        if new1 in occupied or new2 in occupied:
            continue
        e1["target"], e2["target"] = t2, t1
        e1["id"], e2["id"] = "rewired-{}-{}".format(i, t2), "rewired-{}-{}".format(j, t1)
        e1["label"] = e2["label"] = "degree-matched control"
        accepted += 1
    after = {(int(g["source"]), int(g["target"])) for g in gates}
    degree_after = graph_degrees(gates)
    audit = {
        "edge_count": len(gates),
        "accepted_swaps": accepted,
        "attempts": attempts,
        "degree_signature_preserved": degree_before == degree_after,
        "self_loop_count_preserved": degree_before[2] == degree_after[2],
        "edge_set_changed": before != after,
        "sha256": sha256_bytes(json.dumps(sorted(after), separators=(",", ":")).encode()),
    }
    if not (audit["degree_signature_preserved"] and audit["self_loop_count_preserved"]
            and audit["edge_set_changed"] and accepted >= swaps // 2):
        raise RuntimeError("degree-preserving rewire failed")
    return gates, audit


def checkpoint(seed: int, stressed: bool) -> dict[str, object]:
    world = create_world(seed, StressDigitWorld)
    world.advance(until_time=BASE_TIME)
    baseline = observe(world)
    baseline_state = copy.deepcopy(world.snapshot())
    baseline_state_sha256 = sha256_bytes(json.dumps(
        baseline_state, sort_keys=True, separators=(",", ":")).encode())
    baseline_events = copy.deepcopy(world.log)
    dominant = int(baseline["dominant_zone"])
    pair = tuple(sorted({dominant, 9 - dominant}))
    stress_start = len(world.log)
    world.emit("aq_loop_source_condition_start",
               seed=seed, stressed=bool(stressed), stress_pair=list(pair),
               duration=STRESS_DURATION if stressed else 0.0)
    if stressed:
        world.stress_zones = pair
        world.stress_until_time = float(world.now) + STRESS_DURATION
    world.advance(until_time=float(world.now) + STRESS_DURATION)
    post_stress = observe(world)
    stress_events = copy.deepcopy(world.log[stress_start:])
    clamp_count = int(world.stress_clamp_count)
    removed = float(world.stress_resource_removed)
    world.stress_until_time = None
    world.emit("aq_loop_source_condition_release",
               seed=seed, stressed=bool(stressed), stress_pair=list(pair),
               clamp_count=clamp_count, resource_removed=round(removed, 9))
    state = copy.deepcopy(world.snapshot())
    events = copy.deepcopy(world.log)
    return {
        "seed": seed,
        "stressed": bool(stressed),
        "stress_pair": list(pair),
        "baseline": baseline,
        "baseline_state": baseline_state,
        "baseline_state_sha256": baseline_state_sha256,
        "baseline_events": baseline_events,
        "post_stress": post_stress,
        "stress_events": stress_events,
        "clamp_count": clamp_count,
        "resource_removed_by_clamp": round(removed, 9),
        "state": state,
        "events": events,
        "post_stress_pair_population": sum(int(post_stress["counts"][z]) for z in pair),
        "post_stress_pair_share": (
            sum(int(post_stress["counts"][z]) for z in pair) / int(post_stress["living"])
            if int(post_stress["living"]) else 0.0
        ),
        "post_stress_tv": total_variation(
            baseline["occupancy"], post_stress["occupancy"]),
        "post_stress_state_sha256": sha256_bytes(json.dumps(
            state, sort_keys=True, separators=(",", ":")).encode()),
    }


def event_count(events: list[dict[str, object]], name: str) -> int:
    return sum(str(e.get("event")) == name for e in events)


def state_token(obs: dict[str, object], events: list[dict[str, object]],
                pair: tuple[int, ...]) -> str:
    zone = int(obs["dominant_zone"])
    pair_population = sum(int(obs["counts"][z]) for z in pair)
    infections = event_count(events, "infection")
    vector_infections = event_count(events, "vector_infection")
    return (
        DIGIT_WORDS[zone] + "P" + base36(int(obs["living"]))
        + "C" + base36(pair_population)
        + "I" + base36(infections)
        + "V" + base36(vector_infections)
    )


def route_step(controller, arm: str, obs: dict[str, object],
               events: list[dict[str, object]], pair: tuple[int, ...],
               letter_map: dict[str, int] | None,
               phase: str) -> dict[str, object]:
    zone = int(obs["dominant_zone"])
    token = state_token(obs, events, pair)
    raw_sum, canonical_root = aq_value(token)
    if arm == "direct":
        controller_input = zone
        mapped_sum, mapped_root = zone, zone
    elif arm == "word_aq":
        word_sum, word_root = aq_value(DIGIT_WORDS[zone])
        controller_input, mapped_sum, mapped_root = word_root, word_sum, word_root
    elif arm == "random_aq":
        if letter_map is None:
            raise ValueError("random AQ mapping missing")
        mapped_sum, mapped_root = aq_value(token, letter_map)
        controller_input = mapped_root
    else:
        controller_input, mapped_sum, mapped_root = canonical_root, raw_sum, canonical_root
    decision = controller.step(controller_input)
    return {
        "phase": phase,
        "source_zone": zone,
        "source_living": int(obs["living"]),
        "source_pair_population": sum(int(obs["counts"][z]) for z in pair),
        "source_token": token,
        "word_token": DIGIT_WORDS[zone],
        "aq_sum": int(mapped_sum),
        "aq_zone": int(mapped_root),
        "canonical_state_sum": int(raw_sum),
        "canonical_state_zone": int(canonical_root),
        "controller_input_zone": int(controller_input),
        "proposed_target": int(decision["to_zone"]),
        "selected_gate_id": decision["selected_gate_id"],
        "controller_step": int(controller.step_count),
        "memory_hysteresis": float(decision["memory_hysteresis"]),
        "governor": decision["governor"],
    }


def transfer_resources(world, target: int, round_index: int,
                       amount: float = TRANSFER_DOSE) -> dict[str, object]:
    donor = 9 - int(target)
    before_total = sum(float(x) for x in world.resources)
    donor_before = float(world.resources[donor])
    target_before = float(world.resources[target])
    delivered = min(float(amount), max(0.0, donor_before),
                    max(0.0, 8.0 - target_before))
    world.resources[donor] = donor_before - delivered
    world.resources[target] = target_before + delivered
    after_total = sum(float(x) for x in world.resources)
    if abs(after_total - before_total) > 1e-8:
        raise RuntimeError("recovery transfer violated resource conservation")
    event = {
        "round": int(round_index),
        "source_zone": donor,
        "target_zone": int(target),
        "requested": float(amount),
        "delivered": round(delivered, 9),
        "resource_total_before": round(before_total, 9),
        "resource_total_after": round(after_total, 9),
    }
    world.emit("aq_loop_resource_transfer", **event)
    return event


def run_session(initial: dict[str, object], arm: str,
                donor_schedule: list[int] | None = None,
                random_seed: int | None = None,
                graph_seed: int | None = None) -> dict[str, object]:
    if arm not in ARMS:
        raise ValueError("unknown arm: " + arm)
    seed = int(initial["seed"])
    world = StressDigitWorld.restore(copy.deepcopy(initial["state"]),
                                     copy.deepcopy(initial["events"]))
    baseline = initial["baseline"]
    post_stress = initial["post_stress"]
    pair = tuple(int(z) for z in initial["stress_pair"])
    initial_log_len = len(world.log)
    gates = None
    rewire_audit = None
    if arm == "rewired":
        gates, rewire_audit = rewire_graph(int(graph_seed))
    controller = DynamicNumogramProcess(gates=gates, pfm_feedback=True, current_zone=0)
    letter_map = random_letter_values(int(random_seed)) if arm == "random_aq" else None

    context = []
    for phase, obs, events in (
        ("baseline_context", baseline, initial["baseline_events"]),
        ("post_interval_context", post_stress, initial["stress_events"]),
    ):
        context.append(route_step(controller, arm, obs, events, pair, letter_map, phase))

    signal_cursor = len(world.log)
    target_schedule = []
    interventions = []
    for round_index in range(RECOVERY_ROUNDS):
        before = observe(world)
        signal_events = copy.deepcopy(world.log[signal_cursor:])
        route = route_step(controller, arm, before, signal_events, pair,
                           letter_map, "recovery")
        proposed = int(route["proposed_target"])
        if arm in ("yoked", "shuffled"):
            if donor_schedule is None or len(donor_schedule) != RECOVERY_ROUNDS:
                raise ValueError(arm + " arm needs four donor targets")
            applied = int(donor_schedule[round_index])
        else:
            applied = proposed
        target_schedule.append(applied)
        signal_cursor = len(world.log)
        if arm == "sham":
            transfer = {
                "round": round_index + 1,
                "source_zone": 9 - applied,
                "target_zone": applied,
                "requested": TRANSFER_DOSE,
                "delivered": 0.0,
                "resource_total_before": round(sum(float(x) for x in world.resources), 9),
                "resource_total_after": round(sum(float(x) for x in world.resources), 9),
            }
            world.emit("aq_loop_transfer_sham", **transfer)
        else:
            transfer = transfer_resources(world, applied, round_index + 1)
        response_start = len(world.log)
        world.advance(until_time=float(world.now) + ROUND_LENGTH)
        after = observe(world)
        response_events = world.log[response_start:]
        pair_before = sum(int(before["counts"][z]) for z in pair)
        pair_after = sum(int(after["counts"][z]) for z in pair)
        route.update({
            "arm": arm,
            "round": round_index + 1,
            "applied_target": applied,
            "target_overridden": bool(applied != proposed),
            "transfer_delivered": float(transfer["delivered"]),
            "target_share_before": float(before["occupancy"][applied]),
            "target_share_after": float(after["occupancy"][applied]),
            "target_share_delta": float(after["occupancy"][applied]) - float(before["occupancy"][applied]),
            "pair_population_before": pair_before,
            "pair_population_after": pair_after,
            "pair_share_delta": (
                (pair_after / int(after["living"]) if int(after["living"]) else 0.0)
                - (pair_before / int(before["living"]) if int(before["living"]) else 0.0)
            ),
            "dominant_zone_after": int(after["dominant_zone"]),
            "forecast_hit": bool(int(after["dominant_zone"]) == proposed),
            "response_event_count": len(response_events),
            "last_response_event": response_events[-1] if response_events else None,
            "occupancy_after": after["occupancy"],
            "time_after": float(after["time"]),
        })
        interventions.append(route)

    world.advance(until_time=float(world.now) + WASHOUT)
    final = observe(world)
    new_events = copy.deepcopy(world.log[initial_log_len:])
    counts = Counter(str(e.get("event")) for e in new_events)
    end_state = copy.deepcopy(world.snapshot())
    pair_final = sum(int(final["counts"][z]) for z in pair)
    pair_base = sum(int(baseline["counts"][z]) for z in pair)
    pair_post = sum(int(post_stress["counts"][z]) for z in pair)
    return {
        "seed": seed,
        "arm": arm,
        "stressed": bool(initial["stressed"]),
        "stress_pair": list(pair),
        "baseline_living": int(baseline["living"]),
        "post_stress_living": int(post_stress["living"]),
        "final_living": int(final["living"]),
        "baseline_pair_population": pair_base,
        "post_stress_pair_population": pair_post,
        "final_pair_population": pair_final,
        "final_pair_share": pair_final / int(final["living"]) if int(final["living"]) else 0.0,
        "baseline_occupancy": baseline["occupancy"],
        "post_stress_occupancy": post_stress["occupancy"],
        "final_occupancy": final["occupancy"],
        "final_total_variation_from_baseline": total_variation(
            baseline["occupancy"], final["occupancy"]),
        "recovery_pair_population_change": pair_final - pair_post,
        "recovery_amount": total_variation(
            baseline["occupancy"], post_stress["occupancy"])
            - total_variation(baseline["occupancy"], final["occupancy"]),
        "aq_context": context,
        "recovery_actions": interventions,
        "target_schedule": target_schedule,
        "unique_recovery_tokens": len({x["source_token"] for x in interventions}),
        "unique_recovery_roots": len({x["aq_zone"] for x in interventions}),
        "mean_target_share_delta": statistics.fmean(
            float(x["target_share_delta"]) for x in interventions),
        "forecast_hit_rate": statistics.fmean(
            float(x["forecast_hit"]) for x in interventions),
        "infections": int(counts["infection"]),
        "vector_infections": int(counts["vector_infection"]),
        "births": int(counts["birth"]),
        "deaths": int(counts["death"]),
        "meltdowns": int(counts["meltdown"]),
        "reconstitutions": int(counts["reconstitute"]),
        "events_sha256": sha256_bytes(json.dumps(
            new_events, sort_keys=True, separators=(",", ":")).encode()),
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
    draws = []
    for _ in range(BOOTSTRAP_REPS):
        draws.append(statistics.fmean(values[rng.randrange(len(values))] for _ in values))
    draws.sort()
    return {
        "mean": mean,
        "low95": draws[int(0.025 * (len(draws) - 1))],
        "high95": draws[int(0.975 * (len(draws) - 1))],
        "n_blocks": len(values),
    }


def summarize(sessions: list[dict[str, object]],
              stress: list[dict[str, object]],
              natural: list[dict[str, object]]) -> dict[str, object]:
    by_arm = {arm: [r for r in sessions if r["arm"] == arm] for arm in ARMS}
    metrics = (
        "final_living", "final_pair_population", "final_pair_share",
        "final_total_variation_from_baseline", "recovery_pair_population_change",
        "recovery_amount", "mean_target_share_delta", "forecast_hit_rate",
        "infections", "vector_infections", "births", "deaths", "meltdowns",
        "reconstitutions", "unique_recovery_tokens", "unique_recovery_roots",
    )
    arm_summary = {}
    for arm, rows in by_arm.items():
        arm_summary[arm] = {"n_seed_blocks": len(rows)}
        for metric in metrics:
            arm_summary[arm][metric] = bootstrap_mean_ci(
                [float(r[metric]) for r in rows],
                BOOTSTRAP_SEED + sum(map(ord, arm + metric))
            )
    reference = {int(r["seed"]): r for r in by_arm["state_aq"]}
    contrasts = {}
    for arm in ARMS:
        if arm == "state_aq":
            continue
        comparison = {int(r["seed"]): r for r in by_arm[arm]}
        shared = sorted(set(reference) & set(comparison))
        row = {"n_seed_blocks": len(shared)}
        for metric in (
            "final_living", "final_pair_population", "final_pair_share",
            "final_total_variation_from_baseline", "recovery_pair_population_change",
            "recovery_amount", "mean_target_share_delta", "forecast_hit_rate",
            "infections", "vector_infections",
        ):
            row[metric + "_difference_state_aq_minus_control"] = bootstrap_mean_ci(
                [float(reference[s][metric]) - float(comparison[s][metric]) for s in shared],
                BOOTSTRAP_SEED + 100 + sum(map(ord, arm + metric))
            )
        contrasts[arm] = row

    stress_map = {int(r["seed"]): r for r in stress}
    natural_map = {int(r["seed"]): r for r in natural}
    stress_contrast = {}
    for metric in ("living", "pair_population", "pair_share", "tv"):
        vals = []
        for seed in sorted(set(stress_map) & set(natural_map)):
            if metric == "living":
                a, b = stress_map[seed]["post_stress"]["living"], natural_map[seed]["post_stress"]["living"]
            elif metric == "pair_population":
                pair = stress_map[seed]["stress_pair"]
                a = sum(stress_map[seed]["post_stress"]["counts"][z] for z in pair)
                b = sum(natural_map[seed]["post_stress"]["counts"][z] for z in pair)
            elif metric == "pair_share":
                a, b = stress_map[seed]["post_stress_pair_share"], natural_map[seed]["post_stress_pair_share"]
            else:
                a, b = stress_map[seed]["post_stress_tv"], natural_map[seed]["post_stress_tv"]
            vals.append(float(a) - float(b))
        stress_contrast[metric + "_difference_stress_minus_natural"] = bootstrap_mean_ci(
            vals, BOOTSTRAP_SEED + 900 + sum(map(ord, metric))
        )

    return {
        "schema": "AQ_NUMOGRAM_CLOSED_LOOP_R7_V3_DEVELOPMENT",
        "status": "development_calibration_only",
        "aim": AIM,
        "source_family": "Cybergothic DigitWorld r7 with explicit material-stress adapter",
        "seed_blocks": list(SEEDS),
        "arms": list(ARMS),
        "settings": {
            "baseline_time": BASE_TIME,
            "stress_duration": STRESS_DURATION,
            "recovery_rounds": RECOVERY_ROUNDS,
            "round_length": ROUND_LENGTH,
            "washout": WASHOUT,
            "transfer_dose": TRANSFER_DOSE,
            "stress_pair": "baseline dominant zone and its 9-z syzygy partner",
            "state_token": "English dominant-zone word + base36 population + pair population + recent infection and vector-infection event counts",
            "AQ": "additive A=10..Z=35, digits=0..9, then digital root with literal zero preserved",
            "Numogram": "repository P3.16 DynamicNumogramProcess with 29 fixed gates; controller memory retained across context and recovery steps",
            "seed_block_is_unit_of_inference": True,
        },
        "stress_vs_natural": stress_contrast,
        "arms_summary": arm_summary,
        "paired_contrasts": contrasts,
        "interpretation": (
            "Development results only. This is a virtual ecology intervention. "
            "Infection counters are engine events, not biological virulence. "
            "A 29-gate Numogram/AQ mapping is not evidence for a 32-path or 5-bit "
            "equivalence, physical-world malleability, external agency, or full AIM."
        ),
    }


def write_outputs(out_dir: Path, checkpoints: list[dict[str, object]],
                  sessions: list[dict[str, object]],
                  natural_checkpoints: list[dict[str, object]]) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = out_dir / "AQ_LOOP_V3_STRESS_CHECKPOINTS.jsonl.gz"
    natural_path = out_dir / "AQ_LOOP_V3_NATURAL_CHECKPOINTS.jsonl.gz"
    raw_path = out_dir / "AQ_LOOP_V3_RAW.jsonl.gz"
    for path, rows in ((checkpoint_path, checkpoints), (natural_path, natural_checkpoints)):
        with gzip.open(path, "wt", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with gzip.open(raw_path, "wt", encoding="utf-8") as f:
        for row in sessions:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    result = summarize(sessions, checkpoints, natural_checkpoints)
    result["raw_files"] = {
        p.name: {"sha256": sha256_file(p), "size_bytes": p.stat().st_size}
        for p in (checkpoint_path, natural_path, raw_path)
    }
    summary_path = out_dir / "AQ_LOOP_V3_SUMMARY.json"
    summary_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                            encoding="utf-8")
    report_path = out_dir / "AQ_LOOP_V3_REPORT.md"
    lines = [
        AIM, "",
        "# AQ–Numogram–collapse closed-loop assay: r7 development v3", "",
        "**Classification:** development calibration only; one engineered virtual ecology.", "",
        "The trace for each interaction is source observation → alphanumeric token → additive AQ sum and digital root → P3.16 Numogram gate and target → resource transfer → native source response. The code includes baseline and collapse-response context steps before four feedback interventions.", "",
        "## Stress versus time-matched natural drift", "",
        "| Measure | Stress minus natural mean [95% block-bootstrap interval] |",
        "|---|---:|",
    ]
    for key, label in (
        ("living_difference_stress_minus_natural", "Living population"),
        ("pair_population_difference_stress_minus_natural", "Affected-pair population"),
        ("pair_share_difference_stress_minus_natural", "Affected-pair share"),
        ("tv_difference_stress_minus_natural", "Occupancy TV distance"),
    ):
        x = result["stress_vs_natural"][key]
        lines.append("| {} | {:.3f} [{:.3f}, {:.3f}] |".format(label, x["mean"], x["low95"], x["high95"]))
    lines += ["", "## Recovery arms", "",
              "| Arm | Final pair population | Final living population | Pair change during recovery | Distinct state tokens | Forecast hit rate |",
              "|---|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        row = result["arms_summary"][arm]
        values = [row[k]["mean"] for k in (
            "final_pair_population", "final_living", "recovery_pair_population_change",
            "unique_recovery_tokens", "forecast_hit_rate")]
        lines.append("| {} | {:.3f} | {:.3f} | {:.3f} | {:.2f} | {:.4f} |".format(arm, *values))
    lines += ["", "## State-AQ paired development contrasts", "",
              "| Control | Δ final pair population | Δ final living | Δ recovery pair change | Δ vector infection events |",
              "|---|---:|---:|---:|---:|"]
    for arm in ("word_aq", "random_aq", "direct", "rewired", "yoked", "shuffled", "sham", "no_stress"):
        row = result["paired_contrasts"][arm]
        keys = (
            "final_pair_population_difference_state_aq_minus_control",
            "final_living_difference_state_aq_minus_control",
            "recovery_pair_population_change_difference_state_aq_minus_control",
            "vector_infections_difference_state_aq_minus_control",
        )
        cells = [row[k] for k in keys]
        lines.append("| {} | {} | {} | {} | {} |".format(
            arm, *["{:.3f} [{:.3f}, {:.3f}]".format(x["mean"], x["low95"], x["high95"]) for x in cells]
        ))
    lines += ["", "## Scope", "",
              "This assay operationalizes the Land-style additive AQ code and the repository’s 29-gate dynamic Numogram as a causal loop inside DigitWorld r7. It does not establish that reality is digital or malleable outside this simulator. The runtime has no registered 32-path/5-bit adapter; this run does not assert that equivalence. Infection and vector-infection counts are substrate events, not biological virulence or agency.", "",
              "All intervals are descriptive, paired by seed block; this development run is not confirmatory. The raw trace records the source token, AQ sum/root, selected gate, target, material transfer, and source response.", ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    result["summary_sha256"] = sha256_file(summary_path)
    result["report_sha256"] = sha256_file(report_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if aq_value("UNITY") != (134, 8):
        raise AssertionError("AQ UNITY fixture failed")
    if len(FULL_NUMOGRAM_GATES) != 29:
        raise AssertionError("full Numogram gate count fixture failed")
    rewires = [rewire_graph(seed + 830000)[1] for seed in SEEDS]
    if any(not x["degree_signature_preserved"] for x in rewires):
        raise AssertionError("rewire preflight failed")

    stressed = [checkpoint(seed, True) for seed in SEEDS]
    natural = [checkpoint(seed, False) for seed in SEEDS]
    natural_by_seed = {int(row["seed"]): row for row in natural}
    for row in stressed:
        matched = natural_by_seed[int(row["seed"])]
        if row["baseline_state"] != matched["baseline_state"]:
            raise AssertionError("stress and natural arms did not share a matched baseline")
    if any(int(row["clamp_count"]) == 0 for row in stressed):
        raise AssertionError("stress actuator failed to engage")
    canonical = {
        int(row["seed"]): run_session(
            row, "state_aq", random_seed=int(row["seed"]) + 840000,
            graph_seed=int(row["seed"]) + 830000
        )
        for row in stressed
    }
    shuffled_order = list(SEEDS)
    random.Random(2026120808).shuffle(shuffled_order)
    donor_for = {seed: shuffled_order[(i + 1) % len(shuffled_order)]
                 for i, seed in enumerate(shuffled_order)}
    sessions = [canonical[seed] for seed in SEEDS]
    for row in stressed:
        seed = int(row["seed"])
        own_targets = list(canonical[seed]["target_schedule"])
        sessions.append(run_session(row, "word_aq"))
        sessions.append(run_session(row, "random_aq", random_seed=seed + 840000))
        sessions.append(run_session(row, "direct"))
        sessions.append(run_session(row, "rewired", graph_seed=seed + 830000))
        sessions.append(run_session(
            row, "yoked", donor_schedule=list(canonical[donor_for[seed]]["target_schedule"])
        ))
        sessions.append(run_session(
            row, "shuffled", donor_schedule=own_targets[1:] + own_targets[:1]
        ))
        sessions.append(run_session(row, "sham"))
        sessions.append(run_session(
            next(x for x in natural if int(x["seed"]) == seed), "no_stress"
        ))
    expected = len(SEEDS) * len(ARMS)
    if len(sessions) != expected or any(
        len(r["recovery_actions"]) != RECOVERY_ROUNDS for r in sessions
    ):
        raise AssertionError("closed-loop trace completeness gate failed")
    result = write_outputs(Path(args.out), stressed, sessions, natural)
    print(json.dumps({
        "status": result["status"],
        "seed_blocks": len(SEEDS),
        "arms": len(ARMS),
        "session_rows": len(sessions),
        "stress_gate_engaged": all(int(x["clamp_count"]) > 0 for x in stressed),
        "raw_files": result["raw_files"],
        "summary_sha256": result["summary_sha256"],
        "report_sha256": result["report_sha256"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

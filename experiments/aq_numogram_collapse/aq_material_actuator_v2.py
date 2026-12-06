#!/usr/bin/env python3
"""Fresh-seed DigitWorld r7 material-stress actuator calibration.

This follow-up tests whether a sustained, logged resource clamp can produce
measurable collapse and recovery in the source ecology. It is not a full AIM
or AQ/Numogram efficacy test.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_DIR = ROOT / "experiments" / "cybergothic" / "engine_r7"
P316_DIR = ROOT / "experiments" / "p316"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(P316_DIR))
sys.path.insert(0, str(ENGINE_DIR))

from FullNumogram import FULL_NUMOGRAM_GATES
from digit_world import DigitWorld
from pilot_stop_screen import create_world

AIM = (
    "AIM — To test whether an information pattern has persistent state, memory "
    "of interaction, and a reproducible response to intervention beyond static, "
    "shuffled or yoked controls, across fresh sessions and independent source families."
)
SEEDS = tuple(range(62401, 62425))
BASE_TIME = 20.0
RECOVERY_WINDOW = 8.0
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 20261207
CONDITIONS = (
    ("natural_2", "natural", 2.0),
    ("pulse_2", "pulse", 2.0),
    ("clamp_2", "clamp", 2.0),
    ("natural_4", "natural", 4.0),
    ("clamp_4", "clamp", 4.0),
    ("natural_8", "natural", 8.0),
    ("clamp_8", "clamp", 8.0),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def dominant_zone(counts: list[int]) -> int:
    return min(range(10), key=lambda z: (-int(counts[z]), z))


def observe(world) -> dict[str, object]:
    counts = [0] * 10
    for agent in world.agents.values():
        counts[int(agent.zone)] += 1
    living = sum(counts)
    occupancy = [n / living for n in counts] if living else [0.0] * 10
    return {
        "counts": counts,
        "occupancy": occupancy,
        "dominant_zone": dominant_zone(counts),
        "living": living,
        "resources": [round(float(x), 9) for x in world.resources],
        "actions": int(world.actions),
        "time": round(float(world.now), 9),
    }


def total_variation(a: list[float], b: list[float]) -> float:
    return 0.5 * sum(abs(float(x) - float(y)) for x, y in zip(a, b))


class StressDigitWorld(DigitWorld):
    """DigitWorld with a transparent, time-limited syzygy resource clamp."""

    def __init__(self, *args, **kwargs):
        self.stress_zones: tuple[int, ...] = ()
        self.stress_until_time: float | None = None
        self.stress_clamp_count = 0
        self.stress_resource_removed = 0.0
        super().__init__(*args, **kwargs)

    def act(self, agent):
        active = (
            self.stress_until_time is not None
            and float(self.now) < float(self.stress_until_time)
            and int(agent.zone) in self.stress_zones
        )
        if active:
            before = {z: float(self.resources[z]) for z in self.stress_zones}
            for z in self.stress_zones:
                self.resources[z] = 0.0
            removed = sum(before.values())
            self.stress_clamp_count += 1
            self.stress_resource_removed += removed
            self.emit(
                "aq_material_resource_clamp",
                agent=int(agent.ident),
                agent_zone=int(agent.zone),
                stress_zones=list(self.stress_zones),
                resource_before={str(z): round(v, 9) for z, v in before.items()},
                resource_after={str(z): round(float(self.resources[z]), 9)
                                for z in self.stress_zones},
                resource_removed=round(removed, 9),
                clamp_index=self.stress_clamp_count,
            )
        return super().act(agent)


def checkpoint(seed: int) -> dict[str, object]:
    world = create_world(seed, StressDigitWorld)
    world.advance(until_time=BASE_TIME)
    state = copy.deepcopy(world.snapshot())
    events = copy.deepcopy(world.log)
    return {
        "seed": seed,
        "state": state,
        "events": events,
        "baseline": observe(world),
        "state_sha256": sha256_bytes(json.dumps(
            state, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
        "events_sha256": sha256_bytes(json.dumps(
            events, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
    }


def count_events(events: list[dict[str, object]], name: str,
                 zones: tuple[int, ...] | None = None) -> int:
    return sum(
        str(e.get("event")) == name
        and (zones is None or int(e.get("zone", e.get("agent_zone", -1))) in zones)
        for e in events
    )


def run_condition(initial: dict[str, object], label: str, mode: str,
                  duration: float) -> dict[str, object]:
    if mode not in ("natural", "pulse", "clamp"):
        raise ValueError("invalid condition mode: " + mode)
    world = StressDigitWorld.restore(
        copy.deepcopy(initial["state"]), copy.deepcopy(initial["events"])
    )
    baseline = initial["baseline"]
    shock_zone = int(baseline["dominant_zone"])
    pair = tuple(sorted({shock_zone, 9 - shock_zone}))
    pair_before = {z: float(world.resources[z]) for z in pair}
    pulse_removed = 0.0
    initial_log_len = len(world.log)
    start_time = float(world.now)
    world.emit(
        "aq_actuator_condition_start",
        condition=label,
        mode=mode,
        duration=float(duration),
        stress_pair=list(pair),
        shock_zone=shock_zone,
        pair_resource_before={str(z): round(v, 9) for z, v in pair_before.items()},
    )

    if mode == "pulse":
        pulse_removed = sum(pair_before.values())
        for z in pair:
            world.resources[z] = 0.0
        world.emit(
            "aq_material_pulse_depletion",
            stress_pair=list(pair),
            resource_before={str(z): round(v, 9) for z, v in pair_before.items()},
            resource_after={str(z): round(float(world.resources[z]), 9) for z in pair},
            resource_removed=round(sum(pair_before.values()), 9),
        )
    elif mode == "clamp":
        world.stress_zones = pair
        world.stress_until_time = start_time + float(duration)

    stress_log_start = len(world.log)
    world.advance(until_time=start_time + float(duration))
    post_stress = observe(world)
    stress_events = copy.deepcopy(world.log[stress_log_start:])
    clamp_count = int(world.stress_clamp_count)
    resource_removed = float(world.stress_resource_removed)
    world.stress_until_time = None
    world.emit(
        "aq_material_stress_release",
        condition=label,
        mode=mode,
        elapsed=round(float(world.now) - start_time, 9),
        stress_pair=list(pair),
        clamp_count=clamp_count,
        resource_removed=round(resource_removed, 9),
    )

    recovery_log_start = len(world.log)
    world.advance(until_time=float(world.now) + RECOVERY_WINDOW)
    post_recovery = observe(world)
    recovery_events = copy.deepcopy(world.log[recovery_log_start:])
    final_events = copy.deepcopy(world.log[initial_log_len:])
    end_state = copy.deepcopy(world.snapshot())
    pair_count = lambda obs: sum(int(obs["counts"][z]) for z in pair)
    pair_share = lambda obs: (
        pair_count(obs) / int(obs["living"]) if int(obs["living"]) else 0.0
    )
    return {
        "seed": int(initial["seed"]),
        "condition": label,
        "mode": mode,
        "duration": float(duration),
        "stress_pair": list(pair),
        "shock_zone": shock_zone,
        "baseline_living": int(baseline["living"]),
        "baseline_pair_population": pair_count(baseline),
        "baseline_pair_share": pair_share(baseline),
        "baseline_occupancy": baseline["occupancy"],
        "post_stress_living": int(post_stress["living"]),
        "post_stress_pair_population": pair_count(post_stress),
        "post_stress_pair_share": pair_share(post_stress),
        "post_stress_occupancy": post_stress["occupancy"],
        "post_stress_tv_from_baseline": total_variation(
            baseline["occupancy"], post_stress["occupancy"]),
        "post_stress_resources": post_stress["resources"],
        "post_recovery_living": int(post_recovery["living"]),
        "post_recovery_pair_population": pair_count(post_recovery),
        "post_recovery_pair_share": pair_share(post_recovery),
        "post_recovery_occupancy": post_recovery["occupancy"],
        "post_recovery_tv_from_baseline": total_variation(
            baseline["occupancy"], post_recovery["occupancy"]),
        "clamp_count": clamp_count,
        "pulse_resource_removed": round(pulse_removed, 9),
        "resource_removed_by_clamp": round(resource_removed, 9),
        "stress_infections": count_events(stress_events, "infection"),
        "stress_vector_infections": count_events(stress_events, "vector_infection"),
        "stress_pair_infections": count_events(stress_events, "infection", pair),
        "stress_pair_vector_infections": count_events(stress_events, "vector_infection", pair),
        "stress_deaths": count_events(stress_events, "death"),
        "stress_meltdowns": count_events(stress_events, "meltdown"),
        "recovery_infections": count_events(recovery_events, "infection"),
        "recovery_vector_infections": count_events(recovery_events, "vector_infection"),
        "recovery_births": count_events(recovery_events, "birth"),
        "recovery_reconstitutions": count_events(recovery_events, "reconstitute"),
        "events_sha256": sha256_bytes(json.dumps(
            final_events, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")),
        "baseline_state_sha256": initial["state_sha256"],
        "raw_events": final_events,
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
        sample = [values[rng.randrange(len(values))] for _ in values]
        draws.append(statistics.fmean(sample))
    draws.sort()
    return {
        "mean": mean,
        "low95": draws[int(0.025 * (len(draws) - 1))],
        "high95": draws[int(0.975 * (len(draws) - 1))],
        "n_blocks": len(values),
    }


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    by_condition = {
        label: [r for r in rows if r["condition"] == label]
        for label, _, _ in CONDITIONS
    }
    metrics = (
        "post_stress_living",
        "post_stress_pair_population",
        "post_stress_pair_share",
        "post_stress_tv_from_baseline",
        "post_recovery_living",
        "post_recovery_pair_population",
        "post_recovery_pair_share",
        "post_recovery_tv_from_baseline",
        "stress_infections",
        "stress_vector_infections",
        "stress_pair_infections",
        "stress_pair_vector_infections",
        "stress_deaths",
        "stress_meltdowns",
        "recovery_births",
        "recovery_reconstitutions",
        "clamp_count",
        "resource_removed_by_clamp",
    )
    conditions_summary = {}
    for label, _, _ in CONDITIONS:
        sample = by_condition[label]
        conditions_summary[label] = {"n_seed_blocks": len(sample)}
        for metric in metrics:
            conditions_summary[label][metric] = bootstrap_mean_ci(
                [float(r[metric]) for r in sample],
                BOOTSTRAP_SEED + sum(map(ord, label + metric))
            )

    contrasts = {}
    pairs = (
        ("pulse_2", "natural_2"),
        ("clamp_2", "natural_2"),
        ("clamp_4", "natural_4"),
        ("clamp_8", "natural_8"),
    )
    for treated, control in pairs:
        t = {int(r["seed"]): r for r in by_condition[treated]}
        c = {int(r["seed"]): r for r in by_condition[control]}
        shared = sorted(set(t) & set(c))
        item = {"control_condition": control, "n_seed_blocks": len(shared)}
        for metric in (
            "post_stress_living",
            "post_stress_pair_population",
            "post_stress_pair_share",
            "post_stress_tv_from_baseline",
            "post_recovery_living",
            "post_recovery_pair_population",
            "post_recovery_pair_share",
            "post_recovery_tv_from_baseline",
            "stress_infections",
            "stress_vector_infections",
            "stress_pair_infections",
            "stress_pair_vector_infections",
            "stress_deaths",
            "stress_meltdowns",
            "recovery_births",
            "recovery_reconstitutions",
        ):
            item[metric + "_difference_treated_minus_control"] = bootstrap_mean_ci(
                [float(t[s][metric]) - float(c[s][metric]) for s in shared],
                BOOTSTRAP_SEED + sum(map(ord, treated + metric))
            )
        contrasts[treated] = item

    gate = any(
        contrasts[label]["post_stress_pair_population_difference_treated_minus_control"]["high95"] is not None
        and contrasts[label]["post_stress_pair_population_difference_treated_minus_control"]["high95"] < 0
        and all(int(r["clamp_count"]) > 0 for r in by_condition[label])
        for label in ("clamp_2", "clamp_4", "clamp_8")
    )
    return {
        "schema": "AQ_NUMOGRAM_MATERIAL_ACTUATOR_V2_DEVELOPMENT",
        "status": "development_calibration_only",
        "aim": AIM,
        "source_family": "Cybergothic DigitWorld r7 with explicit logged stress adapter",
        "seed_blocks": list(SEEDS),
        "conditions": [
            {"label": label, "mode": mode, "duration": duration}
            for label, mode, duration in CONDITIONS
        ],
        "settings": {
            "baseline_time": BASE_TIME,
            "recovery_window": RECOVERY_WINDOW,
            "stress_pair": "baseline dominant zone and its 9-z syzygy partner",
            "clamp_rule": "before each native action in either stress-pair zone, set both pair resource stocks to zero and log removed amount",
            "bootstrap_replicates": BOOTSTRAP_REPS,
            "seed_block_is_unit_of_inference": True,
        },
        "conditions_summary": conditions_summary,
        "paired_contrasts": contrasts,
        "actuator_gate_passed": bool(gate),
        "gate_rule": "at least one clamp duration has a negative 95% block-bootstrap interval for paired change in pair population after stress, with clamps active in all seed blocks",
        "interpretation": (
            "Development calibration only. Infection counters are engine events, "
            "not biological virulence or evidence of an external mind. No AQ/Numogram "
            "efficacy or physical-world claim follows."
        ),
    }


def write_outputs(out_dir: Path, baselines: list[dict[str, object]],
                  rows: list[dict[str, object]]) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    baseline_path = out_dir / "R7_V2_BASELINE_CHECKPOINTS.jsonl.gz"
    raw_path = out_dir / "AQ_MATERIAL_ACTUATOR_V2_RAW.jsonl.gz"
    with gzip.open(baseline_path, "wt", encoding="utf-8") as f:
        for row in baselines:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with gzip.open(raw_path, "wt", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    result = summarize(rows)
    result["raw_files"] = {
        baseline_path.name: {
            "sha256": sha256_file(baseline_path),
            "size_bytes": baseline_path.stat().st_size,
        },
        raw_path.name: {
            "sha256": sha256_file(raw_path),
            "size_bytes": raw_path.stat().st_size,
        },
    }
    summary_path = out_dir / "AQ_MATERIAL_ACTUATOR_V2_SUMMARY.json"
    summary_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                            encoding="utf-8")
    report_path = out_dir / "AQ_MATERIAL_ACTUATOR_V2_REPORT.md"
    lines = [
        AIM, "",
        "# Material collapse actuator v2: DigitWorld r7 development calibration", "",
        "**Classification:** development calibration only; the source remains a virtual ecology.", "",
        "A clamp repeatedly zeros the two resource pools in the baseline-dominant zone’s Numogram syzygy pair, before native actions in either zone. Pulse and natural controls are matched to the same elapsed time; every condition receives an eight-unit release and recovery window.", "",
        "## Conditions", "",
        "| Condition | Post-stress living | Pair population | Pair share | Clamp events | Infection events | Vector infection events |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for label, _, _ in CONDITIONS:
        row = result["conditions_summary"][label]
        values = [row[key]["mean"] for key in (
            "post_stress_living", "post_stress_pair_population",
            "post_stress_pair_share", "clamp_count", "stress_infections",
            "stress_vector_infections")]
        lines.append("| {} | {:.3f} | {:.3f} | {:.4f} | {:.1f} | {:.2f} | {:.2f} |".format(label, *values))
    lines += ["", "## Paired contrasts against time-matched natural drift", "",
              "| Treated condition | Δ living after stress | Δ pair population after stress | Δ pair share after stress | Δ pair population after recovery |",
              "|---|---:|---:|---:|---:|"]
    for label in ("pulse_2", "clamp_2", "clamp_4", "clamp_8"):
        row = result["paired_contrasts"][label]
        keys = (
            "post_stress_living_difference_treated_minus_control",
            "post_stress_pair_population_difference_treated_minus_control",
            "post_stress_pair_share_difference_treated_minus_control",
            "post_recovery_pair_population_difference_treated_minus_control",
        )
        cells = []
        for key in keys:
            x = row[key]
            cells.append("{:.3f} [{:.3f}, {:.3f}]".format(x["mean"], x["low95"], x["high95"]))
        lines.append("| {} | {} | {} | {} | {} |".format(label, *cells))
    lines += ["", "## Registered gate and scope", "",
              "**Actuator gate:** {}.".format("passed" if result["actuator_gate_passed"] else "not passed"),
              "This is a deliberately engineered stress to the virtual source’s material boundary. Infection and vector-infection counts are simulator events; they do not establish biological virulence. This run does not test the AQ/Numogram closed loop, independent source families, physical reality, or the full AIM.", "",
              "All intervals are descriptive paired-by-seed bootstrap intervals. The seed block, not repeated time points, is the unit of inference.", ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    result["summary_sha256"] = sha256_file(summary_path)
    result["report_sha256"] = sha256_file(report_path)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if len(FULL_NUMOGRAM_GATES) != 29:
        raise AssertionError("Numogram topology fixture mismatch")
    baselines = [checkpoint(seed) for seed in SEEDS]
    if baselines:
        a = StressDigitWorld.restore(copy.deepcopy(baselines[0]["state"]),
                                     copy.deepcopy(baselines[0]["events"]))
        b = StressDigitWorld.restore(copy.deepcopy(baselines[0]["state"]),
                                     copy.deepcopy(baselines[0]["events"]))
        a.advance(until_time=a.now + 2.0)
        b.advance(until_time=b.now + 2.0)
        if a.snapshot() != b.snapshot() or a.log != b.log:
            raise AssertionError("baseline restore is not deterministic")
    rows = []
    for initial in baselines:
        for label, mode, duration in CONDITIONS:
            rows.append(run_condition(initial, label, mode, duration))
    expected = len(SEEDS) * len(CONDITIONS)
    if len(rows) != expected or any(
        r["mode"] == "clamp" and r["clamp_count"] == 0 for r in rows
    ):
        raise AssertionError("stress-actuator engagement gate failed")
    result = write_outputs(Path(args.out), baselines, rows)
    print(json.dumps({
        "status": result["status"],
        "actuator_gate_passed": result["actuator_gate_passed"],
        "seed_blocks": len(SEEDS),
        "condition_rows": len(rows),
        "raw_files": result["raw_files"],
        "summary_sha256": result["summary_sha256"],
        "report_sha256": result["report_sha256"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()

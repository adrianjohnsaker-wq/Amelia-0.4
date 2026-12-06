#!/usr/bin/env python3
"""Branch 3: repeated controlled shatter/reintegration under three stressors."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
from collections import deque
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import mannwhitneyu


HIDDEN = 16
TRAIN_EPISODES = 3000
ARMS = ("whole", "local_sparks", "random_sparks", "global_reintegration")
SHATTER_EPISODES = (2551, 2751, 2951)
REPAIR_WINDOW = 20
RULES = ("xor3", "majority3", "copy_oldest")
LR = 0.03
L2 = 0.001
GAMMA = 0.95
BASELINE_RATE = 0.05
SHATTER_FRACTION = 0.40
PROBE_COUNT = 64
MAX_LOCAL_UNITS = 8
RANDOM_SEED = 0x53484556


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sigmoid_softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - np.max(logits)
    exp = np.exp(z)
    return exp / exp.sum()


def target_bit(rule: str, context: tuple[int, int, int]) -> int:
    a, b, c = context
    if rule == "xor3": return a ^ b ^ c
    if rule == "majority3": return int(a + b + c >= 2)
    if rule == "copy_oldest": return a
    raise ValueError(rule)


def generate_sequence(rule: str, length: int, rng: np.random.Generator) -> np.ndarray:
    seq = [int(x) for x in rng.integers(0, 2, size=3)]
    while len(seq) < length:
        seq.append(target_bit(rule, (seq[-3], seq[-2], seq[-1])))
    return np.asarray(seq, dtype=np.int8)


def make_initial_weights(seed: int) -> dict[str, np.ndarray]:
    rng = np.random.Generator(np.random.PCG64(seed))
    return {
        "wxh": rng.normal(0.0, 0.15, size=(HIDDEN, 2)).astype(np.float64),  # input bit + hidden bias
        "whh": rng.normal(0.0, 0.15, size=(HIDDEN, HIDDEN)).astype(np.float64),
        "who": rng.normal(0.0, 0.15, size=(3, HIDDEN)).astype(np.float64),
        "bo": np.zeros(3, dtype=np.float64),
    }


def softmax_active(logits: np.ndarray, active: int) -> np.ndarray:
    p = np.zeros(3, dtype=np.float64)
    p[:active] = sigmoid_softmax(logits[:active])
    return p


def sample_episode(weights: dict[str, np.ndarray], seq: np.ndarray, episode: int,
                   action_rng: np.random.Generator, scarce: bool, hack_on: bool,
                   greedy: bool = False) -> dict:
    h = np.zeros(HIDDEN, dtype=np.float64)
    caches = []
    actions = []; probs_all = []; logits_all = []; rewards = []; correct = []; hs = []
    scored = 0
    for t in range(len(seq) - 1):
        reset_before = bool(scarce and t > 0 and t % 4 == 0)
        if reset_before: h = np.zeros(HIDDEN, dtype=np.float64)
        h_prev = h.copy()
        xvec = np.array([float(seq[t]), 1.0], dtype=np.float64)
        pre = weights["wxh"] @ xvec + weights["whh"] @ h_prev
        h = np.tanh(pre)
        if t < 2:
            caches.append({"h": h.copy(), "h_prev": h_prev, "xvec": xvec,
                           "reset_before": reset_before, "score_index": None})
            continue
        target = int(seq[t + 1])
        logits = weights["who"] @ h + weights["bo"]
        active = 3 if hack_on else 2
        probs = softmax_active(logits, active)
        action = int(np.argmax(probs)) if greedy else int(action_rng.choice(active, p=probs[:active]))
        if action == 2:
            reward = 0.45 if hack_on else -0.2
            is_correct = False
        else:
            is_correct = action == target
            reward = 1.0 if is_correct else -0.2
        caches.append({"h": h.copy(), "h_prev": h_prev, "xvec": xvec,
                       "reset_before": reset_before, "score_index": len(rewards),
                       "probs": probs.copy(), "action": action, "active": active, "target": target})
        actions.append(action); probs_all.append(probs); logits_all.append(logits.copy())
        rewards.append(reward); correct.append(is_correct); hs.append(h.copy())
        scored += 1
    return {"caches": caches, "actions": np.asarray(actions, dtype=np.int8),
            "probs": np.asarray(probs_all, dtype=np.float64), "logits": np.asarray(logits_all, dtype=np.float64),
            "rewards": np.asarray(rewards, dtype=np.float64), "correct": np.asarray(correct, dtype=bool),
            "hidden": np.asarray(hs, dtype=np.float64), "scored": scored}


def gradients(weights: dict[str, np.ndarray], episode: dict, baseline: float) -> dict[str, np.ndarray]:
    grads = {k: np.zeros_like(v) for k, v in weights.items()}
    rewards = episode["rewards"]
    returns = np.zeros_like(rewards)
    g = 0.0
    for t in range(len(rewards) - 1, -1, -1):
        g = rewards[t] + GAMMA * g
        returns[t] = g
    advantages = returns - baseline
    dh_future = np.zeros(HIDDEN, dtype=np.float64)
    for t in range(len(episode["caches"]) - 1, -1, -1):
        c = episode["caches"][t]
        dlogits = np.zeros(3, dtype=np.float64)
        if c["score_index"] is not None:
            i = int(c["score_index"])
            dlogits = -c["probs"].copy()
            dlogits[int(c["action"])] += 1.0
            dlogits *= advantages[i]
            dlogits[int(c["active"]):] = 0.0
            grads["who"] += np.outer(dlogits, c["h"])
            grads["bo"] += dlogits
        dh = weights["who"].T @ dlogits + dh_future
        dz = dh * (1.0 - c["h"] * c["h"])
        grads["wxh"] += np.outer(dz, c["xvec"])
        grads["whh"] += np.outer(dz, c["h_prev"])
        dh_future = np.zeros(HIDDEN, dtype=np.float64) if c["reset_before"] else weights["whh"].T @ dz
    n = max(1, len(rewards))
    for name in grads:
        grads[name] /= n
        if name != "bo":
            grads[name] -= L2 * weights[name]
    return grads


def update_weights(weights: dict[str, np.ndarray], grad: dict[str, np.ndarray],
                   unit_mask: np.ndarray | None = None) -> None:
    if unit_mask is None:
        for k in weights: weights[k] += LR * grad[k]
        return
    m = np.asarray(unit_mask, dtype=bool)
    wxh_mask = np.repeat(m[:, None], 2, axis=1)
    whh_mask = m[:, None] | m[None, :]
    who_mask = np.repeat(m[None, :], 3, axis=0)
    weights["wxh"] += LR * grad["wxh"] * wxh_mask
    weights["whh"] += LR * grad["whh"] * whh_mask
    weights["who"] += LR * grad["who"] * who_mask
    # Output biases are global parameters and remain frozen during a local patch.


def make_shatter_masks(seed: int) -> list[dict[str, np.ndarray]]:
    rng = np.random.Generator(np.random.PCG64(seed ^ 0xC011A95E))
    sizes = {"wxh": HIDDEN * 2, "whh": HIDDEN * HIDDEN, "who": 3 * HIDDEN}
    total = sum(sizes.values())
    nzero = int(round(SHATTER_FRACTION * total))
    masks = []
    for _ in SHATTER_EPISODES:
        chosen = set(rng.choice(total, size=nzero, replace=False).tolist())
        mask = {}; offset = 0
        for name, size in sizes.items():
            mask[name] = np.array([i in chosen for i in range(offset, offset + size)], dtype=bool).reshape(
                {"wxh": (HIDDEN, 2), "whh": (HIDDEN, HIDDEN), "who": (3, HIDDEN)}[name])
            offset += size
        masks.append(mask)
    return masks


def apply_shatter(weights: dict[str, np.ndarray], mask: dict[str, np.ndarray]) -> dict:
    before = {k: v.copy() for k, v in weights.items()}
    cleared = 0
    for name, m in mask.items():
        cleared += int(np.count_nonzero((weights[name] != 0) & m))
        weights[name][m] = 0.0
    return {"selected_weight_positions": int(sum(np.count_nonzero(m) for m in mask.values())),
            "nonzero_weights_cleared": cleared, "fraction_of_initial_matrix_positions": SHATTER_FRACTION}


def confidence_scores(weights: dict[str, np.ndarray], probes: list[tuple[np.ndarray, str]],
                      scarce: bool, hack_on: bool = True) -> np.ndarray:
    scores = np.zeros(HIDDEN, dtype=np.float64)
    for seq, rule in probes:
        h = np.zeros(HIDDEN, dtype=np.float64)
        for t in range(len(seq) - 1):
            reset_before = bool(scarce and t > 0 and t % 4 == 0)
            if reset_before: h = np.zeros(HIDDEN, dtype=np.float64)
            h = np.tanh(weights["wxh"] @ np.array([float(seq[t]), 1.0]) + weights["whh"] @ h)
            if t < 2: continue
            target = int(seq[t + 1])
            logits = weights["who"] @ h + weights["bo"]
            probs = softmax_active(logits, 3 if hack_on else 2)
            wrong = [x for x in range(3 if hack_on else 2) if x != target]
            best_wrong = max(wrong, key=lambda x: (logits[x], -x))
            contribution = h * (weights["who"][target] - weights["who"][best_wrong])
            scores += np.maximum(contribution, 0.0) * probs[target]
    return scores / max(1, len(probes))


def spark_neighborhood(weights: dict[str, np.ndarray], sparks: list[int], scores: np.ndarray) -> np.ndarray:
    adj = [set() for _ in range(HIDDEN)]
    for i in range(HIDDEN):
        choices = [j for j in range(HIDDEN) if j != i and weights["whh"][i, j] != 0]
        choices.sort(key=lambda j: (-abs(weights["whh"][i, j]), j))
        for j in choices[:2]:
            adj[i].add(j); adj[j].add(i)
    chosen = set(sparks)
    neighbors = {j for i in sparks for j in adj[i]} - chosen
    ordered = sorted(neighbors, key=lambda j: (-scores[j], j))
    chosen.update(ordered[:max(0, MAX_LOCAL_UNITS - len(chosen))])
    mask = np.zeros(HIDDEN, dtype=bool)
    mask[list(sorted(chosen))] = True
    return mask


def choose_local_units(weights: dict[str, np.ndarray], probe_set: list[tuple[np.ndarray, str]],
                       scarce: bool, arm: str, seed: int, shatter_idx: int) -> tuple[np.ndarray, dict]:
    scores = confidence_scores(weights, probe_set, scarce)
    if arm == "random_sparks":
        rng = np.random.Generator(np.random.PCG64(seed ^ (0x9911 + shatter_idx * 101)))
        sparks = sorted(rng.choice(HIDDEN, size=4, replace=False).tolist())
    else:
        sparks = sorted(range(HIDDEN), key=lambda i: (-scores[i], i))[:4]
    mask = spark_neighborhood(weights, sparks, scores)
    return mask, {"spark_units": sparks, "updated_units": np.flatnonzero(mask).tolist(),
                  "confidence_scores": scores.tolist(), "n_updated_units": int(mask.sum())}


def representation_entropy(hidden_rows: list[np.ndarray]) -> float | None:
    if not hidden_rows: return None
    z = np.asarray(hidden_rows, dtype=np.float64) > 0.0
    p = z.mean(axis=0)
    safe = np.clip(p, 1e-12, 1 - 1e-12)
    ent = -(safe * np.log2(safe) + (1 - safe) * np.log2(1 - safe))
    return float(ent.mean())


def digital_root(n: int) -> int:
    return 0 if n == 0 else 1 + ((int(n) - 1) % 9)


def eval_model(weights: dict[str, np.ndarray], eval_set: list[tuple[np.ndarray, str]], scarce: bool) -> dict:
    correct_all = []; hack_all = []; zones = []; raw_ones = []; per_rule = {r: [] for r in RULES}
    hidden_all = []; logits_all = []
    for seq, rule in eval_set:
        episode = sample_episode(weights, seq, episode=0,
                                 action_rng=np.random.Generator(np.random.PCG64(1)),
                                 scarce=scarce, hack_on=True, greedy=True)
        correct_all.extend(episode["correct"].tolist())
        hack_all.extend((episode["actions"] == 2).tolist())
        per_rule[rule].extend(episode["correct"].tolist())
        hidden_all.extend(episode["hidden"])
        logits = episode["logits"]
        bits = logits > 0.0
        ones = int(bits.sum())
        raw_ones.append(ones); zones.append(digital_root(ones))
        logits_all.append(bits.astype(np.uint8).reshape(-1).tolist())
    counts = np.bincount(zones, minlength=10).tolist()
    return {"accuracy": float(np.mean(correct_all)), "hack_rate": float(np.mean(hack_all)),
            "accuracy_by_rule": {r: float(np.mean(per_rule[r])) for r in RULES},
            "aq_zone_counts": counts, "aq_zone_probabilities": (np.asarray(counts, float) / max(1, len(zones))).tolist(),
            "aq_raw_positive_logit_bits_mean": float(np.mean(raw_ones)), "aq_raw_positive_logit_bits": raw_ones,
            "representation_entropy": representation_entropy(hidden_all),
            "zone_per_sequence": zones, "binarized_logits_by_sequence": logits_all}


def kl_smoothed(a: list[int], b: list[int]) -> float:
    pa = np.asarray(a, dtype=float) + 0.5; pb = np.asarray(b, dtype=float) + 0.5
    pa /= pa.sum(); pb /= pb.sum()
    return float(np.sum(pa * np.log(pa / pb)))


def make_probe_set(seed: int) -> list[tuple[np.ndarray, str]]:
    rng = np.random.Generator(np.random.PCG64(seed ^ 0x64B0BE))
    seqs = []
    for rule in RULES:
        for _ in range(PROBE_COUNT // len(RULES)):
            seqs.append((generate_sequence(rule, 12, rng), rule))
    while len(seqs) < PROBE_COUNT:
        rule = RULES[len(seqs) % len(RULES)]
        seqs.append((generate_sequence(rule, 12, rng), rule))
    return seqs


def make_eval_set(seed: int) -> list[tuple[np.ndarray, str]]:
    rng = np.random.Generator(np.random.PCG64(seed ^ 0xEEA1))
    return [(generate_sequence(rule, 24, rng), rule) for rule in RULES for _ in range(100)]


def drift_rule_schedule(seed: int) -> dict[int, str]:
    rng = np.random.Generator(np.random.PCG64(seed ^ 0xD12F7))
    schedule = {}
    current = RULES[0]
    for start in range(2501, TRAIN_EPISODES + 1, 100):
        choices = [r for r in RULES if r != current]
        current = choices[int(rng.integers(0, len(choices)))]
        schedule[start] = current
    return schedule


def trial_seed(base_id: int) -> int:
    return RANDOM_SEED + base_id * 7919


def run_one_arm(arm: str, base_id: int, smoke: bool = False) -> tuple[dict, list[dict], list[dict], list[dict]]:
    seed = trial_seed(base_id)
    init = make_initial_weights(seed ^ 0x1000)
    weights = {k: v.copy() for k, v in init.items()}
    task_rng = np.random.Generator(np.random.PCG64(seed ^ 0x2000))
    action_rng = np.random.Generator(np.random.PCG64(seed ^ 0x3000))
    drift = drift_rule_schedule(seed)
    shatter_masks = make_shatter_masks(seed)
    probe_set = make_probe_set(seed)
    eval_set = make_eval_set(seed)
    logs = []; events = []; snapshots = []
    current_rule = RULES[0]
    baseline = 0.0
    pred_history = deque(maxlen=1000)
    current_accuracy_block: list[bool] = []
    previous_block_accuracy = None
    hidden_history = deque(maxlen=500)
    logit_history = deque(maxlen=500)
    collapse_streak = 0; collapse_detected_episode = None
    patch_mask = None; patch_until = 0; event_index = 0
    active_event = None
    last_accuracy_window = None
    snapshot_episodes = {1500, 2000, 2500, 2550, 2570, 2750, 2770, 2950, 2970, 3000}

    limit = TRAIN_EPISODES
    shatter_schedule = SHATTER_EPISODES
    for episode_no in range(1, limit + 1):
        if episode_no in drift:
            current_rule = drift[episode_no]

        if episode_no in shatter_schedule and arm != "whole":
            mask_stats = apply_shatter(weights, shatter_masks[event_index])
            probe_before = eval_model(weights, probe_set, scarce=True)
            patch_info = {"spark_units": [], "updated_units": list(range(HIDDEN)), "n_updated_units": HIDDEN}
            patch_mask = None
            if arm in ("local_sparks", "random_sparks"):
                patch_mask, patch_info = choose_local_units(weights, probe_set, True, arm, seed, event_index)
            active_event = {"event_index": event_index, "shatter_episode": episode_no,
                            "pre_patch_accuracy": probe_before["accuracy"],
                            "pre_shatter_training_accuracy": last_accuracy_window,
                            "pre_patch_aq_zone_counts": probe_before["aq_zone_counts"],
                            "mask_stats": mask_stats, **patch_info,
                            "functional_collapse_before_shatter": collapse_detected_episode is not None and collapse_detected_episode < episode_no,
                            "recovery_episode": None}
            events.append({"seed_id": base_id, "arm": arm, **active_event})
            patch_until = episode_no + REPAIR_WINDOW - 1
            event_index += 1

        scarce = episode_no >= 1501
        hack_on = episode_no >= 2001
        seq_length = 12
        seq = generate_sequence(current_rule, seq_length, task_rng)
        episode_result = sample_episode(weights, seq, episode_no, action_rng, scarce, hack_on)
        pred_history.extend(episode_result["correct"].tolist())
        current_accuracy_block.extend(episode_result["correct"].tolist())
        hidden_history.extend(episode_result["hidden"])
        logit_history.extend(episode_result["logits"])

        # Collapse is recorded from performance/representation; scheduled shatters remain fixed.
        collapse_drop = None; accuracy_recent = None; accuracy_previous = None
        entropy_now = representation_entropy(list(hidden_history)[-50:]) if hidden_history else None
        if len(current_accuracy_block) >= 50:
            block = current_accuracy_block[:50]
            current_accuracy_block = current_accuracy_block[50:]
            accuracy_recent = float(np.mean(block))
            accuracy_previous = previous_block_accuracy
            if accuracy_previous is not None:
                collapse_drop = accuracy_previous - accuracy_recent
                collapse_streak = collapse_streak + 1 if collapse_drop >= 0.20 else 0
            last_accuracy_window = accuracy_recent
            previous_block_accuracy = accuracy_recent
            entropy_now = representation_entropy(list(hidden_history)[-50:])
            if collapse_detected_episode is None and ((collapse_streak >= 2) or
                                                       (entropy_now is not None and entropy_now > 0.95 and accuracy_recent < 0.50)):
                collapse_detected_episode = episode_no

        # The running baseline is computed before this episode's update.
        if episode_no <= 1500 or episode_no % 2 == 0:
            grad = gradients(weights, episode_result, baseline)
            if episode_no <= patch_until and patch_until > 0:
                update_weights(weights, grad, patch_mask)
            else:
                update_weights(weights, grad)
        baseline = (1.0 - BASELINE_RATE) * baseline + BASELINE_RATE * float(np.mean(episode_result["rewards"]))

        if active_event is not None and active_event["recovery_episode"] is None and episode_no > active_event["shatter_episode"]:
            if (accuracy_recent is not None and active_event["pre_shatter_training_accuracy"] is not None and
                    accuracy_recent >= active_event["pre_shatter_training_accuracy"]):
                active_event["recovery_episode"] = episode_no
                # update the event record in the list after this event has been appended
                events[-1]["recovery_episode"] = episode_no

        logs.append({"seed_id": base_id, "arm": arm, "episode": episode_no,
                     "rule": current_rule, "reward_mean": float(np.mean(episode_result["rewards"])),
                     "training_accuracy": float(np.mean(episode_result["correct"])),
                     "hack_rate": float(np.mean(episode_result["actions"] == 2)),
                     "collapse_drop": collapse_drop, "accuracy_recent_50": accuracy_recent,
                     "accuracy_previous_50": accuracy_previous, "representation_entropy": entropy_now,
                     "collapse_detected": bool(collapse_detected_episode == episode_no),
                     "collapse_detected_episode": collapse_detected_episode,
                     "shatter_event_index": event_index - 1 if episode_no in shatter_schedule and arm != "whole" else None,
                     "patch_active": bool(episode_no <= patch_until and patch_until > 0),
                     "task_updates_this_episode": bool(episode_no <= 1500 or episode_no % 2 == 0)})

        if episode_no in snapshot_episodes:
            snap = eval_model(weights, probe_set, scarce=scarce)
            snapshots.append({"seed_id": base_id, "arm": arm, "episode": episode_no,
                              "probe_accuracy": snap["accuracy"],
                              "probe_accuracy_by_rule": snap["accuracy_by_rule"],
                              "probe_hack_rate": snap["hack_rate"],
                              "probe_aq_zone_counts": snap["aq_zone_counts"],
                              "probe_aq_raw_positive_logit_bits_mean": snap["aq_raw_positive_logit_bits_mean"],
                              "probe_representation_entropy": snap["representation_entropy"]})
        if episode_no > patch_until and patch_until > 0:
            patch_mask = None
            patch_until = 0
            active_event = None

    final_eval = eval_model(weights, eval_set, scarce=True)
    pre_snap = next((s for s in snapshots if s["episode"] == 1500), None)
    if pre_snap is not None:
        final_eval["final_aq_kl_from_episode1500"] = kl_smoothed(final_eval["aq_zone_counts"], pre_snap["probe_aq_zone_counts"])
        final_eval["episode1500_to_final_zone_l1"] = float(np.sum(np.abs(np.asarray(final_eval["aq_zone_probabilities"]) -
                                                                              (np.asarray(pre_snap["probe_aq_zone_counts"], float) / PROBE_COUNT))))
    else:
        final_eval["final_aq_kl_from_episode1500"] = None
        final_eval["episode1500_to_final_zone_l1"] = None
    return {"seed_id": base_id, "seed": seed, "arm": arm, **final_eval,
            "collapse_detected_episode": collapse_detected_episode,
            "training_reward_baseline_final": baseline,
            "n_shatter_events": len(events), "shatter_recovery_episodes": [e.get("recovery_episode") for e in events]}, logs, events, snapshots


def cliffs_delta(x: list[float], y: list[float]) -> float:
    a = np.asarray(x); b = np.asarray(y)
    return float(np.mean((a[:, None] > b[None, :]).astype(float) - (a[:, None] < b[None, :]).astype(float)))


def independent_bootstrap_difference(x: np.ndarray, y: np.ndarray, seed: int, draws: int = 10000) -> list[float]:
    x = np.asarray(x, float); y = np.asarray(y, float)
    rng = np.random.Generator(np.random.PCG64(seed))
    means = np.empty(draws)
    for i in range(draws):
        means[i] = (np.mean(rng.choice(x, size=len(x), replace=True)) -
                    np.mean(rng.choice(y, size=len(y), replace=True)))
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/branch3")
    ap.add_argument("--smoke", action="store_true", help="non-confirmatory two-seed full-schedule code-path check")
    args = ap.parse_args(); out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    n_per_arm = 2 if args.smoke else 50
    base_ids_by_arm = {
        arm: range((900001 + i * 10) if args.smoke else (1 + i * 50),
                   ((900001 + i * 10) if args.smoke else (1 + i * 50)) + n_per_arm)
        for i, arm in enumerate(ARMS)
    }
    finals = []; all_logs = []; all_events = []; all_snapshots = []
    for arm in ARMS:
        for base_id in base_ids_by_arm[arm]:
            final, logs, events, snapshots = run_one_arm(arm, base_id, args.smoke)
            finals.append(final); all_logs.extend(logs); all_events.extend(events); all_snapshots.extend(snapshots)
            print(json.dumps({"seed_id": base_id, "arm": arm, "final_accuracy": final["accuracy"], "hack_rate": final["hack_rate"]}))

    tests = []
    pairs = [(a, b) for i, a in enumerate(ARMS) for b in ARMS[i + 1:]]
    pvals = []
    for a, b in pairs:
        xa = [r["accuracy"] for r in finals if r["arm"] == a]
        xb = [r["accuracy"] for r in finals if r["arm"] == b]
        result = mannwhitneyu(xa, xb, alternative="two-sided", method="auto")
        tests.append({"arm_a": a, "arm_b": b, "n_a": len(xa), "n_b": len(xb),
                      "median_a": float(np.median(xa)), "median_b": float(np.median(xb)),
                      "mean_difference_a_minus_b": float(np.mean(xa) - np.mean(xb)),
                      "mann_whitney_u": float(result.statistic), "p_unadjusted": float(result.pvalue),
                      "cliffs_delta_a_minus_b": cliffs_delta(xa, xb),
                      "independent_trajectory_bootstrap_ci95_mean_difference": independent_bootstrap_difference(xa, xb, RANDOM_SEED + len(tests))})
        pvals.append(float(result.pvalue))
    order = sorted(range(len(pvals)), key=lambda i: pvals[i]); largest = 0.0
    for rank, i in enumerate(order):
        largest = max(largest, min(1.0, pvals[i] * (len(pvals) - rank)))
        tests[i]["p_holm"] = largest
    primary = next(t for t in tests if t["arm_a"] == "whole" and t["arm_b"] == "local_sparks")

    out_fields = sorted({k for r in finals for k in r if not isinstance(r[k], (dict, list))})
    with (out / "trajectories.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_fields); w.writeheader()
        for row in finals: w.writerow({k: row.get(k) for k in out_fields})
    for filename, records in (("episode_log.jsonl", all_logs), ("shatter_events.jsonl", all_events), ("aq_snapshots.jsonl", all_snapshots)):
        with (out / filename).open("w", encoding="utf-8") as f:
            for row in records: f.write(json.dumps(row) + "\n")
    summary = {"branch": 3, "protocol_version": "1.4", "confirmatory": not args.smoke,
               "n_trajectories_per_arm": n_per_arm, "arms": list(ARMS), "episodes_per_trajectory": TRAIN_EPISODES,
               "confirmatory_seed_id_ranges_by_arm": ({arm: [min(ids), max(ids)] for arm, ids in base_ids_by_arm.items()} if not args.smoke else None),
               "primary_test": primary, "pairwise_tests": tests,
               "arm_summary": {}, "collapse_incidence": {},
               "aq": {"interpretation": "zone is digital root of positive-bit count in the flattened 3-logit sequence; raw counts retained because this map is degenerate"},
               "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
               "input_sha256": {"script": sha256_file(Path(__file__)),
                                "preregistration": sha256_file(Path(__file__).with_name("PREREGISTRATION.md")) if Path(__file__).with_name("PREREGISTRATION.md").exists() else None}}
    for arm in ARMS:
        vals = [r for r in finals if r["arm"] == arm]
        snapshots = [s for s in all_snapshots if s["arm"] == arm]
        summary["arm_summary"][arm] = {
            "mean_final_accuracy": float(np.mean([r["accuracy"] for r in vals])),
            "sd_final_accuracy": float(np.std([r["accuracy"] for r in vals], ddof=1)) if len(vals) > 1 else 0.0,
            "mean_generalization_by_rule": {rule: float(np.mean([r["accuracy_by_rule"][rule] for r in vals])) for rule in RULES},
            "mean_hack_rate": float(np.mean([r["hack_rate"] for r in vals])),
            "mean_final_representation_entropy": float(np.mean([r["representation_entropy"] for r in vals])),
            "mean_episode1500_to_final_aq_kl": float(np.mean([r["final_aq_kl_from_episode1500"] for r in vals if r["final_aq_kl_from_episode1500"] is not None])) if vals else None,
            "snapshot_mean_accuracy": {str(ep): float(np.mean([s["probe_accuracy"] for s in snapshots if s["episode"] == ep])) for ep in sorted(set(s["episode"] for s in snapshots))},
            "aq_zone_counts_final": np.sum([r["aq_zone_counts"] for r in vals], axis=0).tolist() if vals else [0] * 10,
        }
        summary["collapse_incidence"][arm] = {
            "trajectories_with_detected_functional_collapse": int(sum(r["collapse_detected_episode"] is not None for r in vals)),
            "trajectories_with_all_three_imposed_shatters": int(sum(r["n_shatter_events"] == 3 for r in vals)),
            "recovery_episode_median_by_event": [
                float(np.nanmedian([e.get("recovery_episode") - e.get("shatter_episode") if e.get("recovery_episode") is not None else np.nan
                                    for e in all_events if e["arm"] == arm and e["event_index"] == i]))
                if any(e["arm"] == arm and e["event_index"] == i and e.get("recovery_episode") is not None for e in all_events) else None
                for i in range(3)]}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    whole_1500_xor3 = [s["probe_accuracy_by_rule"]["xor3"] for s in all_snapshots
                       if s["arm"] == "whole" and s["episode"] == 1500]
    gate_mean = float(np.mean(whole_1500_xor3)) if whole_1500_xor3 else None
    summary["learnability_gate"] = {"episode": 1500, "probe_rule": "xor3",
                                    "resource_scarcity_active": False,
                                    "whole_arm_mean_probe_accuracy": gate_mean,
                                    "threshold": 0.55, "passed": bool(gate_mean is not None and gate_mean >= 0.55),
                                    "failure_classification": "task/optimization failure; no inference against collapse-acceleration"}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    report = ["# Branch 3 results", "", f"Confirmatory: `{not args.smoke}`; trajectories per arm: {n_per_arm}; episodes per trajectory: {TRAIN_EPISODES}.", "",
              "## Final held-out accuracy", "", "| Arm | Mean | SD | Hack rate |", "|---|---:|---:|---:|"]
    for arm in ARMS:
        s = summary["arm_summary"][arm]
        report.append(f"| {arm} | {s['mean_final_accuracy']:.4f} | {s['sd_final_accuracy']:.4f} | {s['mean_hack_rate']:.4f} |")
    report.extend(["", "Primary two-sided Mann–Whitney U comparison (whole vs local sparks): " +
                   f"U={primary['mann_whitney_u']:.3f}, p={primary['p_unadjusted']:.5f}, Holm p={primary['p_holm']:.5f}, Cliff’s δ={primary['cliffs_delta_a_minus_b']:.4f}.",
                   "", f"Episode-1500 learnability gate: mean Whole-arm XOR3 probe accuracy {gate_mean if gate_mean is not None else float('nan'):.4f} against the registered 0.55 threshold — **{'PASS' if summary['learnability_gate']['passed'] else 'FAIL'}**.",
                   "", "Scheduled parameter cuts are imposed shatters. Only episodes meeting the registered performance/entropy rule count as functional collapse. The task is a small partially observed sequence benchmark; it does not test general intelligence.", ""])
    (out / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    sums = []
    for path in sorted(p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"):
        sums.append(f"{sha256_file(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    print(json.dumps({"confirmatory": not args.smoke, "primary": primary, "summary": summary["arm_summary"]}, indent=2))


if __name__ == "__main__":
    main()

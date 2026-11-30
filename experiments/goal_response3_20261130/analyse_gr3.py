#!/usr/bin/env python3
"""GOAL-RESPONSE-3 analysis: reads block output directories, writes RESULT.json and RESULT.txt. Python 3.8 compatible; uses the sealed GOAL-RESPONSE-2 helper functions unchanged
(interval, contrast, words, drift, cmi_for, lemur_layer, codes, switch_analysis).

  python analyse_gr3.py --out DIR block1 block2 block3 block4 [--secondary DIR_reseat1 ...] [--switch DIR_block5] [--exploratory DIR_block0]

Descriptive, with controls. No threshold is set by the registration, so nothing here passes or fails; every estimate carries a 95% episode-cluster bootstrap interval
(20,000 resamples, seed 20261128) and the words are 'a difference the study can see' or 'no difference the study can see, and it could have seen one of at least [half-width]'.
The headline is the largest training volume (200 labelled episodes per policy); the learning curve reads every volume on the same held-out episodes."""
import argparse
import collections
import json
import lzma
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib3 as G3  # noqa: E402
G = G3.G
import analyse_gr2 as A2  # noqa: E402  (sealed GOAL-RESPONSE-2: the same statistics and the same codes)

ARMS = A2.ARMS
LOG10 = A2.LOG10
mean, contrast = A2.mean, A2.contrast
H = G3.HEADLINE


def read_json(path):
    """A block's file as written by run_gr3.py, or the same file compressed (result/ keeps the compressed copy)."""
    if os.path.exists(path):
        return json.load(open(path))
    with lzma.open(path + ".xz", "rt", encoding="utf-8") as fh:
        return json.load(fh)


def load(dirs):
    eps, extras, meta = [], [], []
    dec = {v: {} for v in G3.VOLUMES}
    ref = {v: {} for v in G3.VOLUMES}
    for d in dirs:
        meta.append(read_json(os.path.join(d, "summary.json")))
        eps.extend(read_json(os.path.join(d, "episodes.json")))
        extras.extend(read_json(os.path.join(d, "controls_extra.json")))
        for v in G3.VOLUMES:
            for r in read_json(os.path.join(d, "decoder_decisions_v%d.json" % v)):
                dec[v][(r["case_id"], r["condition"])] = r
            for r in read_json(os.path.join(d, "reference_decisions_v%d.json" % v)):
                ref[v][(r["case_id"], r["condition"])] = r
    return eps, dec, ref, extras, meta


def per_episode(eps, dec, ref):
    rows = []
    for e in eps:
        c = e["case_id"]
        xl = e["x_live"]
        ev = e["arms"]["L"]["events"]
        ys = [int(v["origin"]) for v in ev]
        row = {"case_id": c, "stance": e["stance"], "truth": e["stance_index"], "switch_at": e["switch_at"]}
        pred = lambda table, cond, key: table[(c, cond)][key]
        row["ll_uniform"] = LOG10
        row["ll_symbols"] = G.logloss(pred(ref, "L", "predictive_symbols"), xl)
        row["ll_habit"] = G.logloss(pred(ref, "L", "predictive_habit"), xl)
        row["ll_field_blind"] = G.logloss(pred(dec, "L", "predictive_field_blind"), xl)
        row["ll_symbols_blind"] = G.logloss(pred(ref, "L", "predictive_symbols_blind"), xl)
        row["ll_field"] = G.logloss(pred(dec, "L", "predictive_field"), xl)
        row["ll_path"] = G.logloss(pred(dec, "L", "predictive_path"), xl)
        row["ll_field_mixed"] = G.logloss(pred(dec, "L", "predictive_field_mixed"), xl)
        row["ll_symbols_mixed"] = G.logloss(pred(ref, "L", "predictive_symbols_mixed"), xl)
        for a in ARMS:
            own = e["arms"][a]["symbols"]
            row["ll_field_vs_live_" + a] = G.logloss(pred(dec, a, "predictive_field"), xl)
            row["ll_field_own_" + a] = G.logloss(pred(dec, a, "predictive_field"), own)
            row["ll_habit_own_" + a] = G.logloss(pred(ref, a, "predictive_habit"), own)
            row["ll_field_blind_own_" + a] = G.logloss(pred(dec, a, "predictive_field_blind"), own)
            row["ll_field_mixed_own_" + a] = G.logloss(pred(dec, a, "predictive_field_mixed"), own)
            row["ll_symbols_blind_own_" + a] = G.logloss(pred(ref, a, "predictive_symbols_blind"), own)
            row["ll_symbols_own_" + a] = G.logloss(pred(ref, a, "predictive_symbols"), own)
            row["stance_field_" + a] = int(dec[(c, a)]["stance_field"] == e["stance_index"])
            row["stance_symbols_" + a] = int(ref[(c, a)]["stance_symbols"] == e["stance_index"])
        row["stance_path_L"] = int(dec[(c, "L")]["stance_path"] == e["stance_index"])
        row["pred_field_stance"] = dec[(c, "L")]["stance_field"]
        row["pred_symbols_stance"] = ref[(c, "L")]["stance_symbols"]
        row["share_exit_visible"] = mean([1.0 if x in G.exits(ys[t]) else 0.0 for t, x in enumerate(xl)])
        row["a_warp_entry"] = next((t for t, y in enumerate(ys) if y in G.WARP), None)
        row["answer_in_cued_zone"] = mean([1.0 if xl[t] == ys[t] else 0.0 for t in range(G.STEPS)])
        row["answer_in_complement_zone"] = mean([1.0 if xl[t] == 9 - ys[t] else 0.0 for t in range(G.STEPS)])
        row["answer_in_warp_zones"] = mean([1.0 if x in G.WARP else 0.0 for x in xl])
        rows.append(row)
    return rows


def entropy_bits(counter):
    n = sum(counter.values())
    return -sum(v / n * math.log(v / n) for v in counter.values()) / math.log(2) if n else float("nan")


def curve_point(rows):
    col = lambda k: [r[k] for r in rows]
    return {"bits_per_step": {k: round(mean(col(k)), 4) for k in ("ll_uniform", "ll_habit", "ll_field_blind", "ll_field_mixed", "ll_path", "ll_field", "ll_symbols_blind", "ll_symbols_mixed", "ll_symbols")},
            "stance_accuracy_chance_0.25": {"field": round(mean(col("stance_field_L")), 4), "path": round(mean(col("stance_path_L")), 4), "symbols": round(mean(col("stance_symbols_L")), 4)},
            "field_minus_habit": contrast("field reader minus habit", col("ll_field"), col("ll_habit")),
            "field_minus_structure_only": contrast("field reader minus the structure-only reader (what reading the policy adds)", col("ll_field"), col("ll_field_blind")),
            "field_minus_policy_blind": contrast("field reader minus the policy-blind field reader (the cue and its average effect, no policy): what reading this partner's policy adds", col("ll_field"), col("ll_field_mixed")),
            "symbols_minus_structure_only": contrast("symbols reader minus its structure-only reader", col("ll_symbols"), col("ll_symbols_blind")),
            "field_stance_minus_chance": contrast("stance accuracy, field reader minus chance (0.25)", col("stance_field_L"), [0.25] * len(rows)),
            "symbols_stance_minus_chance": contrast("stance accuracy, symbols reader minus chance (0.25)", col("stance_symbols_L"), [0.25] * len(rows))}


def analyse(eps, dec, ref, extras, label):
    rows_by_v = {v: per_episode(eps, dec[v], ref[v]) for v in G3.VOLUMES}
    out = {"label": label, "episodes": len(eps), "headline_volume": H}
    out["learning_curve_labelled_episodes_per_policy"] = {str(v): curve_point(rows_by_v[v]) for v in G3.VOLUMES}
    f = {v: [r["ll_field"] for r in rows_by_v[v]] for v in G3.VOLUMES}
    out["what_the_labelled_episodes_buy"] = [contrast("field reader, %d labelled episodes per policy minus %d (negative = it predicts better)" % (b, a), f[b], f[a]) for a, b in ((0, H), (10, H), (50, H), (0, 10), (10, 50))]
    rows = rows_by_v[H]
    col = lambda k: [r[k] for r in rows]
    out["next_response_bits_per_step"] = {k: round(mean(col(k)), 4) for k in ("ll_uniform", "ll_habit", "ll_field_blind", "ll_field_mixed", "ll_path", "ll_field", "ll_symbols_blind", "ll_symbols_mixed", "ll_symbols")}
    out["next_response_controls_vs_live_zone"] = {a: round(mean(col("ll_field_vs_live_" + a)), 4) for a in ARMS}
    out["contrasts_next_response"] = [
        contrast("field reader minus habit (negative = the interface predicts better)", col("ll_field"), col("ll_habit")),
        contrast("field reader minus the structure-only reader (no policy): what reading the policy adds", col("ll_field"), col("ll_field_blind")),
        contrast("structure-only field reader minus habit: what the learned table and the interface's gates give without a policy", col("ll_field_blind"), col("ll_habit")),
        contrast("field reader minus the policy-blind field reader (the cue and its average effect, no policy): what reading this partner's policy adds", col("ll_field"), col("ll_field_mixed")),
        contrast("policy-blind field reader minus habit: what the cue's average effect gives", col("ll_field_mixed"), col("ll_habit")),
        contrast("field reader minus uniform", col("ll_field"), col("ll_uniform")),
        contrast("field reader minus its own path-only reading (virtual against actual)", col("ll_field"), col("ll_path")),
        contrast("field reader minus the reader of the symbols (what the interface's gates lose)", col("ll_field"), col("ll_symbols"))]
    for a in ("Y", "D", "S", "W", "U", "N", "C"):
        out["contrasts_next_response"].append(contrast("field reader on the live partner minus the same reader fed the %s arm, both scored on the live partner's zones" % a,
                                                       col("ll_field"), col("ll_field_vs_live_" + a)))
    gain = {a: [b - f_ for b, f_ in zip(col("ll_field_blind_own_" + a), col("ll_field_own_" + a))] for a in ARMS}
    out["two_way_gain_policy_over_structure_bits_per_step_own_stream"] = {a: round(mean(gain[a]), 4) for a in ARMS}
    gain_sym = {a: [b - f_ for b, f_ in zip(col("ll_symbols_blind_own_" + a), col("ll_symbols_own_" + a))] for a in ARMS}
    out["two_way_gain_policy_over_structure_symbols_reader"] = {a: round(mean(gain_sym[a]), 4) for a in ARMS}
    out["contrasts_two_way"] = [dict(contrast("two-way gain, live minus %s (the codebook's C)" % a, gain["L"], gain[a]), arm=a) for a in ("D", "S", "U", "Y", "W", "N")]
    gain_pb = {a: [b - f_ for b, f_ in zip(col("ll_field_mixed_own_" + a), col("ll_field_own_" + a))] for a in ARMS}
    out["two_way_gain_over_policy_blind_reader_bits_per_step_own_stream"] = {a: round(mean(gain_pb[a]), 4) for a in ARMS}
    out["contrasts_two_way_over_policy_blind_descriptive"] = [dict(contrast("gain over the policy-blind reader, live minus %s (descriptive; the registered C reads the structure-only gain)" % a, gain_pb["L"], gain_pb[a]), arm=a)
                                                              for a in ("D", "S", "U", "Y", "W", "N")]
    out["circle_control"] = contrast("field reader fed the live partner, minus the same with the interface rebuilt at every step (no habit)", col("ll_field"), col("ll_field_own_C"))
    out["S0_symbols_reader_live_minus_shuffled_own_streams"] = contrast(
        "S0 (this study's form): the symbols reader (it sees the answers, knows the cue and the learned table), live stream minus the same stream shuffled in time (negative = order present)",
        col("ll_symbols_own_L"), col("ll_symbols_own_S"))
    out["S0_GR2_form_structure_only_symbols_reader_live_minus_shuffled_own_streams_reported_not_gating"] = contrast(
        "S0 in the form of GOAL-RESPONSE-2 (reported, not gating): structure-only symbols reader (no cue, no policy), live stream minus the same stream shuffled in time", col("ll_symbols_blind_own_L"), col("ll_symbols_blind_own_S"))
    acc = lambda k: round(mean(col(k)), 4)
    out["stance_accuracy_chance_0.25"] = {"field_L": acc("stance_field_L"), "path_L": acc("stance_path_L"), "symbols_L": acc("stance_symbols_L"), "field_yoked": acc("stance_field_Y"),
                                          "field_no_signal": acc("stance_field_N"), "field_uncued": acc("stance_field_U"), "field_delayed": acc("stance_field_D"),
                                          "field_shuffled": acc("stance_field_S"), "field_scrambled": acc("stance_field_W"), "field_circle": acc("stance_field_C")}
    out["stance_contrasts"] = [contrast("stance accuracy, field reader on live minus yoked", col("stance_field_L"), col("stance_field_Y")),
                               contrast("stance accuracy, field reader on live minus no signal", col("stance_field_L"), col("stance_field_N")),
                               contrast("stance accuracy, field reader on live minus chance (0.25)", col("stance_field_L"), [0.25] * len(rows)),
                               contrast("stance accuracy, symbols reader minus field reader (what the gates lose)", col("stance_symbols_L"), col("stance_field_L"))]
    conf = collections.Counter((r["stance"], G.STANCES[r["pred_field_stance"]]) for r in rows)
    out["confusion_field_reader"] = {s: {t: conf[(s, t)] for t in G.STANCES} for s in G.STANCES}
    conf2 = collections.Counter((r["stance"], G.STANCES[r["pred_symbols_stance"]]) for r in rows)
    out["confusion_symbols_reader"] = {s: {t: conf2[(s, t)] for t in G.STANCES} for s in G.STANCES}
    out["accuracy_by_policy_field"] = {s: round(mean([r["stance_field_L"] for r in rows if r["stance"] == s]), 3) if any(r["stance"] == s for r in rows) else None for s in G.STANCES}
    out["accuracy_by_policy_symbols"] = {s: round(mean([r["stance_symbols_L"] for r in rows if r["stance"] == s]), 3) if any(r["stance"] == s for r in rows) else None for s in G.STANCES}
    cm = {}
    for a in ARMS:
        cm[a] = A2.cmi_for([(e["arms"][a]["events"], e["arms"][a]["symbols"]) for e in eps if a != "N"])
    for s in G.STANCES:
        cm["L:" + s] = A2.cmi_for([(e["arms"]["L"]["events"], e["arms"]["L"]["symbols"]) for e in eps if e["stance"] == s])
    for a in ("M", "Z"):
        cm[a] = A2.cmi_for([(x["events"], x["symbols"]) for x in extras if x["arm"] == a])
    out["information_cue_adds_to_partner_bits"] = cm
    d_live = [d for e in eps for d in A2.drift(e["arms"]["L"]["events"])]
    d_circle = [d for e in eps for d in A2.drift(e["arms"]["C"]["events"])]
    out["spiral"] = {"revisit_drift_L_mean": round(mean(d_live), 4), "share_of_revisits_with_drift_L": round(mean([1.0 if d > 1e-9 else 0.0 for d in d_live]), 3), "revisits_L": len(d_live),
                     "revisit_drift_circle_mean": round(mean(d_circle), 4),
                     "by_policy_L": {s: round(mean([d for e in eps if e["stance"] == s for d in A2.drift(e["arms"]["L"]["events"])]), 4) for s in G.STANCES if any(e["stance"] == s for e in eps)}}
    wa = [r["a_warp_entry"] for r in rows]
    out["warp_interface"] = {"entered": sum(v is not None for v in wa), "episodes": len(rows), "first_passage_mean_step": round(mean([v for v in wa if v is not None]), 2) if any(v is not None for v in wa) else None,
                             "by_policy_entered": {s: sum(1 for r in rows if r["stance"] == s and r["a_warp_entry"] is not None) for s in G.STANCES},
                             "by_policy_episodes": {s: sum(1 for r in rows if r["stance"] == s) for s in G.STANCES}}
    out["transduction"] = {"share_of_steps_the_partner_zone_is_an_exit_of_the_interface_zone": round(mean(col("share_exit_visible")), 4)}
    by_pol = {}
    for s in G.STANCES:
        rs = [r for r in rows if r["stance"] == s]
        zs = collections.Counter(x for e in eps if e["stance"] == s for x in e["x_live"])
        by_pol[s] = {"episodes": len(rs), "answer_in_cued_zone": round(mean([r["answer_in_cued_zone"] for r in rs]), 3) if rs else None,
                     "answer_in_complement_zone": round(mean([r["answer_in_complement_zone"] for r in rs]), 3) if rs else None,
                     "answer_in_zones_3_or_6": round(mean([r["answer_in_warp_zones"] for r in rs]), 3) if rs else None, "answer_entropy_bits": round(entropy_bits(zs), 3) if zs else None}
    out["population_answers_by_policy"] = by_pol
    out["lemur_layer_descriptive"] = A2.lemur_layer(eps)
    return out


def codes(res):
    """The codebook's reading, capped at I5, as in GOAL-RESPONSE-2 (analyse_gr2.codes) with one change fixed before the run and disclosed in REGISTRATION.md: S0 is read with the symbols reader (it sees
    the answers and knows the cue and the learned table), because a population's next answer depends on the cue and the policy far more than on its own last answer, so the structure-only form
    of GOAL-RESPONSE-2 is not a fair test of whether this partner's stream has order. Z first, then C, then U."""
    cm = res["information_cue_adds_to_partner_bits"]
    s0 = res["S0_symbols_reader_live_minus_shuffled_own_streams"]
    if not s0["ci95"][1] < 0:
        return {"code": "V", "why": "S0 failed: the partner's stream has no order beyond its shuffled self (symbols reader)", "S0": False}
    z_ok = bool(cm.get("M") and cm["M"]["above_every_surrogate"] and cm.get("Z") and not cm["Z"]["above_every_surrogate"])
    if not z_ok:
        return {"code": "V", "why": "the validity pair failed: the mirror must read as us and noise as indifferent", "S0": True, "Z": False}
    by = {x["arm"]: x for x in res["contrasts_two_way"]}
    c_ok = all(by[a]["ci95"][0] > 0 for a in ("D", "S", "U"))
    u_ok = bool(c_ok and by["W"]["ci95"][0] > 0)
    return {"S0": True, "Z": True, "C": c_ok, "U": u_ok, "code": "I5" if u_ok else ("I4" if c_ok else "I0"), "cap": "I5", "source": "built other"}


def text_lines(r):
    lines = ["== %s: %d episodes, %d steps each, headline volume %d labelled episodes per policy" % (r["label"], r["episodes"], G.STEPS, r["headline_volume"]), "code: " + json.dumps(r["code"]),
             "-- learning curve (bits a step over steps 2 to 24, uniform %.3f; stance accuracy, chance 0.25) --" % LOG10]
    for v in G3.VOLUMES:
        p = r["learning_curve_labelled_episodes_per_policy"][str(v)]
        b, s = p["bits_per_step"], p["stance_accuracy_chance_0.25"]
        lines.append("  v=%3d: habit %.3f  structure-only %.3f  policy-blind %.3f  path %.3f  FIELD %.3f  symbols-structure-only %.3f  symbols %.3f | stance field %.3f path %.3f symbols %.3f | field-habit %+.3f [%+.3f, %+.3f]  field-structure %+.3f [%+.3f, %+.3f]" % (
            v, b["ll_habit"], b["ll_field_blind"], b["ll_field_mixed"], b["ll_path"], b["ll_field"], b["ll_symbols_blind"], b["ll_symbols"], s["field"], s["path"], s["symbols"],
            p["field_minus_habit"]["mean_difference"], p["field_minus_habit"]["ci95"][0], p["field_minus_habit"]["ci95"][1], p["field_minus_structure_only"]["mean_difference"],
            p["field_minus_structure_only"]["ci95"][0], p["field_minus_structure_only"]["ci95"][1]))
    lines.append("-- at the headline volume --")
    lines += ["next-response bits per step: " + json.dumps(r["next_response_bits_per_step"]), "the same field reader fed each control arm, scored on the live partner's zones: " + json.dumps(r["next_response_controls_vs_live_zone"]),
              "stance accuracy (chance 0.25): " + json.dumps(r["stance_accuracy_chance_0.25"]), "two-way gain, policy over structure, field reader, own stream: " + json.dumps(r["two_way_gain_policy_over_structure_bits_per_step_own_stream"]),
              "same, symbols reader: " + json.dumps(r["two_way_gain_policy_over_structure_symbols_reader"])]
    for key in ("S0_symbols_reader_live_minus_shuffled_own_streams", "S0_GR2_form_structure_only_symbols_reader_live_minus_shuffled_own_streams_reported_not_gating"):
        c0 = r[key]
        lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c0["name"], c0["mean_difference"], c0["ci95"][0], c0["ci95"][1], c0["words"]))
    lines.append("two-way gain over the policy-blind reader, field reader, own stream: " + json.dumps(r["two_way_gain_over_policy_blind_reader_bits_per_step_own_stream"]))
    for sect in ("what_the_labelled_episodes_buy", "contrasts_next_response", "stance_contrasts", "contrasts_two_way", "contrasts_two_way_over_policy_blind_descriptive"):
        for c in r[sect]:
            lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c["name"], c["mean_difference"], c["ci95"][0], c["ci95"][1], c["words"]))
    c = r["circle_control"]
    lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c["name"], c["mean_difference"], c["ci95"][0], c["ci95"][1], c["words"]))
    lines += ["confusion, field reader: " + json.dumps(r["confusion_field_reader"]), "confusion, symbols reader: " + json.dumps(r["confusion_symbols_reader"]),
              "accuracy by policy, field: %s ; symbols: %s" % (json.dumps(r["accuracy_by_policy_field"]), json.dumps(r["accuracy_by_policy_symbols"])),
              "information the cue adds to the partner (bits, corrected): " + json.dumps(r["information_cue_adds_to_partner_bits"]), "the population's answers by policy: " + json.dumps(r["population_answers_by_policy"]),
              "spiral: " + json.dumps(r["spiral"]), "warp (interface): " + json.dumps(r["warp_interface"]), "transduction: " + json.dumps(r["transduction"]), ""]
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--secondary", nargs="*", default=[])
    ap.add_argument("--switch", nargs="*", default=[])
    ap.add_argument("--exploratory", nargs="*", default=[])
    ap.add_argument("blocks", nargs="*")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    result = {"schema": "GR3_RESULT_V1", "note": "descriptive with controls; no threshold set; every code reads 'built other'"}
    for label, dirs in (("primary_absorbing_blocks_1_to_4", a.blocks), ("secondary_reseating", a.secondary), ("exploratory_block_0_not_in_results", a.exploratory)):
        if dirs:
            eps, dec, ref, extras, meta = load(dirs)
            if not all(m["locked_before_reveal"] and m["commitments_verified"] for m in meta):
                result[label] = {"VOID": "a block's lock or commitments failed"}
                continue
            r = analyse(eps, dec, ref, extras, label)
            r["code"] = codes(r)
            r["blocks"] = [{"block": m["block"], "lock_sha256": m["lock_sha256"], "model_sha256": m["model_sha256"]} for m in meta]
            result[label] = r
    if a.switch:
        eps, dec, ref, extras, meta = load(a.switch)
        result["switch_block_5_reported_apart"] = {"episodes": len(eps), "event": A2.switch_analysis(eps, dec[H], ref[H]), "blocks": [{"block": m["block"], "lock_sha256": m["lock_sha256"]} for m in meta]}
    json.dump(result, open(os.path.join(a.out, "RESULT.json"), "w"), indent=1, sort_keys=True)
    lines = []
    for label, r in result.items():
        if isinstance(r, dict) and "learning_curve_labelled_episodes_per_policy" in r:
            lines += text_lines(r)
    if "switch_block_5_reported_apart" in result:
        lines += ["== switch block (reported apart): " + json.dumps(result["switch_block_5_reported_apart"])]
    open(os.path.join(a.out, "RESULT.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""GOAL-RESPONSE-2 analysis: reads block output directories, writes RESULT.json and RESULT.txt. Python 3.8 compatible; no statistics beyond what is printed.

  python analyse_gr3t.py --out DIR block1 block2 block3 block4 [--secondary DIR_reseat1 ...] [--switch DIR_block5] [--exploratory DIR_block0]

Descriptive, with controls. No threshold is set by the registration, so nothing here passes or fails; every estimate carries a 95% episode-cluster bootstrap interval
(20,000 resamples, seed 20261128) and the words are 'a difference the study can see' or 'no difference the study can see, and it could have seen one of at least [half-width]'."""
import argparse
import collections
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "pandemonium"))
import grlib as G  # noqa: E402

ARMS = ("L", "C", "U", "Y", "D", "S", "W", "N")
LOG10 = G.log2(10.0)
RESAMPLES = 20000
SEED = 20261128


def load(dirs):
    eps, dec, ref, extras, meta = [], {}, {}, [], []
    for d in dirs:
        meta.append(json.load(open(os.path.join(d, "summary.json"))))
        eps.extend(json.load(open(os.path.join(d, "episodes.json"))))
        for r in json.load(open(os.path.join(d, "decoder_decisions.json"))):
            dec[(r["case_id"], r["condition"])] = r
        for r in json.load(open(os.path.join(d, "reference_decisions.json"))):
            ref[(r["case_id"], r["condition"])] = r
        extras.extend(json.load(open(os.path.join(d, "controls_extra.json"))))
    return eps, dec, ref, extras, meta


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def interval(diffs, reps=RESAMPLES, seed=SEED):
    """95% episode-cluster bootstrap interval of a mean difference."""
    rng = random.Random(seed)
    n = len(diffs)
    means = []
    for _ in range(reps):
        s = 0.0
        for _ in range(n):
            s += diffs[rng.randrange(n)]
        means.append(s / n)
    means.sort()
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def words(lo, hi):
    if lo > 0 or hi < 0:
        return "a difference the study can see"
    return "no difference the study can see, and it could have seen one of at least %.3f" % ((hi - lo) / 2.0)


def contrast(name, a, b):
    d = [x - y for x, y in zip(a, b)]
    lo, hi = interval(d)
    return {"name": name, "mean_difference": round(mean(d), 4), "ci95": [round(lo, 4), round(hi, 4)], "words": words(lo, hi), "n": len(d)}


def per_episode(eps, dec, ref):
    rows = []
    for e in eps:
        c = e["case_id"]
        xl = e["x_live"]
        row = {"case_id": c, "stance": e["stance"], "truth": e["stance_index"], "switch_at": e["switch_at"]}
        pred = lambda table, cond, key: table[(c, cond)][key]
        row["ll_uniform"] = LOG10
        row["ll_virtual"] = sum(-G.log2(max(e["virtual"][t][xl[t]], 1e-9)) for t in range(1, G.STEPS)) / (G.STEPS - 1)
        row["ll_symbols"] = G.logloss(pred(ref, "L", "predictive_symbols"), xl)
        row["ll_habit"] = G.logloss(pred(ref, "L", "predictive_habit"), xl)
        row["ll_field_blind"] = G.logloss(pred(dec, "L", "predictive_field_blind"), xl)
        row["ll_symbols_blind"] = G.logloss(pred(ref, "L", "predictive_symbols_blind"), xl)
        row["ll_field"] = G.logloss(pred(dec, "L", "predictive_field"), xl)
        row["ll_path"] = G.logloss(pred(dec, "L", "predictive_path"), xl)
        for a in ARMS:
            own = e["arms"][a]["symbols"]
            row["ll_field_vs_live_" + a] = G.logloss(pred(dec, a, "predictive_field"), xl)
            row["ll_field_own_" + a] = G.logloss(pred(dec, a, "predictive_field"), own)
            row["ll_habit_own_" + a] = G.logloss(pred(ref, a, "predictive_habit"), own)
            row["ll_field_blind_own_" + a] = G.logloss(pred(dec, a, "predictive_field_blind"), own)
            row["ll_symbols_blind_own_" + a] = G.logloss(pred(ref, a, "predictive_symbols_blind"), own)
            row["ll_symbols_own_" + a] = G.logloss(pred(ref, a, "predictive_symbols"), own)
            row["stance_field_" + a] = int(dec[(c, a)]["stance_field"] == e["stance_index"])
            row["stance_symbols_" + a] = int(ref[(c, a)]["stance_symbols"] == e["stance_index"])
        row["stance_path_L"] = int(dec[(c, "L")]["stance_path"] == e["stance_index"])
        row["pred_field_stance"] = dec[(c, "L")]["stance_field"]
        row["pred_symbols_stance"] = ref[(c, "L")]["stance_symbols"]
        ev = e["arms"]["L"]["events"]
        row["share_exit_visible"] = mean([1.0 if x in G.exits(int(ev[t]["origin"])) else 0.0 for t, x in enumerate(xl)])
        row["a_warp_entry"] = next((t for t, v in enumerate(ev) if int(v["origin"]) in G.WARP), None)
        row["b_warp_entry"] = next((t for t, x in enumerate(xl) if x in G.WARP), None)
        rows.append(row)
    return rows


def drift(events):
    last, out = {}, []
    for ev in events:
        z = int(ev["origin"])
        if z in last:
            out.append(sum(abs(u - v) for u, v in zip(last[z], ev["neutral_probabilities"])))
        last[z] = ev["neutral_probabilities"]
    return out


def cmi_for(streams):
    xs, ys, zs = [], [], []
    for events, symbols in streams:
        for t in range(1, len(symbols)):
            xs.append(symbols[t]); ys.append(int(events[t]["origin"])); zs.append(symbols[t - 1])
    if len(xs) < 60:
        return None
    g, sig = G.corrected_cmi(xs, ys, zs)
    return {"corrected_bits": round(g, 4), "above_every_surrogate": bool(sig), "pairs": len(xs)}


def lemur_layer(eps):
    import pandemonium as P
    by = collections.defaultdict(collections.Counter)
    for e in eps:
        zones = [int(v["origin"]) for v in e["arms"]["L"]["events"]] + [int(e["arms"]["L"]["events"][-1]["destination"])]
        for lem in P.lemurs_of_path(zones):
            if lem is not None:
                by[e["stance"]][lem["serial"]] += 1
    names = {x["serial"]: x["name"] for x in P.data()["entries"]}
    out = {}
    for s, c in by.items():
        n = sum(c.values())
        out[s] = {"steps_naming_a_lemur": n, "distinct_lemurs": len(c), "top": [[k, names[k], v] for k, v in c.most_common(5)],
                  "entropy_bits": round(-sum(v / n * math.log(v / n) for v in c.values()) / math.log(2), 3)}
    return out


def analyse(eps, dec, ref, extras, label):
    rows = per_episode(eps, dec, ref)
    col = lambda k: [r[k] for r in rows]
    out = {"label": label, "episodes": len(rows)}
    out["next_response_bits_per_step"] = {k: round(mean(col(k)), 4) for k in ("ll_uniform", "ll_habit", "ll_field_blind", "ll_path", "ll_field", "ll_symbols_blind", "ll_symbols", "ll_virtual")}
    out["next_response_controls_vs_live_zone"] = {a: round(mean(col("ll_field_vs_live_" + a)), 4) for a in ARMS}
    out["contrasts_next_response"] = [
        contrast("field reader minus habit (negative = the interface predicts better)", col("ll_field"), col("ll_habit")),
        contrast("field reader minus the structure-only reader (the interface's own gates, no stance): what reading the partner's stance adds", col("ll_field"), col("ll_field_blind")),
        contrast("structure-only field reader minus habit: what the interface's own gates give", col("ll_field_blind"), col("ll_habit")),
        contrast("field reader minus uniform", col("ll_field"), col("ll_uniform")),
        contrast("field reader minus its own path-only reading (virtual against actual)", col("ll_field"), col("ll_path")),
        contrast("field reader minus the reader of the symbols (what the interface's gates lose)", col("ll_field"), col("ll_symbols")),
        contrast("symbols reader minus the partner's own virtual (the organisation not yet acquired)", col("ll_symbols"), col("ll_virtual"))]
    for a in ("Y", "D", "S", "W", "U", "N", "C"):
        out["contrasts_next_response"].append(contrast("field reader on the live partner minus the same reader fed the %s arm, both scored on the live partner's zones" % a,
                                                       col("ll_field"), col("ll_field_vs_live_" + a)))
    # the two-way measure: what reading a stance adds to the interface's own structure, on each arm's own stream (the cue-dependence of the partner, seen through the field)
    gain = {a: [b - f for b, f in zip(col("ll_field_blind_own_" + a), col("ll_field_own_" + a))] for a in ARMS}
    out["two_way_gain_stance_over_structure_bits_per_step_own_stream"] = {a: round(mean(gain[a]), 4) for a in ARMS}
    gain_sym = {a: [b - f for b, f in zip(col("ll_symbols_blind_own_" + a), col("ll_symbols_own_" + a))] for a in ARMS}
    out["two_way_gain_stance_over_structure_symbols_reader"] = {a: round(mean(gain_sym[a]), 4) for a in ARMS}
    out["contrasts_two_way"] = [dict(contrast("two-way gain, live minus %s (the codebook's C)" % a, gain["L"], gain[a]), arm=a) for a in ("D", "S", "U", "Y", "W", "N")]
    out["circle_control"] = contrast("field reader fed the live partner, minus the same with the interface rebuilt at every step (no habit)", col("ll_field"), col("ll_field_own_C"))
    # S0 (the codebook's S, adapted to a two-way stream): the partner's stream has order beyond its shuffled self, read by the structure-only symbols reader
    out["S0_structure_only_symbols_reader_live_minus_shuffled_own_streams"] = contrast("S0: structure-only symbols reader, live stream minus the same stream shuffled in time (negative = order present)",
                                                                                      col("ll_symbols_blind_own_L"), col("ll_symbols_blind_own_S"))
    # stance reading
    acc = lambda k: round(mean(col(k)), 4)
    out["stance_accuracy_chance_0.25"] = {"field_L": acc("stance_field_L"), "path_L": acc("stance_path_L"), "symbols_L": acc("stance_symbols_L"),
                                          "field_yoked": acc("stance_field_Y"), "field_no_signal": acc("stance_field_N"), "field_uncued": acc("stance_field_U"),
                                          "field_delayed": acc("stance_field_D"), "field_shuffled": acc("stance_field_S"), "field_scrambled": acc("stance_field_W"),
                                          "field_circle": acc("stance_field_C")}
    out["stance_contrasts"] = [contrast("stance accuracy, field reader on live minus yoked", col("stance_field_L"), col("stance_field_Y")),
                               contrast("stance accuracy, field reader on live minus no signal", col("stance_field_L"), col("stance_field_N")),
                               contrast("stance accuracy, field reader on live minus chance (0.25)", col("stance_field_L"), [0.25] * len(rows)),
                               contrast("stance accuracy, symbols reader minus field reader (what the gates lose)", col("stance_symbols_L"), col("stance_field_L"))]
    conf = collections.Counter((r["stance"], G.STANCES[r["pred_field_stance"]]) for r in rows)
    out["confusion_field_reader"] = {s: {t: conf[(s, t)] for t in G.STANCES} for s in G.STANCES}
    out["accuracy_by_stance_field"] = {s: round(mean([r["stance_field_L"] for r in rows if r["stance"] == s]), 3) if any(r["stance"] == s for r in rows) else None for s in G.STANCES}
    # CMI by arm (the QUATERMASS surrogate idea), pooled over episodes
    cm = {}
    for a in ARMS:
        cm[a] = cmi_for([(e["arms"][a]["events"], e["arms"][a]["symbols"]) for e in eps if a != "N"])
    for s in G.STANCES:
        cm["L:" + s] = cmi_for([(e["arms"]["L"]["events"], e["arms"]["L"]["symbols"]) for e in eps if e["stance"] == s])
    for a in ("M", "Z"):
        cm[a] = cmi_for([(x["events"], x["symbols"]) for x in extras if x["arm"] == a])
    out["information_cue_adds_to_partner_bits"] = cm
    # spiral, Warp, transduction
    d_live = [d for e in eps for d in drift(e["arms"]["L"]["events"])]
    d_circle = [d for e in eps for d in drift(e["arms"]["C"]["events"])]
    out["spiral"] = {"revisit_drift_L_mean": round(mean(d_live), 4), "share_of_revisits_with_drift_L": round(mean([1.0 if d > 1e-9 else 0.0 for d in d_live]), 3), "revisits_L": len(d_live),
                     "revisit_drift_circle_mean": round(mean(d_circle), 4), "by_stance_L": {s: round(mean([d for e in eps if e["stance"] == s for d in drift(e["arms"]["L"]["events"])]), 4) for s in G.STANCES if any(e["stance"] == s for e in eps)}}
    wa = [r["a_warp_entry"] for r in rows]; wb = [r["b_warp_entry"] for r in rows]
    out["warp"] = {"interface_entered": sum(v is not None for v in wa), "partner_entered": sum(v is not None for v in wb), "episodes": len(rows),
                   "first_passage_interface_mean_step": round(mean([v for v in wa if v is not None]), 2) if any(v is not None for v in wa) else None,
                   "first_passage_partner_mean_step": round(mean([v for v in wb if v is not None]), 2) if any(v is not None for v in wb) else None}
    out["transduction"] = {"share_of_steps_the_partner_zone_is_an_exit_of_the_interface_zone": round(mean(col("share_exit_visible")), 4)}
    out["lemur_layer_descriptive"] = lemur_layer(eps)
    out["O1_uncued_twin_order"] = o1_order(eps)
    out["O2_cued_order"] = o2_order(eps)
    return out


def plugin_mi(a, b):
    """Plug-in mutual information in bits between two equal-length sequences."""
    n = len(a)
    joint, px, py = collections.Counter(zip(a, b)), collections.Counter(a), collections.Counter(b)
    return sum((c / n) * math.log2((c / n) / ((px[x] / n) * (py[y] / n))) for (x, y), c in joint.items())


def o1_order(eps):
    """R2 check O1 (GR3T_R2_AMENDMENT.md section 4): the uncued twin's own order. Per episode, the lag-1 plug-in MI of the zone
    sequence minus its mean over 20 time-shuffled copies; the mean over episodes, with a 95% episode-cluster interval.
    Pass: point >= 0.10 bits and the lower bound > 0.05 bits."""
    gaps = []
    for k, e in enumerate(eps):
        z = list(e["x_twin"])
        if len(z) < 3:
            continue
        rng = random.Random(SEED + k)
        nulls = []
        for _ in range(20):
            p = z[:]
            rng.shuffle(p)
            nulls.append(plugin_mi(z[:-1], p[1:]))
        gaps.append(plugin_mi(z[:-1], z[1:]) - mean(nulls))
    point = mean(gaps)
    lo, hi = interval(gaps)
    return {"episodes": len(gaps), "point_bits": round(point, 4), "ci95": [round(lo, 4), round(hi, 4)],
            "pass": bool(point >= 0.10 and lo > 0.05)}


O2_POINT = 0.05   # R5 section 4: set from training seeds only, before the R5 seal
O2_LOWER = 0.0    # R5 section 4


def cond_mi_pooled(cues, resp, prev):
    """I(resp ; prev | cue) in bits (plug-in), pooled over steps: sum over cue values of p(cue) I(resp ; prev | cue = c)."""
    n = len(cues); total = 0.0
    for c in set(cues):
        idx = [i for i in range(n) if cues[i] == c]
        if len(idx) < 2:
            continue
        total += (len(idx) / n) * plugin_mi([resp[i] for i in idx], [prev[i] for i in idx])
    return total


def o2_order(eps):
    """R3 check O2 (GR3T_R3_REGISTRATION.md section 4): order on the CUED stream. Per episode, I(r_t ; r_{t-1} | c_t) with c_t the
    interface's origin at t (the cue the partner received) and r_t the partner's response; minus its mean over 20 shuffles of the
    response within the episode (cues kept). Mean over episodes, with a 95% episode-cluster interval.
    Pass (R5): point >= O2_POINT bits and the lower bound > O2_LOWER (R5 section 4)."""
    gaps = []
    for k, e in enumerate(eps):
        ev = e["arms"]["L"]["events"]
        cues = [int(x["origin"]) for x in ev][1:]
        r = list(e["x_live"])
        resp, prev = r[1:], r[:-1]
        if len(resp) < 3:
            continue
        rng = random.Random(SEED + 1000 + k)
        nulls = []
        for _ in range(20):
            q = r[:]
            rng.shuffle(q)
            nulls.append(cond_mi_pooled(cues, q[1:], q[:-1]))
        gaps.append(cond_mi_pooled(cues, resp, prev) - mean(nulls))
    point = mean(gaps)
    lo, hi = interval(gaps)
    return {"episodes": len(gaps), "point_bits": round(point, 4), "ci95": [round(lo, 4), round(hi, 4)],
            "pass": bool(point >= O2_POINT and lo > O2_LOWER)}


def codes(res):
    """The codebook's reading, capped at I5 for this study. Z first (void if it fails), then C (I4: live above the delayed, shuffled and uncued partner), then U against the
    content-scrambled partner (I5). These are readings of descriptive contrasts under the codebook's wording; no threshold was set by the operator."""
    cm = res["information_cue_adds_to_partner_bits"]
    o1 = res["O1_uncued_twin_order"]
    if not o1["pass"]:
        return {"code": "V", "why": "O1 failed: the uncued twin's stream has too little order (R3 section 4)", "O1": False}
    o2 = res["O2_cued_order"]
    if not o2["pass"]:
        return {"code": "V", "why": "O2 failed: the cued stream has too little order given the cue (R3 section 4)", "O1": True, "O2": False}
    s0 = res["S0_structure_only_symbols_reader_live_minus_shuffled_own_streams"]   # R3: descriptive only (R3 section 5)
    z_ok = bool(cm.get("M") and cm["M"]["above_every_surrogate"] and cm.get("Z") and not cm["Z"]["above_every_surrogate"])
    if not z_ok:
        return {"code": "V", "why": "the validity pair failed: the mirror must read as us and noise as indifferent", "S0": True, "Z": False}
    by = {x["arm"]: x for x in res["contrasts_two_way"]}
    c_ok = all(by[a]["ci95"][0] > 0 for a in ("D", "S", "U"))
    u_ok = bool(c_ok and by["W"]["ci95"][0] > 0)
    return {"S0": True, "Z": True, "C": c_ok, "U": u_ok, "code": "I5" if u_ok else ("I4" if c_ok else "I0"), "cap": "I5", "source": "built other"}


def switch_analysis(eps, dec, ref):
    rows = []
    for e in eps:
        c = e["case_id"]
        if not e["switch_at"]:
            continue
        sw = e["switch_at"]
        final = e["stance_index"]
        trace = dec[(c, "L")]["trace_field"]
        lead = [max(range(4), key=lambda i: tr[i]) for tr in trace]
        found = next((t for t in range(sw, G.STEPS) if all(l == final for l in lead[t:])), None)
        pred = dec[(c, "L")]["predictive_field"]
        xl = e["x_live"]
        pre = [-G.log2(max(pred[t][xl[t]], 1e-6)) for t in range(max(1, sw - 4), sw)]
        post = [-G.log2(max(pred[t][xl[t]], 1e-6)) for t in range(sw, min(G.STEPS, sw + 4))]
        rows.append({"case_id": c, "switch_at": sw, "latency_steps": None if found is None else found - sw, "pre_bits": mean(pre), "post_bits": mean(post)})
    if not rows:
        return None
    lat = [r["latency_steps"] for r in rows if r["latency_steps"] is not None]
    return {"episodes": len(rows), "never_recovered": sum(r["latency_steps"] is None for r in rows), "mean_latency_steps": round(mean(lat), 2) if lat else None,
            "pre_event_bits": round(mean([r["pre_bits"] for r in rows]), 3), "post_event_bits_next_four": round(mean([r["post_bits"] for r in rows]), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--secondary", nargs="*", default=[])
    ap.add_argument("--switch", nargs="*", default=[])
    ap.add_argument("--exploratory", nargs="*", default=[])
    ap.add_argument("blocks", nargs="*")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    result = {"schema": "GR3T_RESULT_V1", "note": "descriptive with controls; no threshold set; every code reads 'built other'"}
    for label, dirs in (("primary_absorbing_blocks_1_to_309", a.blocks), ("secondary_reseating", a.secondary), ("exploratory_block_0_not_in_results", a.exploratory)):
        if dirs:
            eps, dec, ref, extras, meta = load(dirs)
            if not all(m["locked_before_reveal"] and m["commitments_verified"] for m in meta):
                result[label] = {"VOID": "a block's lock or commitments failed"}
                continue
            r = analyse(eps, dec, ref, extras, label)
            r["code"] = codes(r)
            r["blocks"] = [{"block": m["block"], "lock_sha256": m["lock_sha256"]} for m in meta]
            result[label] = r
    if a.switch:
        eps, dec, ref, extras, meta = load(a.switch)
        result["switch_block_5_reported_apart"] = {"episodes": len(eps), "event": switch_analysis(eps, dec, ref), "blocks": [{"block": m["block"], "lock_sha256": m["lock_sha256"]} for m in meta]}
    json.dump(result, open(os.path.join(a.out, "RESULT.json"), "w"), indent=1, sort_keys=True)
    lines = []
    for label, r in result.items():
        if not isinstance(r, dict) or "episodes" not in r or "next_response_bits_per_step" not in r:
            continue
        lines += ["== %s: %d episodes, %d steps each" % (r["label"], r["episodes"], G.STEPS), "code: " + json.dumps(r["code"]),
                  "next-response bits per step (uniform %.3f): %s" % (LOG10, json.dumps(r["next_response_bits_per_step"])),
                  "the same field reader fed each control arm, scored on the live partner's zones: " + json.dumps(r["next_response_controls_vs_live_zone"]),
                  "stance accuracy (chance 0.25): " + json.dumps(r["stance_accuracy_chance_0.25"]), "two-way gain, stance over structure, field reader, own stream: " + json.dumps(r["two_way_gain_stance_over_structure_bits_per_step_own_stream"]), "same, symbols reader: " + json.dumps(r["two_way_gain_stance_over_structure_symbols_reader"])]
        c0 = r["S0_structure_only_symbols_reader_live_minus_shuffled_own_streams"]
        lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c0["name"], c0["mean_difference"], c0["ci95"][0], c0["ci95"][1], c0["words"]))
        for sect in ("contrasts_next_response", "stance_contrasts", "contrasts_two_way"):
            for c in r[sect]:
                lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c["name"], c["mean_difference"], c["ci95"][0], c["ci95"][1], c["words"]))
        c = r["circle_control"]
        lines.append("  %s: %+.3f [%+.3f, %+.3f] -> %s" % (c["name"], c["mean_difference"], c["ci95"][0], c["ci95"][1], c["words"]))
        lines += ["information the cue adds to the partner (bits, corrected): " + json.dumps(r["information_cue_adds_to_partner_bits"]),
                  "spiral: " + json.dumps(r["spiral"]), "warp: " + json.dumps(r["warp"]), "transduction: " + json.dumps(r["transduction"]), ""]
    if "switch_block_5_reported_apart" in result:
        lines += ["== switch block (reported apart): " + json.dumps(result["switch_block_5_reported_apart"])]
    open(os.path.join(a.out, "RESULT.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

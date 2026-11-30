#!/usr/bin/env python3
"""GOAL-RESPONSE-3 bridge: the interface A (a 0.4 Numogram, unchanged), the partner B (a Cybergothic population, a separate process), the controls, the sealing and the scoring.
Python 3.8 compatible. Uses the sealed GOAL-RESPONSE-2 helpers (Interface, stream_run, live_run, the prompts) unchanged.

  python run_gr3.py --selftest
  python run_gr3.py --train 200 --out OUT       labelled training episodes (200 per policy for the tables, 50 more to choose the back-off strength), never a test seed
  python run_gr3.py --block 0 --out OUT         an exploratory block (0), disclosed in full
  python run_gr3.py --block 1..4 --out OUT      a sealed block of 12 episodes (3 of each policy) with its controls, read at every training volume
  python run_gr3.py --block 5 --switch --out OUT   12 episodes with an unannounced policy switch, reported apart
  add --reseat for the secondary arm (the interface, if it has entered the Warp, is re-seated in a Time-Circuit zone; the population has no Warp)
"""
import argparse
import json
import lzma
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib3 as G3  # noqa: E402
G = G3.G
import run_gr2 as R2  # noqa: E402  (sealed GOAL-RESPONSE-2: Interface, stream_run, live_run, shuffled, windowed, render_prompt, load_questions)

ARMS = R2.ARMS
N_BLOCK = R2.N_BLOCK
HAZARD_SWITCH = 0.08
VALIDATION = 50


def seeds3(block, i, kind):
    return 62000000 + 10000 * block + 100 * i + {"C": 0, "M": 50, "Z": 70}[kind]


class PopSource(object):
    def __init__(self):
        py = os.environ.get("POP_PYTHON") or sys.executable
        self.process = subprocess.Popen([py, os.path.join(HERE, "source_population.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        universal_newlines=True, bufsize=1)

    request = R2.Source.request
    close = R2.Source.close


def run_reader(script, payload):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script)], input=G.canonical(payload), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=3600, check=True)
    return json.loads(proc.stdout)["records"]


# ------------------------------------------------------------------------------------------------ training

def generate_training(n_per_policy, extra, reseat=False):
    numogram = G.load_numogram()
    G.verify_sources()
    total = 4 * (n_per_policy + extra)
    cases = ["T%04d" % i for i in range(total)]
    base = 92500000 if reseat else 92000000          # the re-seating arm is trained on its own episodes (the same rule, other seeds)
    seed_a = {c: base + 7 * i for i, c in enumerate(cases)}
    src = PopSource()
    try:
        plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": reseat, "switch": False, "reveal": True,
                            "seeds": {c: seed_a[c] + 1 for c in cases}, "starts": {c: 0 for c in cases}})
        episodes = []
        for c in cases:
            ev, xs, _ = R2.live_run(numogram, src, c, seed_a[c], reseat, "L", False)
            episodes.append((G.STANCES.index(plan["stances"][c][0]), xs, [int(e["origin"]) for e in ev]))
    finally:
        src.close()
    return episodes


def train(n_per_policy, out, reseat=False):
    os.makedirs(out, exist_ok=True)
    episodes = generate_training(n_per_policy, VALIDATION, reseat)
    per = {s: [e for e in episodes if e[0] == s] for s in range(4)}
    fit_set = [e for s in range(4) for e in per[s][:n_per_policy]]
    valid = [e for s in range(4) for e in per[s][n_per_policy:]]
    ref0 = G.Reference()
    table = {}
    best = None
    for alpha in (1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0):
        model = G3.fit(fit_set, G3.HEADLINE, alpha)
        ref = G3.LearnedRef(model)
        ll, acc = [], []
        for s, xs, ys in valid:
            ev = [{"origin": y} for y in ys]
            pred, trace = G3.read_episode3(ev, ref, 0.0, "symbols", xs)
            ll.append(G.logloss(pred, xs))
            acc.append(int(max(range(4), key=lambda i: trace[-1][i]) == s))
        table[str(alpha)] = {"logloss_bits": round(sum(ll) / len(ll), 4), "stance_accuracy": round(sum(acc) / len(acc), 4)}
        if best is None or sum(ll) < best[0]:
            best = (sum(ll), alpha)
    alpha = best[1]
    models = {str(v): G3.fit(fit_set, v, alpha).to_json() for v in G3.VOLUMES}
    obj = {"schema": "GR3_MODEL_V1", "alpha": alpha, "volumes": list(G3.VOLUMES), "hazard_switch": HAZARD_SWITCH, "fit_alpha_table": table, "reseat": reseat,
           "training_episodes_per_policy": n_per_policy, "validation_episodes_per_policy": VALIDATION, "models": models}
    tag = "_RESEAT" if reseat else ""
    json.dump(obj, open(os.path.join(out, "TRAINING_MODEL%s.json" % tag), "w"), sort_keys=True, separators=(",", ":"))
    with lzma.open(os.path.join(out, "training_episodes%s.json.xz" % tag.lower()), "wt", encoding="utf-8") as fh:
        json.dump([[s, xs, ys] for s, xs, ys in episodes], fh, separators=(",", ":"))
    return {"alpha": alpha, "table": table, "episodes": len(episodes), "reseat": reseat}


# ------------------------------------------------------------------------------------------------ a block

def run_block(block, out, model_path, reseat, switch):
    numogram = G.load_numogram()
    G.verify_sources()
    mobj = json.load(open(model_path))
    if bool(mobj.get("reseat")) != bool(reseat) or list(mobj.get("volumes", [])) != list(G3.VOLUMES) or mobj.get("schema") != "GR3_MODEL_V1":
        raise RuntimeError("the training table does not match this arm or the registered volumes: " + model_path)
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    n = N_BLOCK
    cases = ["B%dC%02d" % (block, i) for i in range(n)]
    mcases = ["B%dM%02d" % (block, i) for i in range(n)]
    zcases = ["B%dZ%02d" % (block, i) for i in range(n)]
    seed_a = {c: seeds3(block, i, "C") for i, c in enumerate(cases)}
    t0 = time.time()
    src = PopSource()
    journal = open(os.path.join(out, "progress.jsonl"), "a")

    def log(stage, **kw):
        rec = {"stage": stage, "time_ns": time.time_ns()}
        rec.update(kw)
        journal.write(G.canonical(rec) + "\n")
        journal.flush()
    log("started", block=block, reseat=reseat, switch=switch, model_sha256=G.sha_text(G.canonical(mobj)))
    try:
        plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": reseat, "switch": switch, "reveal": False,
                            "seeds": {c: seed_a[c] + 1 for c in cases}, "starts": {c: 0 for c in cases}})
        commitments = plan["commitments"]
        log("commitments", commitments=commitments)
        live, xs_live, twin, reseated, circle = {}, {}, {}, {}, {}
        for c in cases:
            ev, xs, rs = R2.live_run(numogram, src, c, seed_a[c], reseat, "L", False)
            live[c], xs_live[c], reseated[c] = ev, xs, rs
            twin[c] = src.request({"op": "twin", "case_id": c})["zones"]
            log("episode_done", case_id=c)
        for c in cases:
            circle[c] = R2.live_run(numogram, src, c, seed_a[c], reseat, "C", True)[:2]
        arms_events, arms_symbols = {}, {}
        for i, c in enumerate(cases):
            donor = cases[(i + 1) % n]
            delayed = twin[c][:G.DELAY] + xs_live[c][:G.STEPS - G.DELAY]
            streams = {"L": (live[c], xs_live[c]), "C": circle[c], "U": R2.stream_run(numogram, seed_a[c], reseat, twin[c])[:2],
                       "Y": R2.stream_run(numogram, seed_a[c], reseat, xs_live[donor])[:2], "D": R2.stream_run(numogram, seed_a[c], reseat, delayed)[:2],
                       "S": R2.stream_run(numogram, seed_a[c], reseat, R2.shuffled(xs_live[c], seed_a[c] ^ 0x51))[:2],
                       "W": R2.stream_run(numogram, seed_a[c], reseat, R2.windowed(xs_live[c], seed_a[c] ^ 0x57))[:2],
                       "N": (R2.stream_run(numogram, seed_a[c], reseat, None)[0], twin[c])}
            for a in ARMS:
                arms_events[(c, a)], arms_symbols[(c, a)] = streams[a]
        for i, c in enumerate(mcases):
            arms_events[(c, "M")], arms_symbols[(c, "M")] = R2.stream_run(numogram, seeds3(block, i, "M"), reseat, None, mirror=True)[:2]
        for i, c in enumerate(zcases):
            arms_events[(c, "Z")], arms_symbols[(c, "Z")] = R2.stream_run(numogram, seeds3(block, i, "Z"), reseat, None, noise=True)[:2]
        log("arms_built")
        keys = [(c, a) for c in cases for a in ARMS] + [(c, "M") for c in mcases] + [(c, "Z") for c in zcases]
        trials = [{"case_id": c, "condition": a, "events": arms_events[(c, a)]} for c, a in keys]
        raw = G.canonical(trials)
        for key in ("zone", "stance", "policy", "salt", "symbols"):
            if '"%s"' % key in raw:
                raise RuntimeError("a source field reached the decoder payload: " + key)
        hazard = HAZARD_SWITCH if switch else 0.0
        dec, ref = {}, {}
        for v in G3.VOLUMES:
            cal = {"model": mobj["models"][str(v)], "hazard": hazard, "kappa_a": G.KAPPA_A, "steps": G.STEPS, "volume": v}
            dec[v] = run_reader("decoder3.py", {"calibration": cal, "trials": trials})
            ref[v] = run_reader("reference_reader3.py", {"calibration": cal, "trials": [{"case_id": c, "condition": a, "events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for c, a in keys]})
            log("volume_read", volume=v)
        questions = R2.load_questions()
        prng = random.Random(8000 + block)
        orders = [prng.sample(range(4), 4) for _ in range(n)]
        d200 = {(r["case_id"], r["condition"]): r for r in dec[G3.HEADLINE]}
        r200 = {(r["case_id"], r["condition"]): r for r in ref[G3.HEADLINE]}
        prompts = []
        for i, c in enumerate(cases):
            for cond, reader, table, fld in (("L", "numogram", d200, "stance_field"), ("Y", "numogram", d200, "stance_field"), ("LO", "symbols", r200, "stance_symbols")):
                key = (c, "L" if cond == "LO" else cond)
                suggestion = table[key][fld]
                text = R2.render_prompt(questions[i % len(questions)], orders[i], suggestion)
                prompts.append({"case_id": c, "condition": cond, "reader": reader, "question": i % len(questions), "order": orders[i], "suggestion": suggestion,
                                "prompt": text, "prompt_sha256": G.sha_text(text)})
        lock = G.sha_text(G.canonical({"decoders": dec, "references": ref, "prompts": prompts, "model_sha256": G.sha_text(G.canonical(mobj)), "hazard": hazard}))
        t_lock = time.time_ns()
        files = [("decoder_input.json", trials), ("relay_prompts.json", prompts), ("decision_lock.json", {"sha256": lock, "locked_ns": t_lock, "hazard": hazard, "volumes": list(G3.VOLUMES)})]
        files += [("decoder_decisions_v%d.json" % v, dec[v]) for v in G3.VOLUMES] + [("reference_decisions_v%d.json" % v, ref[v]) for v in G3.VOLUMES]
        for name, obj in files:
            open(os.path.join(out, name), "w").write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
        log("pre_reveal_lock", sha256=lock, time_ns=t_lock)
        reveal = src.request({"op": "lock", "decisions_sha256": lock})["reveals"]
        log("source_revealed")
        for c in cases:
            r = reveal[c]
            if G.sha_text("|".join([c, str(r["stance"]), str(r["stance2"]), str(r["switch_at"]), r["salt"]])) != commitments[c]:
                raise RuntimeError("commitment mismatch: " + c)
        episodes = []
        for i, c in enumerate(cases):
            r = reveal[c]
            truth = G.STANCES.index(r["stance2"] if r["switch_at"] else r["stance"])
            episodes.append({"case_id": c, "question": i % len(questions), "order": orders[i], "stance": r["stance"], "stance_index": truth, "stance2": r["stance2"],
                             "switch_at": r["switch_at"], "seed_a": seed_a[c], "reseated_a": reseated[c], "x_live": xs_live[c], "x_twin": twin[c], "virtual": [],
                             "arms": {a: {"events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for a in ARMS}})
        extras = [{"case_id": c, "arm": a, "events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for c, a in keys if a in ("M", "Z")]
        result = {"schema": "GR3_BLOCK_V1", "block": block, "reseat": reseat, "switch": switch, "volumes": list(G3.VOLUMES), "headline_volume": G3.HEADLINE, "hazard": hazard,
                  "lock_sha256": lock, "locked_before_reveal": t_lock < time.time_ns(), "commitments_verified": True, "steps": G.STEPS, "episodes": n,
                  "model_sha256": G.sha_text(G.canonical(mobj)), "seconds": round(time.time() - t0, 1)}
        for name, obj in (("summary.json", result), ("episodes.json", episodes), ("controls_extra.json", extras)):
            open(os.path.join(out, name), "w").write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
        log("complete")
        return result
    finally:
        src.close()
        journal.close()


# ------------------------------------------------------------------------------------------------ self-test

def selftest():
    G.verify_sources()
    numogram = G.load_numogram()
    sys.path.insert(0, os.path.join(G.REPO, "experiments", "pandemonium"))
    import pandemonium
    pandemonium.validate()
    import decoder as D2
    iface = R2.Interface(numogram, 123, False)
    iface.begin()
    ev = iface.finish(5)
    for bad in (dict(ev, zone=5), dict(ev, policy="attend")):
        try:
            D2.validate_event(bad)
            raise RuntimeError("decoder accepted a source field")
        except ValueError:
            pass
    # the learned model: rows are distributions; the indifferent policy ignores the cue; the back-off gives a uniform row with no data
    m = G3.Model(4.0)
    assert all(abs(sum(m.row(s, 3, 5)) - 1.0) < 1e-9 for s in range(4)) and m.row(0, 3, 5) == [0.1] * 10
    m.add(0, [5, 5, 5], [5, 5, 5])
    m.add(3, [1, 2, 3], [7, 8, 9])
    assert abs(sum(m.row(0, 5, 5)) - 1.0) < 1e-9 and m.row(0, 5, 5)[5] > 0.1 and m.row(3, 1, 0) == m.row(3, 1, 9)
    m2 = G3.Model.from_json(json.loads(json.dumps(m.to_json())))
    assert all(abs(a - b) < 1e-12 for a, b in zip(m.row(0, 5, 5), m2.row(0, 5, 5)))
    # causality of the filter on events (as in GOAL-RESPONSE-2)
    ref = G3.LearnedRef(m)
    events, xs, _ = R2.stream_run(numogram, 321, False, [random.Random(1).randrange(10) for _ in range(G.STEPS)])
    p1, _ = G3.read_episode3(events, ref, 0.0, "field")
    mutated = [dict(e) for e in events]
    for t in range(10, G.STEPS):
        mutated[t]["probabilities"] = list(reversed(mutated[t]["probabilities"]))
        mutated[t]["destination"] = (mutated[t]["destination"] + 1) % 10
    p2, _ = G3.read_episode3(mutated, ref, 0.0, "field")
    assert all(p1[t] == p2[t] for t in range(11)), "a prediction used later evidence"
    # the population process: commitments, balance, answers in range, lock only after every step
    src = PopSource()
    try:
        ids = ["S0", "S1", "S2", "S3"]
        plan = src.request({"op": "plan", "cases": ids, "steps": G.STEPS, "reseat": False, "switch": False, "reveal": False,
                            "seeds": {c: 900 + i for i, c in enumerate(ids)}, "starts": {c: 0 for c in ids}})
        assert set(plan["commitments"]) == set(ids) and "stances" not in plan
        twins = {}
        for c in ids:
            for t in range(G.STEPS):
                z = src.request({"op": "step", "case_id": c, "run": "L", "cue": t % 10})["zone"]
                assert 0 <= z < 10
            twins[c] = src.request({"op": "twin", "case_id": c})["zones"]
        reveal = src.request({"op": "lock", "decisions_sha256": "a" * 64})["reveals"]
        assert sorted(reveal[c]["stance"] for c in ids) == sorted(G.STANCES), "the policies are not balanced"
        for c in ids:
            r = reveal[c]
            assert G.sha_text("|".join([c, str(r["stance"]), str(r["stance2"]), str(r["switch_at"]), r["salt"]])) == plan["commitments"][c]
            if r["stance"] == "indifferent":
                assert r["zones"]["L"] == twins[c], "the population is not deterministic: the indifferent live run differs from its uncued twin"
    finally:
        src.close()
    # the same seed and the same cues give the same answers, in a second process (the engine was written for another interpreter: this is the check that it holds under this one)
    runs = []
    for _ in range(2):
        s2 = PopSource()
        try:
            s2.request({"op": "plan", "cases": ["D0"], "steps": G.STEPS, "reseat": False, "switch": False, "reveal": True, "seeds": {"D0": 4242}, "starts": {"D0": 0}})
            runs.append([s2.request({"op": "step", "case_id": "D0", "run": "L", "cue": (3 * t) % 10})["zone"] for t in range(G.STEPS)])
        finally:
            s2.close()
    assert runs[0] == runs[1], "the population process is not reproducible from its seed"
    print(G.canonical({"status": "PASS", "sources_verified": True, "pandemonium_valid": True, "decoder_rejects_source_fields": True, "model_rows_are_distributions": True,
                       "predictions_causal": True, "policies_balanced_and_committed": True, "population_reproducible_from_seed_and_indifferent_equals_uncued_twin": True}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--train", type=int, default=0)
    ap.add_argument("--block", type=int, default=-1)
    ap.add_argument("--reseat", action="store_true")
    ap.add_argument("--switch", action="store_true")
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.train:
        res = train(a.train, a.out, a.reseat)
        print("GR3_TRAINING=" + G.canonical(res))
    elif a.block >= 0:
        model = a.model or os.path.join(HERE, "TRAINING_MODEL_RESEAT.json" if a.reseat else "TRAINING_MODEL.json")
        res = run_block(a.block, os.path.join(a.out, "block%d%s%s" % (a.block, "_reseat" if a.reseat else "", "_switch" if a.switch else "")), model, a.reseat, a.switch)
        print("GR3_BLOCK=" + G.canonical(res))
    else:
        ap.error("choose --selftest, --train N or --block B")


if __name__ == "__main__":
    main()

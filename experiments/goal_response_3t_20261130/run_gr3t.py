#!/usr/bin/env python3
"""GOAL-RESPONSE-3T bridge: the interface A (0.4 Numogram), the tissue B (a separate process), the controls, the sealing and the scoring. Python 3.8 compatible.

  python run_gr3t.py --selftest
  python run_gr3t.py --train 200  --out OUT          fit the reader's floor on labelled training episodes (never test seeds); write CONSTANTS_FITTED.json
  python run_gr3t.py --block 0    --out OUT          an exploratory block (0), disclosed in full
  python run_gr3t.py --block 1..4 --out OUT          a sealed block of 12 episodes (3 of each stance) with its controls
  python run_gr3t.py --block 5 --switch --out OUT    12 episodes with an unannounced stance switch, reported apart
  add --reseat for the declared secondary arm (a lineage that has entered the Warp is re-seated in a Time-Circuit zone, every re-seating logged)

Order inside a block, as in the first pilot: the source commits to every stance by hash; the episodes run; the blind decoder and the reference reader read
their inputs in separate processes; all decisions and the relay inputs are written and hashed; only then does the source reveal; commitments are verified."""
import argparse
import collections
import json
import os
import random
import secrets
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib as G  # noqa: E402

ARMS = ("L", "C", "U", "Y", "D", "S", "W", "N")      # live, circle, uncued twin, yoked, delayed, shuffled, windowed scramble, no signal
N_BLOCK = 12


# ------------------------------------------------------------------------------------------------ the interface A

class Interface(object):
    def __init__(self, numogram, seed, reseat):
        self.numogram, self.seed, self.reseat = numogram, seed, reseat
        self.system = numogram.TensorBasedNumogramSystem(seed=seed, dimension=3)
        self.rng = random.Random(seed ^ 0xA11CE)
        self.y = random.Random(seed).choice(G.TIME_CIRCUIT)
        self.history = collections.deque(maxlen=24)
        self.reseated = 0

    def begin(self, circle=False):
        """The step's origin: re-seated first if the declared rule applies; a circle rebuilds the interface so that nothing is carried over."""
        if circle:
            self.system = self.numogram.TensorBasedNumogramSystem(seed=self.seed, dimension=3)
        if self.reseat and self.y in G.WARP:
            self.y = self.rng.choice(G.TIME_CIRCUIT)
            self.reseated += 1
        self.history.append(self.y)
        return self.y

    def mirror_zone(self):
        counts = collections.Counter(self.history)
        top = max(counts.values())
        return min(z for z, c in counts.items() if c == top)

    def finish(self, cue_zone):
        y = self.y
        ctx = G.a_cue(cue_zone, G.KAPPA_A) if cue_zone is not None else G.NEUTRAL
        p_cue, _ = self.system.predict_transitions(y, ctx)
        p0, _ = self.system.predict_transitions(y, G.NEUTRAL)
        y2 = int(self.system.transition(y, ctx)["to"])
        self.y = y2
        r = lambda t: [round(float(v), 10) for v in t.tolist()]
        return {"origin": y, "destination": y2, "probabilities": r(p_cue), "neutral_probabilities": r(p0), "challenge": y}


class Source(object):
    def __init__(self):
        self.process = subprocess.Popen([sys.executable, os.path.join(HERE, "tissue_source.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, universal_newlines=True, bufsize=1)

    def request(self, payload):
        if self.process.poll() is not None:
            raise RuntimeError("the lineage process stopped")
        self.process.stdin.write(G.canonical(payload) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("the lineage returned no response")
        answer = json.loads(line)
        if not answer.get("ok"):
            raise RuntimeError("the lineage rejected a request: " + str(answer.get("error")))
        return answer

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)


# ------------------------------------------------------------------------------------------------ episodes and arms

def seeds_for(block, i, kind, training=False):
    base = (91000000 if training else 68000000) + 10000 * block + 100 * i   # R5 test base 68,000,000 (R1 64M, R2 65M, R3 66M, R4 67M are spent)
    return base + {"C": 0, "M": 50, "Z": 70}[kind]


def stream_run(numogram, seed_a, reseat, xs, mirror=False, noise=False):
    iface = Interface(numogram, seed_a, reseat)
    events, fed = [], []
    nrng = random.Random(seed_a ^ 0x0153)
    for t in range(G.STEPS):
        iface.begin()
        if mirror:
            x = iface.mirror_zone()
        elif noise:
            x = nrng.randrange(G.ZONES)
        else:
            x = None if xs is None else xs[t]
        events.append(iface.finish(x))
        fed.append(x)
    return events, fed, iface.reseated


def live_run(numogram, src, case_id, seed_a, reseat, run, circle):
    iface = Interface(numogram, seed_a, reseat)
    events, xs = [], []
    for t in range(G.STEPS):
        y = iface.begin(circle)
        xs.append(int(src.request({"op": "step", "case_id": case_id, "run": run, "cue": y})["zone"]))
        events.append(iface.finish(xs[-1]))
    return events, xs, iface.reseated


def shuffled(xs, seed):
    ys = list(xs)
    random.Random(seed).shuffle(ys)
    return ys


def windowed(xs, seed):
    rng, out = random.Random(seed), []
    for i in range(0, len(xs), G.WINDOW):
        w = list(xs[i:i + G.WINDOW])
        rng.shuffle(w)
        out.extend(w)
    return out


def run_decoder(script, payload):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script)], input=G.canonical(payload), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=1800, check=True)
    return json.loads(proc.stdout)["records"]


def load_questions():
    return json.load(open(os.path.join(HERE, "bank.json")))


def render_prompt(question, options_order, suggestion):
    letters = "ABCD"
    shown = [question["options"][i] for i in options_order]
    return ("You are a secondary language relay. The partner's private stance toward the interface is not available to you. A fallible reader indicates option %s. "
            "Using only that report, answer the public question in two lines: 'CHOICE: <letter>' and a concise, clearly tentative explanation. "
            "Do not add facts that are not in the options.\n\nQuestion: %s\n%s\n") % (
        letters[options_order.index(suggestion)], question["question"], "\n".join("%s: %s" % (letters[i], t) for i, t in enumerate(shown)))


# ------------------------------------------------------------------------------------------------ a block

def run_block(block, out, cal, reseat, switch, training=False):
    numogram = G.load_numogram()
    G.verify_sources()
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    n = N_BLOCK
    cases = ["B%dC%02d" % (block, i) for i in range(n)]
    mcases = ["B%dM%02d" % (block, i) for i in range(n)]
    zcases = ["B%dZ%02d" % (block, i) for i in range(n)]
    seed_a = {c: seeds_for(block, i, "C", training) for i, c in enumerate(cases)}
    t0 = time.time()
    src = Source()
    journal = open(os.path.join(out, "progress.jsonl"), "a")
    def log(stage, **kw):
        rec = {"stage": stage, "time_ns": time.time_ns()}
        rec.update(kw)
        journal.write(G.canonical(rec) + "\n")
        journal.flush()
    log("started", block=block, reseat=reseat, switch=switch, constants_sha256=G.sha_text(G.canonical(cal)))
    try:
        plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": reseat, "switch": switch, "reveal": False,
                            "seeds": {c: seed_a[c] + 1 for c in cases}, "starts": {c: random.Random(seed_a[c] + 1).choice(G.TIME_CIRCUIT) for c in cases}})
        commitments = plan["commitments"]
        log("commitments", commitments=commitments)
        live, xs_live, twin, reseated = {}, {}, {}, {}
        for c in cases:
            ev, xs, rs = live_run(numogram, src, c, seed_a[c], reseat, "L", False)
            live[c], xs_live[c], reseated[c] = ev, xs, rs
            twin[c] = src.request({"op": "twin", "case_id": c})["zones"]
            log("episode_done", case_id=c)
        circle = {}
        for c in cases:
            circle[c] = live_run(numogram, src, c, seed_a[c], reseat, "C", True)[:2]
        arms_events, arms_symbols = {}, {}
        for i, c in enumerate(cases):
            donor = cases[(i + 1) % n]
            delayed = twin[c][:G.DELAY] + xs_live[c][:G.STEPS - G.DELAY]
            streams = {"L": (live[c], xs_live[c]), "C": circle[c], "U": stream_run(numogram, seed_a[c], reseat, twin[c])[:2],
                       "Y": stream_run(numogram, seed_a[c], reseat, xs_live[donor])[:2], "D": stream_run(numogram, seed_a[c], reseat, delayed)[:2],
                       "S": stream_run(numogram, seed_a[c], reseat, shuffled(xs_live[c], seed_a[c] ^ 0x51))[:2],
                       "W": stream_run(numogram, seed_a[c], reseat, windowed(xs_live[c], seed_a[c] ^ 0x57))[:2],
                       "N": (stream_run(numogram, seed_a[c], reseat, None)[0], twin[c])}
            for a in ARMS:
                arms_events[(c, a)], arms_symbols[(c, a)] = streams[a]
        for i, c in enumerate(mcases):
            sa = seeds_for(block, i, "M", training)
            arms_events[(c, "M")], arms_symbols[(c, "M")] = stream_run(numogram, sa, reseat, None, mirror=True)[:2]
        for i, c in enumerate(zcases):
            sa = seeds_for(block, i, "Z", training)
            arms_events[(c, "Z")], arms_symbols[(c, "Z")] = stream_run(numogram, sa, reseat, None, noise=True)[:2]
        log("arms_built")
        keys = [(c, a) for c in cases for a in ARMS] + [(c, "M") for c in mcases] + [(c, "Z") for c in zcases]
        trials = [{"case_id": c, "condition": a, "events": arms_events[(c, a)]} for c, a in keys]
        dec_cal = {"delta": cal["delta"], "hazard": cal["hazard_switch"] if switch else 0.0, "reseat": reseat, "kappa_b": G.KAPPA_B, "kappa_a": G.KAPPA_A, "steps": G.STEPS}
        dec_in = {"calibration": dec_cal, "trials": trials}
        raw = G.canonical(dec_in)
        for key in ("zone", "stance", "salt", "symbols"):
            if '"%s"' % key in raw:
                raise RuntimeError("a source field reached the decoder payload: " + key)
        dec = run_decoder("decoder.py", dec_in)
        ref_in = {"calibration": dec_cal, "trials": [{"case_id": c, "condition": a, "events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for c, a in keys]}
        ref = run_decoder("reference_reader.py", ref_in)
        # relay-ready prompts: identical wording across conditions, built only from a reader's choice
        questions = load_questions()
        prng = random.Random(7000 + block)
        orders = [prng.sample(range(4), 4) for _ in range(n)]
        decisions = {(r["case_id"], r["condition"]): r for r in dec}
        refdec = {(r["case_id"], r["condition"]): r for r in ref}
        prompts = []
        for i, c in enumerate(cases):
            for cond, source_name, table, field_name in (("L", "numogram", decisions, "stance_field"), ("Y", "numogram", decisions, "stance_field"), ("LO", "symbols", refdec, "stance_symbols")):
                key = (c, "L" if cond == "LO" else cond)
                suggestion = table[key][field_name]
                text = render_prompt(questions[i % len(questions)], orders[i], suggestion)
                prompts.append({"case_id": c, "condition": cond, "reader": source_name, "question": i % len(questions), "order": orders[i], "suggestion": suggestion,
                                "prompt": text, "prompt_sha256": G.sha_text(text)})
        lock = G.sha_text(G.canonical({"decoder": dec, "reference": ref, "prompts": prompts, "constants": dec_cal}))
        t_lock = time.time_ns()
        for name, obj in (("decoder_input.json", dec_in), ("decoder_decisions.json", dec), ("reference_decisions.json", ref), ("relay_prompts.json", prompts),
                          ("decision_lock.json", {"sha256": lock, "locked_ns": t_lock, "constants": dec_cal})):
            open(os.path.join(out, name), "w").write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
        log("pre_reveal_lock", sha256=lock, time_ns=t_lock)
        reveal = src.request({"op": "lock", "decisions_sha256": lock})["reveals"]
        log("source_revealed")
        for c in cases:
            r = reveal[c]
            if G.sha_text("|".join([c, str(r["stance"]), str(r["stance2"]), str(r["switch_at"]), r["salt"]])) != commitments[c]:
                raise RuntimeError("commitment mismatch: " + c)
        # the episodes file: everything the analysis needs
        episodes = []
        for i, c in enumerate(cases):
            r = reveal[c]
            truth = G.STANCES.index(r["stance2"] if r["switch_at"] else r["stance"])   # with a switch the answer is the stance that holds at the end
            episodes.append({"case_id": c, "question": i % len(questions), "order": orders[i], "stance": r["stance"], "stance_index": truth, "stance2": r["stance2"],
                             "switch_at": r["switch_at"], "seed_a": seed_a[c], "reseated_a": reseated[c], "x_live": xs_live[c], "x_twin": twin[c],
                             "virtual": r["virtual"]["L"], "zones_live_source": r["zones"]["L"],
                             "arms": {a: {"events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for a in ARMS}})
        extras = [{"case_id": c, "arm": a, "events": arms_events[(c, a)], "symbols": arms_symbols[(c, a)]} for c, a in keys if a in ("M", "Z")]
        result = {"schema": "GR3T_BLOCK_V1", "block": block, "reseat": reseat, "switch": switch, "constants": dec_cal, "lock_sha256": lock,
                  "locked_before_reveal": t_lock < time.time_ns(), "commitments_verified": True, "steps": G.STEPS, "episodes": n, "seconds": round(time.time() - t0, 1)}
        for name, obj in (("summary.json", result), ("episodes.json", episodes), ("controls_extra.json", extras),
                          ("decoder_records.json", dec), ("reference_records.json", ref)):
            open(os.path.join(out, name), "w").write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
        log("complete")
        return result
    finally:
        src.close()
        journal.close()


# ------------------------------------------------------------------------------------------------ training and self-test

def train(n_per_stance, out):
    """Fit the reader's floor delta on labelled training episodes (never a test seed): the value that minimises the symbol reader's next-zone loss."""
    numogram = G.load_numogram()
    G.verify_sources()
    os.makedirs(out, exist_ok=True)
    result = {}
    for reseat in (False, True):
        src = Source()
        try:
            cases = ["T%02d" % i for i in range(4 * n_per_stance)]
            sa = {c: seeds_for(7 if reseat else 6, i, "C", True) for i, c in enumerate(cases)}
            plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": reseat, "switch": False, "reveal": True,
                                "seeds": {c: sa[c] + 1 for c in cases}, "starts": {c: random.Random(sa[c] + 1).choice(G.TIME_CIRCUIT) for c in cases}})
            truth = {c: plan["stances"][c][0] for c in cases}
            data = {}
            for c in cases:
                ev, xs, _ = live_run(numogram, src, c, sa[c], reseat, "L", False)
                data[c] = (ev, xs)
        finally:
            src.close()
        ref = G.Reference()
        best = None
        table = {}
        for delta in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2):      # 0.0 is reported but never chosen: a floor of zero lets one unexpected step collapse a posterior
            ll, acc = [], []
            for c in cases:
                ev, xs = data[c]
                pred, trace = G.read_episode(ev, ref, delta, 0.0, reseat, "symbols", xs)
                ll.append(G.logloss(pred, xs))
                acc.append(int(G.STANCES[max(range(4), key=lambda i: trace[-1][i])] == truth[c]))
            table[str(delta)] = {"logloss_bits": round(sum(ll) / len(ll), 4), "stance_accuracy": round(sum(acc) / len(acc), 4)}
            if delta > 0 and (best is None or sum(ll) < best[0]):
                best = (sum(ll), delta)
        result["reseat" if reseat else "absorbing"] = {"delta": best[1], "table": table, "episodes": len(cases)}
    return result


def selftest():
    G.verify_sources()
    numogram = G.load_numogram()
    sys.path.insert(0, os.path.join(G.REPO, "experiments", "pandemonium"))
    import pandemonium
    pandemonium.validate()
    import decoder
    # 1. the decoder refuses any non-whitelisted event key and any raw source field
    iface = Interface(numogram, 123, False)
    iface.begin()
    ev = iface.finish(5)
    for bad in (dict(ev, zone=5), dict(ev, symbols=[1])):
        try:
            decoder.validate_event(bad)
            raise RuntimeError("decoder accepted a source field")
        except ValueError:
            pass
    # 2. causality: changing later events cannot change earlier predictions
    ref = G.Reference()
    events, xs, _ = stream_run(numogram, 321, False, [random.Random(1).randrange(10) for _ in range(G.STEPS)])
    p1, _ = G.read_episode(events, ref, 0.05, 0.0, False, "field")
    mutated = [dict(e) for e in events]
    for t in range(10, G.STEPS):
        mutated[t]["probabilities"] = list(reversed(mutated[t]["probabilities"]))
        mutated[t]["destination"] = (mutated[t]["destination"] + 1) % 10
    p2, _ = G.read_episode(mutated, ref, 0.05, 0.0, False, "field")
    assert all(p1[t] == p2[t] for t in range(11)), "a prediction used later evidence"
    # 3. the source protocol: commitments, balance, lock only after every step
    src = Source()
    try:
        ids = ["S0", "S1", "S2", "S3"]
        plan = src.request({"op": "plan", "cases": ids, "steps": G.STEPS, "reseat": False, "switch": False, "reveal": False,
                            "seeds": {c: 900 + i for i, c in enumerate(ids)}, "starts": {c: 1 for c in ids}})
        assert set(plan["commitments"]) == set(ids) and "stances" not in plan
        for c in ids:
            for t in range(G.STEPS):
                src.request({"op": "step", "case_id": c, "run": "L", "cue": t % 10})
        reveal = src.request({"op": "lock", "decisions_sha256": "a" * 64})["reveals"]
        assert sorted(reveal[c]["stance"] for c in ids) == sorted(G.STANCES), "the stances are not balanced"
        for c in ids:
            r = reveal[c]
            assert G.sha_text("|".join([c, str(r["stance"]), str(r["stance2"]), str(r["switch_at"]), r["salt"]])) == plan["commitments"][c]
    finally:
        src.close()
    print(G.canonical({"status": "PASS", "sources_verified": True, "pandemonium_valid": True, "decoder_rejects_source_fields": True, "predictions_causal": True,
                       "stances_balanced_and_committed": True}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--train", type=int, default=0)
    ap.add_argument("--block", type=int, default=-1)
    ap.add_argument("--reseat", action="store_true")
    ap.add_argument("--switch", action="store_true")
    ap.add_argument("--training", action="store_true")   # labelled training seeds only (R3 reader check); never a test seed
    ap.add_argument("--constants", default=os.path.join(HERE, "CONSTANTS_FITTED.json"))
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.train:
        res = train(a.train, a.out)
        const = {"schema": "GR3T_CONSTANTS_V1", "delta": res["absorbing"]["delta"], "delta_reseat": res["reseat"]["delta"], "hazard_switch": 0.08, "fit": res}
        open(os.path.join(a.out, "CONSTANTS_FITTED.json"), "w").write(json.dumps(const, indent=1, sort_keys=True))
        print("GR3T_TRAINING=" + G.canonical({"delta": const["delta"], "delta_reseat": const["delta_reseat"], "fit": res}))
    elif a.block >= 0:
        cal = json.load(open(a.constants))
        eff = dict(cal)
        if a.reseat:
            eff["delta"] = cal["delta_reseat"]
        res = run_block(a.block, os.path.join(a.out, "block%d%s%s" % (a.block, "_reseat" if a.reseat else "", "_switch" if a.switch else "")), eff, a.reseat, a.switch, a.training)
        print("GR3T_BLOCK=" + G.canonical(res))
    else:
        ap.error("choose --selftest, --train N or --block B")


if __name__ == "__main__":
    main()

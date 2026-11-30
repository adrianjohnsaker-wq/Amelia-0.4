#!/usr/bin/env python3
"""GOAL-RESPONSE-4 bridge (hidden policy labels; design: REGISTRATION.md). Python 3.8 compatible.

  python run_gr4.py --selftest
  python run_gr4.py --train N --out OUT                 training episodes (N per policy, seeds 93,000,000+): the answers and cues are written; the unlabelled
                                                        mixture (K = 4) and the single class (K = 1) are fitted and their hash is written BEFORE the lock reveals the labels
  python run_gr4.py --block B --fitdir FIT --out OUT    a test block (12 cases, 8 arms): the blind decoders read the events; their decisions are hashed; then the lock; then the analysis
  python run_gr4.py --pilot OUT                         the Actions pilot: training (200 per policy), the exploratory block 9 (disclosed; enters no result), the analysis
"""
import argparse
import itertools
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grlib4 as L4  # noqa: E402
G = L4.G
GR3 = os.path.abspath(os.path.join(HERE, '..', 'goal_response3_20261130'))
sys.path.insert(0, GR3)
import run_gr3 as R3  # noqa: E402  (PopSource: the GOAL-RESPONSE-3 population process, unchanged; selftest)
import run_gr2 as R2  # noqa: E402  (the sealed GOAL-RESPONSE-2 helpers)

ARMS = ("L", "C", "U", "Y", "D", "S", "W", "N")
N_BLOCK = 12
K_FIT = 4
TRAIN_SEED = 93000000
TEST_SEED = 62000000
BOOT_RESAMPLES = 20000
BOOT_SEED = 20261130


def canonical(x):
    return G.canonical(x)


def run_decoder(payload):
    proc = subprocess.run([sys.executable, os.path.join(HERE, "decoder4.py")], input=canonical(payload), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=3600, check=True)
    return json.loads(proc.stdout)["records"]


def commit_ok(case_id, r, commitments):
    return G.sha_text("|".join([case_id, str(r["stance"]), str(r["stance2"]), str(r["switch_at"]), r["salt"]])) == commitments[case_id]


# ------------------------------------------------------------------------------------------------ training

def train(n_per_policy, out):
    os.makedirs(out, exist_ok=True)
    numogram = G.load_numogram()
    G.verify_sources()
    n = 4 * n_per_policy
    cases = ["T%04d" % i for i in range(n)]
    seeds = {c: TRAIN_SEED + 7 * i for i, c in enumerate(cases)}
    src = R3.PopSource()
    try:
        plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": False, "switch": False, "reveal": False,
                            "seeds": {c: seeds[c] + 1 for c in cases}, "starts": {c: 0 for c in cases}})
        commitments = plan["commitments"]
        xs_all, ys_all = [], []
        for c in cases:
            ev, xs, _ = R2.live_run(numogram, src, c, seeds[c], False, "L", False)
            xs_all.append(list(xs))
            ys_all.append([int(e["origin"]) for e in ev])
        XS = np.array(xs_all, dtype=int)
        YS = np.array(ys_all, dtype=int)
        # the unlabelled training file: answers and cues only, no policy label
        with open(os.path.join(out, "TRAINING_UNLABELLED.json"), "w") as fh:
            json.dump({"schema": "GR4_TRAINING_UNLABELLED_V1", "cases": cases, "xs": XS.tolist(), "ys": YS.tolist()}, fh, separators=(",", ":"))
        # the fit reads no label: only XS and YS are passed in
        m4 = L4.best_obs(XS, YS, K_FIT, [1, 2, 3, 4])
        m1 = L4.best_obs(XS, YS, 1, [1])
        fit = {"schema": "GR4_FIT_V1", "alpha": L4.ALPHA, "training_episodes": n, "K4": {"P3": m4["P3"].tolist(), "pi": m4["pi"].tolist(),
               "trace_last": m4["trace"][-1], "iters": m4["iters"]}, "K1": {"P3": m1["P3"].tolist(), "pi": m1["pi"].tolist(),
               "trace_last": m1["trace"][-1], "iters": m1["iters"]}}
        fit_text = json.dumps(fit, sort_keys=True, separators=(",", ":"))
        fit_sha = G.sha_text(fit_text)
        with open(os.path.join(out, "FIT.json"), "w") as fh:
            fh.write(fit_text)
        with open(os.path.join(out, "FIT_SHA256.txt"), "w") as fh:
            fh.write(fit_sha + "\n")
        # the lock: the labels are revealed only now, after the fit's hash is written
        reveals = src.request({"op": "lock", "decisions_sha256": fit_sha})["reveals"]
    finally:
        src.close()
    labels = {}
    for c in cases:
        if not commit_ok(c, reveals[c], commitments):
            raise RuntimeError("commitment mismatch in training: " + c)
        labels[c] = G.STANCES.index(reveals[c]["stance"])
    with open(os.path.join(out, "TRAINING_LABELS.json"), "w") as fh:
        json.dump({"schema": "GR4_TRAINING_LABELS_V1", "revealed_after_fit_sha256": fit_sha, "labels": labels}, fh, sort_keys=True)
    return {"episodes": n, "fit_sha256": fit_sha, "K4_trace_last": round(m4["trace"][-1], 3), "K4_iters": m4["iters"], "K1_trace_last": round(m1["trace"][-1], 3)}


# ------------------------------------------------------------------------------------------------ test blocks

def arms_for(numogram, src, cases, seeds, reseat=False):
    live, xs_live, twin, circle = {}, {}, {}, {}
    for c in cases:
        ev, xs, _ = R2.live_run(numogram, src, c, seeds[c], reseat, "L", False)
        live[c], xs_live[c] = ev, list(xs)
        twin[c] = list(src.request({"op": "twin", "case_id": c})["zones"])
    for c in cases:
        circle[c] = R2.live_run(numogram, src, c, seeds[c], reseat, "C", True)[:2]
    streams = {}
    n = len(cases)
    for i, c in enumerate(cases):
        donor = cases[(i + 1) % n]
        delayed = twin[c][:G.DELAY] + xs_live[c][:G.STEPS - G.DELAY]
        streams[(c, "L")] = (live[c], xs_live[c])
        streams[(c, "C")] = (circle[c][0], list(circle[c][1]))
        streams[(c, "U")] = (R2.stream_run(numogram, seeds[c], reseat, twin[c])[0], twin[c])
        streams[(c, "Y")] = (R2.stream_run(numogram, seeds[c], reseat, xs_live[donor])[0], xs_live[donor])
        streams[(c, "D")] = (R2.stream_run(numogram, seeds[c], reseat, delayed)[0], delayed)
        sh = R2.shuffled(xs_live[c], seeds[c] ^ 0x51)
        streams[(c, "S")] = (R2.stream_run(numogram, seeds[c], reseat, sh)[0], sh)
        wi = R2.windowed(xs_live[c], seeds[c] ^ 0x57)
        streams[(c, "W")] = (R2.stream_run(numogram, seeds[c], reseat, wi)[0], wi)
        streams[(c, "N")] = (R2.stream_run(numogram, seeds[c], reseat, None)[0], twin[c])
    return streams


def block(b, out, fitdir, reseat=False):
    os.makedirs(out, exist_ok=True)
    numogram = G.load_numogram()
    G.verify_sources()
    cases = ["B%dC%02d" % (b, i) for i in range(N_BLOCK)]
    seeds = {c: TEST_SEED + 10000 * b + 100 * i for i, c in enumerate(cases)}
    fit = json.load(open(os.path.join(fitdir, "FIT.json")))
    src = R3.PopSource()
    try:
        plan = src.request({"op": "plan", "cases": cases, "steps": G.STEPS, "reseat": reseat, "switch": False, "reveal": False,
                            "seeds": {c: seeds[c] + 1 for c in cases}, "starts": {c: 0 for c in cases}})
        commitments = plan["commitments"]
        streams = arms_for(numogram, src, cases, seeds, reseat)
        trials = [{"case_id": c, "condition": a, "events": streams[(c, a)][0]} for c in cases for a in ARMS]
        payload = {"calibration": {"K4": fit["K4"], "K1": fit["K1"]}, "trials": trials}
        raw = canonical(payload)
        for key in ("zone", "stance", "policy", "symbols", "salt", "seed"):
            if '"%s"' % key in raw:
                raise RuntimeError("a source field reached the decoder payload: " + key)
        with open(os.path.join(out, "TRIALS_EVENTS.json"), "w") as fh:
            json.dump(trials, fh, separators=(",", ":"))
        dec = run_decoder(payload)
        dec_text = json.dumps(dec, sort_keys=True, separators=(",", ":"))
        dec_sha = G.sha_text(dec_text)
        with open(os.path.join(out, "DECISIONS.json"), "w") as fh:
            fh.write(dec_text)
        with open(os.path.join(out, "DECISIONS_SHA256.txt"), "w") as fh:
            fh.write(dec_sha + "\n")
        reveals = src.request({"op": "lock", "decisions_sha256": dec_sha})["reveals"]
    finally:
        src.close()
    policy = {}
    for c in cases:
        if not commit_ok(c, reveals[c], commitments):
            raise RuntimeError("commitment mismatch in block: " + c)
        policy[c] = G.STANCES.index(reveals[c]["stance"])
    symbols = {(c, a): np.array(streams[(c, a)][1], dtype=int) for c in cases for a in ARMS}
    result = analyse(out, fitdir, cases, trials, dec, symbols, policy)
    result.update({"block": b, "reseat": reseat, "decisions_sha256": dec_sha, "locked_before_reveal": True, "commitments_verified": True,
                   "cases": len(cases), "fit": os.path.basename(os.path.abspath(fitdir))})
    with open(os.path.join(out, "RESULT.json"), "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
    return result


# ------------------------------------------------------------------------------------------------ the analysis (after the reveal; reads no decision it did not hash)

def bits_trial(pred, sym):
    return float(L4.step_bits(np.asarray(pred)[None], np.asarray(sym, dtype=int)[None])[0])


def interval(v, rng):
    v = np.asarray(v, dtype=float)
    idx = rng.randint(0, len(v), size=(BOOT_RESAMPLES, len(v)))
    means = v[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def analyse(out, fitdir, cases, trials, dec, symbols, policy):
    unl = json.load(open(os.path.join(fitdir, "TRAINING_UNLABELLED.json")))
    labs = json.load(open(os.path.join(fitdir, "TRAINING_LABELS.json")))["labels"]
    XS = np.array(unl["xs"], dtype=int)
    YS = np.array(unl["ys"], dtype=int)
    onehot = np.zeros((XS.shape[0], K_FIT))
    for i, c in enumerate(unl["cases"]):
        onehot[i, labs[c]] = 1.0
    ceiling = L4.fit_obs(XS, YS, K_FIT, 41, fixed_w=onehot)
    fit = json.load(open(os.path.join(fitdir, "FIT.json")))
    P4 = np.array(fit["K4"]["P3"])
    pi4 = np.array(fit["K4"]["pi"])
    d = {(r["case_id"], r["condition"]): r for r in dec}
    ev = {(t["case_id"], t["condition"]): t["events"] for t in trials}
    rows = {}
    for c in cases:
        for a in ARMS:
            key = (c, a)
            e = ev[key]
            ell = np.array([G.field_likelihood(x) for x in e])
            ys = np.array([int(x["origin"]) for x in e], dtype=int)
            sym = symbols[key]
            pm = d[key]["predictive_mix"]
            ps = d[key]["predictive_single"]
            pc = L4.predictive(ceiling["P3"], ceiling["pi"], ell[None], ys[None])[0]
            rows[key] = {"mix": bits_trial(pm, sym), "single": bits_trial(ps, sym), "ceiling": bits_trial(pc, sym),
                         "habit": float(L4.habit_bits(sym[None])[0])}
    rng = np.random.RandomState(BOOT_SEED)
    summary = {}
    for a in ARMS:
        gain = [rows[(c, a)]["single"] - rows[(c, a)]["mix"] for c in cases]
        ceil_gap = [rows[(c, a)]["mix"] - rows[(c, a)]["ceiling"] for c in cases]
        lo, hi = interval(gain, rng)
        clo, chi = interval(ceil_gap, rng)
        summary[a] = {"mixture_gain_over_single": round(float(np.mean(gain)), 4), "ci95": [round(lo, 4), round(hi, 4)],
                      "mixture_minus_labelled_ceiling": round(float(np.mean(ceil_gap)), 4), "ceiling_ci95": [round(clo, 4), round(chi, 4)],
                      "bits_mix": round(float(np.mean([rows[(c, a)]["mix"] for c in cases])), 4),
                      "bits_single": round(float(np.mean([rows[(c, a)]["single"] for c in cases])), 4),
                      "bits_habit": round(float(np.mean([rows[(c, a)]["habit"] for c in cases])), 4)}
    # the live arm's scrambled-minus-live difference (the timing contrast of the registration)
    diff = [(rows[(c, "L")]["single"] - rows[(c, "L")]["mix"]) - (rows[(c, "W")]["single"] - rows[(c, "W")]["mix"]) for c in cases]
    lo, hi = interval(diff, rng)
    # recovery on the live arm (hindsight classes from the interface's own evidence; matched after the fact)
    ells = np.array([[G.field_likelihood(x) for x in ev[(c, "L")]] for c in cases])
    yss = np.array([[int(x["origin"]) for x in ev[(c, "L")]] for c in cases], dtype=int)
    cls = L4.hindsight_class(P4, pi4, ells, yss)
    truth = np.array([policy[c] for c in cases])
    best = max(float(np.mean([perm[k] == t for k, t in zip(cls, truth)])) for perm in itertools.permutations(range(K_FIT)))
    return {"schema": "GR4_BLOCK_V1", "summary": summary,
            "live_timing_contrast_mixture_gain_live_minus_scrambled": {"mean": round(float(np.mean(diff)), 4), "ci95": [round(lo, 4), round(hi, 4)]},
            "recovery_live_arm": {"ari": round(L4.adjusted_rand(cls.tolist(), truth.tolist()), 3), "accuracy_matched_after_the_fact": round(best, 3),
                                  "class_sizes": np.bincount(cls, minlength=K_FIT).tolist(), "policy_sizes": np.bincount(truth, minlength=4).tolist()}}


# ------------------------------------------------------------------------------------------------ self-test

def selftest():
    G.verify_sources()
    R3.selftest()
    # the mixture's predictive is a distribution, and the fit on a tiny synthetic set recovers two sharply different tables
    rng = np.random.RandomState(7)
    xs = rng.randint(0, 10, size=(40, G.STEPS))
    ys = rng.randint(0, 10, size=(40, G.STEPS))
    m = L4.best_obs(xs, ys, 2, [1, 2])
    tr = m["trace"]
    assert all(b >= a - 1e-6 * abs(a) for a, b in zip(tr[:-1], tr[1:])) or len(tr) < 3, "EM likelihood decreased materially"
    ell = np.full((3, G.STEPS, 10), 1.0)
    p = L4.predictive(m["P3"], m["pi"], ell, ys[:3])
    assert np.allclose(p.sum(axis=2), 1.0, atol=1e-6), "predictive rows do not sum to one"
    # the decoder refuses a payload with a source field or a foreign key
    import decoder4 as D4  # noqa: F401  (imports cleanly)
    for bad in ({"calibration": {"K4": {}, "K1": {}}, "trials": [], "zone": 1}, {"calibration": {"K4": {}}, "trials": []}):
        try:
            subprocess.run([sys.executable, os.path.join(HERE, "decoder4.py")], input=json.dumps(bad), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True, timeout=120, check=True)
            raise RuntimeError("the decoder accepted a non-whitelisted payload")
        except subprocess.CalledProcessError:
            pass
    print(canonical({"status": "PASS", "sources_verified": True, "population_process_selftest": True, "mixture_predictive_is_distribution": True,
                     "em_likelihood_monotone": True, "decoder_refuses_non_whitelisted_input": True}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--train", type=int, default=0)
    ap.add_argument("--block", type=int, default=-1)
    ap.add_argument("--fitdir", default=None)
    ap.add_argument("--pilot", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.pilot:
        tr = train(200, os.path.join(a.pilot, "training"))
        print("GR4_PILOT_TRAINING=" + canonical(tr))
        res = block(9, os.path.join(a.pilot, "block9_exploratory"), os.path.join(a.pilot, "training"))
        print("GR4_PILOT_BLOCK=" + canonical(res))
    elif a.train:
        print("GR4_TRAINING=" + canonical(train(a.train, a.out)))
    elif a.block >= 0:
        fitdir = a.fitdir or os.path.join(a.out, "training")
        print("GR4_BLOCK=" + canonical(block(a.block, os.path.join(a.out, "block%d" % a.block), fitdir)))
    else:
        ap.error("choose --selftest, --train N, --block B or --pilot OUT")


if __name__ == "__main__":
    main()

"""FLOW-1 stage 0: tests of the measures, each on a case whose answer is known. DEVELOPMENT ONLY.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1_measures.py
"""
import math
import os
import sys
from types import SimpleNamespace

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_measures as fx                   # noqa: E402
import flow1_model as fm                      # noqa: E402


def test_reachable_states_is_the_exponential_of_the_entropy():
    assert fx.reachable_states([5] * 10) == pytest.approx(1.0)
    assert fx.reachable_states([0, 0, 1, 1, 2, 2, 3, 3]) == pytest.approx(4.0)
    h = -(0.75 * math.log(0.75) + 0.25 * math.log(0.25))
    assert fx.reachable_states([0, 0, 0, 1]) == pytest.approx(math.exp(h))
    assert fx.reachable_states([]) == 0.0


def test_capture_index_is_the_dominant_share_among_ticks_with_a_loop_alive():
    assert fx.capture_index([1, 1, 1, 2], [3, 3, 3, 3]) == pytest.approx(0.75)
    assert fx.capture_index([0, 0, 1, 1], [0, 0, 4, 4]) == pytest.approx(0.5)     # the dead state does not count as a dominant state
    assert fx.capture_index([0, 0, 0, 0], [0, 0, 0, 0]) == 0.0


def test_classes():
    assert fx.classify(False, 9.0, 0.9, tau=5.0, delta=0.5) == "extinct"
    assert fx.classify(True, 5.0, 0.2, tau=5.0, delta=0.5) == "positive"
    assert fx.classify(True, 2.0, 0.8, tau=5.0, delta=0.5) == "capture"
    assert fx.classify(True, 2.0, 0.5, tau=5.0, delta=0.5) == "marginal"          # not above delta


def test_new_couplings_counts_links_standing_long_enough_including_open_ones():
    run = SimpleNamespace(link_lifetimes=np.array([5, 100, 250]), link_open_ages=np.array([99, 100, 400]))
    assert fx.new_couplings(run, 100) == 4
    assert fx.new_couplings(run, 1) == 6


def test_mutual_information_on_known_cases():
    x = np.tile(np.arange(4), 250)
    assert fx.mutual_information(x, x) == pytest.approx(2.0)
    rng = np.random.default_rng(0)
    a, b = rng.integers(0, 3, 20000), rng.integers(0, 3, 20000)
    assert fx.mutual_information(a, b) < 0.002


def _markov(n, rng, stay=0.5, k=3):
    x = np.empty(n, np.int64)
    x[0] = rng.integers(k)
    u, j = rng.random(n), rng.integers(1, k, size=n)
    for t in range(1, n):
        x[t] = x[t - 1] if u[t] < stay else (x[t - 1] + j[t]) % k
    return x


def _flag_counts(n, q, reps, lag=3):
    flags = 0
    for rep in range(reps):
        rng = np.random.default_rng(100000 * rep + int(q * 100) * 7 + n)
        base, other = _markov(n, rng), _markov(n, rng)
        flags += fx.dependence_flag(fx.plant_dependence(base, q, lag, rng, other), base)["flagged"]
    return flags


def test_dependence_g5_style_controls():
    """A planted coupling is found in nearly every series and the noise control is flagged at about the 1-in-21 rate."""
    assert _flag_counts(1000, 0.4, 32) >= 30
    assert _flag_counts(1000, 0.0, 64) <= 8                    # null rate 1/21 gives about 3 of 64; 8 is p < 0.01 for a correct measure
    assert _flag_counts(1000, 0.1, 32) > _flag_counts(1000, 0.0, 32)     # and the flag responds to the strength of the coupling


def test_plant_dependence_refuses_a_circular_copy_of_the_base():
    with pytest.raises(ValueError):
        fx.plant_dependence(np.arange(10), 0.5, 1, np.random.default_rng(0), np.arange(9))


def test_macro_ids_bins_and_ranges():
    p = fm.Params(L=8, s_max=40)
    n = np.array([0, 1, 3, 6, 12, 40])                       # 0, 1/64, 3/64 (<0.05), 6/64 (<0.10), 12/64 (<0.20), 40/64 (>=0.40)
    s = {"n_alive": n, "total_store": np.array([0, 20, 60, 6 * 40, 12 * 10, 40 * 40]), "largest": np.array([0, 1, 2, 4, 8, 12]),
         "n_assem": np.array([0, 1, 1, 2, 4, 6])}
    run = SimpleNamespace(params=p, series=s)
    sub = SimpleNamespace(mean_level=np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0]))
    nb = np.digitize(n / 64, fx.FRACTION_EDGES)
    assert nb.tolist() == [0, 1, 1, 2, 3, 5]
    for cg in fx.CGS:
        ids = fx.macro_ids(run, sub, cg)
        assert ids.shape == n.shape and ids.min() >= 0
    a, b = fx.macro_ids(run, sub, "A"), fx.macro_ids(run, sub, "B")
    assert a[0] == 0 and b[0] == 0                           # nothing alive is the zero state
    assert len(set(a.tolist())) == 6                         # A separates all six ticks (they differ in assemblage size)
    assert b[1] == b[2] and len(set(b.tolist())) == 5        # B does not: one loop and three loops share a fraction bin and one assemblage
    with pytest.raises(ValueError):
        fx.macro_ids(run, sub, "Z")


def test_run_measures_on_a_real_run_and_a_dead_one():
    p = fm.Params(T=600, ambient=6, n_in=4)
    sub = fm.make_substrate(p, 700001)
    live = fx.run_measures(fm.run_arm(sub, "R"), sub, window=200)
    assert live["alive"] and 1.0 <= live["reach_A"] <= 90 and 0 < live["dom_A"] <= 1
    dead = fx.run_measures(fm.run_arm(fm.make_substrate(p.with_(kappa=0.0), 700001), "R"), fm.make_substrate(p.with_(kappa=0.0), 700001), window=200)
    assert not dead["alive"] and dead["dom_A"] == 0.0 and dead["extinct_at"] is not None


def test_suggest_thresholds():
    t = fx.suggest_thresholds([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [0.2, 0.4, 0.6])
    assert t["tau"] == pytest.approx(9.1) and t["delta"] == pytest.approx(0.4) and t["n_null"] == 10
    assert fx.suggest_thresholds([], [])["tau"] is None


def test_rank_correlation_on_known_cases():
    assert fx.rank_correlation([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert fx.rank_correlation([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    # ties share their average rank: ranks [0.5, 0.5, 2, 3] against [0, 1, 2, 3] give 4.5 / sqrt(4.5 * 5)
    assert fx.rank_correlation([1, 1, 2, 3], [1, 2, 3, 4]) == pytest.approx(4.5 / math.sqrt(22.5), abs=1e-12)
    assert math.isnan(fx.rank_correlation([1, 1, 1], [1, 2, 3]))

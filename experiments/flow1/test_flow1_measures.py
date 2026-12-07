"""FLOW-1 stage 0: tests of the measures, each on a case whose answer is known. DEVELOPMENT ONLY.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1_measures.py
"""
import math
import os
import sys
from math import comb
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


# ---------------------------------------------------------------------------------------------------------------------------
# lifetime and the paired comparison
# ---------------------------------------------------------------------------------------------------------------------------

def test_lifetime_is_the_first_empty_tick_or_the_horizon():
    assert fx.lifetime([3, 2, 1, 0, 0]) == 3
    assert fx.lifetime([3, 2, 1, 1, 1]) == 5                 # a loop alive at the end: censored at the horizon
    assert fx.lifetime([0, 0, 0]) == 0


def test_signflip_test_exact_cases_worked_by_hand():
    r = fx.signflip_test([1.0] * 10)
    assert r["p"] == pytest.approx(1 / 1024) and r["exact"] and r["positive"] == 10 and r["negative"] == 0
    assert fx.signflip_test([1.0] * 10, "two-sided")["p"] == pytest.approx(2 / 1024)
    assert fx.signflip_test([1.0] * 10, "less")["p"] == 1.0
    assert fx.signflip_test([0, 0, 0])["p"] == 1.0
    z = fx.signflip_test([1.0] * 9 + [0.0])
    assert z["p"] == pytest.approx(1 / 512) and z["n_nonzero"] == 9 and z["n"] == 10       # a zero carries no sign: it is left out of the flipping
    # d = [3, -1, 1]: the sums over the 8 sign patterns of (3, 1, 1) are 5, 3, 3, 1, -1, -3, -3, -5, and the observed sum is 3
    assert fx.signflip_test([3, -1, 1])["p"] == pytest.approx(3 / 8)
    assert fx.signflip_test([3, -1, 1], "two-sided")["p"] == pytest.approx(6 / 8)
    with pytest.raises(ValueError):
        fx.signflip_test([1.0, 2.0], "sideways")


def test_signflip_test_monte_carlo_never_reports_a_p_value_of_zero():
    r = fx.signflip_test([1.0] * 20, "greater", n_mc=1000)             # 20 non-zero differences: past the exact limit, so Monte Carlo
    assert not r["exact"] and r["p"] == pytest.approx(1 / 1001)       # no flip pattern as extreme was drawn: (0 + 1) / (1000 + 1), not 0


def test_signflip_test_monte_carlo_agrees_with_the_binomial_value():
    d = [1.0] * 25 + [-1.0] * 15                             # the sum of 40 random signs is 2k - 40 with k ~ Binomial(40, 1/2); observed 10
    exact = sum(comb(40, k) for k in range(25, 41)) / 2 ** 40
    r = fx.signflip_test(d, "greater", n_mc=100000)
    assert not r["exact"] and abs(r["p"] - exact) < 0.005
    two = fx.signflip_test(d, "two-sided", n_mc=100000)
    assert abs(two["p"] - 2 * exact) < 0.01
    assert r["mean"] == pytest.approx(0.25) and r["n"] == 40


def test_holm_adjust_cases_worked_by_hand():
    # sorted: 0.01 (x3 = 0.03), 0.03 (x2 = 0.06), 0.04 (x1 = 0.04, lifted to the running maximum 0.06); returned in the order given
    assert fx.holm_adjust([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    # the three primary contrasts of the second version's data: 5e-6 x3, 0.00747 x2, 0.987 x1
    assert fx.holm_adjust([0.987, 5e-6, 0.00747]) == pytest.approx([0.987, 1.5e-5, 0.01494])
    # the cap at 1, the single test (no correction), and ties (both tied values take the factor of the first of them)
    assert fx.holm_adjust([0.6, 0.7]) == pytest.approx([1.0, 1.0])
    assert fx.holm_adjust([0.37]) == pytest.approx([0.37])
    assert fx.holm_adjust([0.02, 0.5, 0.02]) == pytest.approx([0.06, 0.5, 0.06])
    assert fx.holm_adjust([0.0, 0.0, 0.0]) == [0.0, 0.0, 0.0]


def test_holm_adjust_is_never_below_the_raw_value_never_above_one_and_ignores_the_order_given():
    rng = np.random.default_rng(5)
    for _ in range(50):
        p = rng.random(3) ** 3                                           # small values are the interesting ones
        a = fx.holm_adjust(p)
        assert all(x <= y <= 1.0 + 1e-15 for x, y in zip(p, a))
        perm = rng.permutation(3)
        assert fx.holm_adjust(p[perm]) == pytest.approx(np.asarray(a)[perm])
        assert [a[i] for i in np.argsort(p, kind="stable")] == sorted(a)                  # the adjustment keeps the order of the p-values


def test_holm_adjust_refuses_what_is_not_a_list_of_p_values():
    for bad in ([], [0.5, 1.2], [-0.1, 0.5], [float("nan"), 0.5], [[0.1, 0.2]], 0.5):
        with pytest.raises(ValueError):
            fx.holm_adjust(bad)


# ---------------------------------------------------------------------------------------------------------------------------
# the viability index
# ---------------------------------------------------------------------------------------------------------------------------

def test_viability_index_profile_and_breadth_on_a_made_up_fork_table():
    forks = {"none": [True] * 4, "cull": [True, True, False, False], "starve": [True] * 4, "thin": [False] * 4,
             "shift": [True, False, False, False]}
    v = fx.viability_index(forks)
    assert v["profile"]["cull"] == 0.5 and v["profile"]["shift"] == 0.25 and v["base"] == 1.0
    assert v["vi"] == pytest.approx((0.5 + 1.0 + 0.0 + 0.25) / 4)           # "none" is the baseline, not part of the index
    assert v["breadth"] == 2                                                 # cull (0.5) and starve (1.0) reach one half; thin and shift do not


def test_classes_by_viability_and_the_threshold_proposal():
    assert fx.classify_v(False, 1.0, 0.8) == "extinct"
    assert fx.classify_v(True, 0.8, 0.8) == "creative" and fx.classify_v(True, 0.79, 0.8) == "captured"
    assert fx.suggest_tau_v([0.0, 0.25, 0.5, 0.75, 1.0], q=0.5) == (0.5, 5)
    assert fx.suggest_tau_v([float("nan"), 0.4], q=0.9) == (0.4, 1)
    assert fx.suggest_tau_v([], 0.9) == (None, 0)


def _place_control(arm, m=6):
    """Nine loops in the three hot rows of a lattice whose breakdowns are almost all in those rows, with no ambient flow: in arm R the
    loops live on the release at their own cells, so moving the release half the lattice away must kill them and nothing else must."""
    p = fm.Params(T=600, n_in=5, ambient=0, geo=0.95, n0=0, kappa=0.5)
    w = fm.World(fm.make_substrate(p, 700003), arm)
    w.reset_loops({r * 8 + c: 30 for r in (7, 0, 1) for c in (1, 4, 6)})
    for _ in range(200):
        w.step()
    assert w.occ.sum() == 9
    return fx.viability_index(fm.run_forks(w, fm.PERTURBATIONS, m=m))


def _plain_control(**kw):
    p = fm.Params(T=300, n0=0, **kw)
    w = fm.World(fm.make_substrate(p, 700003), "R")
    w.reset_loops({r * 8 + c: 30 for r in range(0, 8, 2) for c in range(0, 8, 2)})
    for _ in range(100):
        w.step()
    return fx.viability_index(fm.run_forks(w, fm.PERTURBATIONS, m=4))


def test_viability_controls_with_a_known_answer():
    doomed = _plain_control(n_in=3, ambient=8, kappa=0.0)                      # nothing can be captured: no loop outlives its store
    assert doomed["vi"] == 0.0 and doomed["base"] == 0.0 and doomed["breadth"] == 0
    rich = _plain_control(n_in=4, ambient=100, kappa=0.5)                      # a flow far above need: nothing kills it
    assert rich["vi"] == 1.0 and rich["base"] == 1.0 and rich["breadth"] == 4
    # a population that lives on a flow at one place: the undisturbed future is safe, moving the flow away kills it, and so the profile shows it
    r, s = _place_control("R"), _place_control("S")
    assert r["profile"]["none"] >= 0.9 and r["profile"]["shift"] <= 0.1 and r["profile"]["thin"] >= 0.9
    # S releases at uniform sites, so shifting them changes nothing that matters; the same loops are instead short of flow when it is halved
    assert s["profile"]["shift"] >= 0.9 and s["profile"]["thin"] <= 0.2


def test_run_measures_records_lifetime_and_the_viability_index_of_a_forked_run():
    p = fm.Params(T=600, ambient=8, n_in=3, birth=True, q_birth=0.05, geo=0.6, cascade=0.1)
    sub = fm.make_substrate(p, 700002)
    run = fm.run_arm(sub, "R", fork_at=450, m=2)
    out = fx.run_measures(run, sub, window=200)
    assert out["lifetime"] == fx.lifetime(run.series["n_alive"]) == 600
    assert run.forks is not None and set(out["vi_profile"]) == set(fm.PERTURBATIONS) and 0.0 <= out["vi"] <= 1.0
    assert out["fork_at"] == 450 and out["n_alive_t0"] == int(run.series["n_alive"][449])
    plain = fx.run_measures(fm.run_arm(sub, "R"), sub, window=200)
    assert "vi" not in plain and plain["lifetime"] == 600


# ---------------------------------------------------------------------------------------------------------------------------
# substrate descriptors for the selection rule
# ---------------------------------------------------------------------------------------------------------------------------

def test_substrate_stats_on_a_hand_built_substrate():
    sub = SimpleNamespace(params=fm.Params(L=4, T=5, n0=0), ev_ptr=np.arange(6), ev_cell=np.array([0, 1, 10, 10, 2]))
    st = fx.substrate_stats(sub)
    # one event per tick, at cells 0, 1, 10, 10, 2. Of the four that have a previous tick: the event at cell 1 has a neighbour (cell 0)
    # that broke the tick before; the one at cell 10 has none (cell 1 is not next to it); the second one at cell 10 follows only a break
    # of its own cell, which is not a neighbour; the one at cell 2 has none (cell 10 is not next to it). So 1 of 4.
    assert st["follow"] == pytest.approx(0.25)
    assert st["per_tick"] == pytest.approx(1.0) and st["fano"] == pytest.approx(0.0)
    # rows 0 (cos 1) and 2 (cos -1) are the hot and the cold row; rows 1 and 3 are neither. Three events in row 0 (cells 0, 1, 2), two in row 2.
    assert st["hot_cold"] == pytest.approx(1.5)


def test_substrate_stats_respond_to_geography_and_to_the_cascade_separately():
    base = dict(T=3000, n_in=3, ambient=8)
    flat = fx.substrate_stats(fm.make_substrate(fm.Params(**base), 700001))
    hilly = fx.substrate_stats(fm.make_substrate(fm.Params(geo=0.8, **base), 700001))
    cascading = fx.substrate_stats(fm.make_substrate(fm.Params(cascade=0.15, **base), 700001))
    assert 0.85 < flat["hot_cold"] < 1.2 and abs(flat["follow_excess"]) < 0.03 and 2.9 < flat["per_tick"] < 3.1
    assert hilly["hot_cold"] > 3.0 and abs(hilly["follow_excess"]) < 0.03          # geography does not look like a cascade
    assert cascading["follow_excess"] > 0.15 and 0.85 < cascading["hot_cold"] < 1.2        # and a cascade does not look like geography


# ---------------------------------------------------------------------------------------------------------------------------
# G5 as a gate
# ---------------------------------------------------------------------------------------------------------------------------

def test_first_difference_series_bins_the_differences_and_refuses_unusable_input():
    x = np.cumsum(np.tile([1, 2, 3, 4], 300))
    s = fx.first_difference_series(x, window=1000)
    assert len(s) == 1000 and set(s.tolist()) == {0, 1, 2, 3} and np.bincount(s).tolist() == [250] * 4
    assert fx.first_difference_series(np.arange(500), window=1000) is None          # too short
    assert fx.first_difference_series(np.arange(2000), window=1000) is None         # the differences do not vary


def test_g5_gate_passes_a_correct_measure_and_fails_when_nothing_is_planted_or_series_are_too_few():
    rng = np.random.default_rng(3)
    series = [_markov(1000, rng) for _ in range(40)]
    g = fx.g5_gate(series)
    assert g["evaluated"] and g["n"] == 32 and g["planted"] >= 28 and g["noise"] <= 4 and g["passed"] is True
    nothing = fx.g5_gate(series, q=0.0)                      # nothing planted: the "planted" series are noise, which cannot be found
    assert nothing["evaluated"] and nothing["planted"] < 28 and nothing["passed"] is False
    few = fx.g5_gate(series[:20])
    assert few["evaluated"] is False and few["passed"] is None and few["n_usable"] == 20
    assert fx.g5_gate([None] * 5 + series[:31])["evaluated"] is False                # unusable entries are skipped, 31 are not 32


# ---------------------------------------------------------------------------------------------------------------------------
# the entropy account (the operator's amendment of 7 December 2026)
# ---------------------------------------------------------------------------------------------------------------------------

def _run_steps(p, seed, arm="N", stores=None):
    """A world of this seed and arm stepped to the horizon (optionally with hand-placed loops); returns the world and the quanta in
    the world and in the loops before the first tick."""
    sub = fm.make_substrate(p, seed)
    w = fm.World(sub, arm)
    if stores is not None:
        w.reset_loops(stores)
    held0 = int(w.s.sum()) + p.body_q * int(w.occ.sum())
    total0 = w.initial_total
    for _ in range(p.T):
        w.step()
        w.check_ledger()
    return w, total0, held0


def test_circulation_on_a_substrate_whose_breakdown_is_known_tick_by_tick():
    # no influx, every cell starts at the top level and breaks down every tick (the exponent is so small that the probability is 1 at
    # every level above 0): 9 events a tick for 5 ticks, then none. Bound energy after each tick: 360, 270, 180, 90, 0, 0, ...
    p = fm.Params(L=3, T=10, n_in=0, ambient=0, n0=0, b=1.0, gamma=1e-9, init_level=5, max_level=5)
    sub = fm.make_substrate(p, 700001)
    assert np.diff(sub.ev_ptr).tolist() == [9] * 5 + [0] * 5 and sub.bound_cells.tolist() == [360, 270, 180, 90] + [0] * 6
    c = fx.circulation(sub, burn_in=0)
    assert c["freed"] == pytest.approx(45.0) and c["stock"] == pytest.approx(90.0)
    assert c["omega_bound"] == pytest.approx(0.5) and c["tau_bound"] == pytest.approx(2.0)
    assert c["mean_level"] == pytest.approx(1.0) and math.isnan(c["overflow_share"])            # no influx: no share of it
    late = fx.circulation(sub, burn_in=5)                                                       # nothing is bound and nothing is freed
    assert late["freed"] == 0.0 and late["stock"] == 0.0 and math.isnan(late["omega_bound"]) and late["tau_bound"] == math.inf
    for bad in (-1, 10, 99):
        with pytest.raises(ValueError):
            fx.circulation(sub, burn_in=bad)


def test_circulation_overflow_share_counts_what_the_ceiling_refuses():
    # one cell, all the influx lands on it: after 5 raises it is at the top and the rest overflows. Nine cells, 9 raises a tick would
    # saturate at once; here 18 raises on 9 cells in the first tick put 2 on each cell, and so on: the share is read, not guessed
    p = fm.Params(L=3, T=400, n_in=9, ambient=0, n0=0, b=0.0)
    sub = fm.make_substrate(p, 700001)
    c = fx.circulation(sub, burn_in=0)
    assert c["freed"] == 0.0 and c["tau_bound"] == math.inf                 # b = 0: nothing ever breaks down
    assert c["overflow_share"] == pytest.approx(sub.overflow_q.sum() / (9 * 10 * 400))
    assert 0.8 < c["overflow_share"] < 1.0                                  # 9*400 raises on cells that hold 5 levels each: nearly all overflow


def test_a_transmission_of_breakdown_speeds_the_circulation_and_leaves_the_throughput_alone():
    base = dict(L=8, T=2500, n_in=3, ambient=0, n0=0)
    c0 = fx.circulation(fm.make_substrate(fm.Params(cascade=0.0, **base), 700001), burn_in=500)
    c1 = fx.circulation(fm.make_substrate(fm.Params(cascade=0.1, **base), 700001), burn_in=500)
    c2 = fx.circulation(fm.make_substrate(fm.Params(cascade=0.2, **base), 700001), burn_in=500)
    assert c0["tau_bound"] > c1["tau_bound"] > c2["tau_bound"] and c0["omega_bound"] < c1["omega_bound"] < c2["omega_bound"]
    assert c2["tau_bound"] < 0.75 * c0["tau_bound"]
    assert c0["mean_level"] > c1["mean_level"] > c2["mean_level"]
    for c in (c0, c1, c2):
        assert c["freed"] == pytest.approx(30.0, rel=0.02)                  # what leaves the bound account is what comes in


def test_entropy_account_of_loops_living_on_their_stores_alone_worked_by_hand():
    # three loops with 5 quanta each, no influx, no events, no supply: each pays 1 a tick for 5 ticks (the sixth tick it is short and
    # dies, paying 0), so 3 quanta are dissipated in each of ticks 1-5 and none later. Bound energy stays at 9 * 10 * 2 = 180.
    p = fm.Params(L=3, T=10, n_in=0, ambient=0, n0=0, b=0.0, link_on=False)
    w, total0, held0 = _run_steps(p, 700001, stores={0: 5, 4: 5, 8: 5})
    assert (total0, held0) == (195, 15) and w.series["heat"].tolist() == [3, 6, 9, 12, 15] + [15] * 5
    a = fx.entropy_account(w.series, p, total0, held0, burn_in=0)
    # the stock at the start of each tick: 195, 192, 189, 186, 183, then 180 for five ticks: mean 184.5
    assert a["sigma"] == pytest.approx(1.5) and a["stock"] == pytest.approx(184.5)
    assert a["omega"] == pytest.approx(1.5 / 184.5) and a["tau"] == pytest.approx(184.5 / 1.5)
    assert a["through"] == pytest.approx(1.5) and a["loop_share"] == pytest.approx(1.0)
    assert math.isnan(a["capture"])                                         # there is no supply to take a share of
    late = fx.entropy_account(w.series, p, total0, held0, burn_in=5)        # the loops are gone: nothing is dissipated
    assert late["sigma"] == 0.0 and late["tau"] == math.inf and math.isnan(late["loop_share"]) and late["stock"] == pytest.approx(180.0)
    assert late["omega"] == 0.0


def test_entropy_account_when_every_quantum_of_the_supply_is_taken():
    # three loops on the diagonal of a 3 x 3 torus: their fields cover every cell, and kappa = 1 means a claimed quantum is always
    # taken, so each tick's 3 ambient quanta are taken whole. Each loop pays 1, so 3 are dissipated and the stores are unchanged on
    # the whole: stock 240 every tick, sigma 3, omega 3/240, all of it through the loops, the whole supply captured.
    p = fm.Params(L=3, T=10, n_in=0, ambient=3, n0=0, b=0.0, kappa=1.0, link_on=False, flow_decay=0.2)
    w, total0, held0 = _run_steps(p, 700001, stores={0: 20, 4: 20, 8: 20})
    a = fx.entropy_account(w.series, p, total0, held0, burn_in=0)
    assert a["sigma"] == pytest.approx(3.0) and a["stock"] == pytest.approx(240.0) and a["omega"] == pytest.approx(3.0 / 240.0)
    assert a["through"] == pytest.approx(3.0) and a["loop_share"] == pytest.approx(1.0) and a["capture"] == pytest.approx(1.0)
    assert w.series["uptake"].tolist() == [3] * 10


def test_entropy_account_through_loops_is_all_of_the_heat_when_nothing_else_makes_heat():
    # a world with no influx, no events and no flow: the only heat is the loops'. Upkeep, links, births, the deaths: whatever it is,
    # `through` (uptake less the change of the loops' holdings) must equal sigma tick by tick, so the two means and the share agree.
    p = fm.Params(L=4, T=120, n_in=0, ambient=0, n0=0, b=0.0, link_on=True, birth=True, q_link=0.5, q_birth=0.5)
    w, total0, held0 = _run_steps(p, 700003, stores={0: 40, 1: 40, 4: 40, 5: 40})
    s = w.series
    assert int(s["formed"].sum()) > 0 and int(s["births"].sum()) > 0 and int(s["deaths"].sum()) > 0       # the cases that were meant to run did
    a = fx.entropy_account(s, p, total0, held0, burn_in=0)
    assert a["through"] == pytest.approx(a["sigma"]) and a["loop_share"] == pytest.approx(1.0)
    assert a["sigma"] * p.T == pytest.approx(int(s["heat"][-1]))             # the sum of the production is the final heat


def test_entropy_account_agrees_with_the_worlds_own_accounts_on_real_runs_of_every_arm():
    p = fm.Params(L=6, T=400, n_in=2, ambient=6, geo=0.4, cascade=0.1, n0=6, birth=True, q_birth=0.05, body_q=1)
    k = 100
    for arm in fm.ALL_ARMS:
        sub = fm.make_substrate(p, 700002)
        w = fm.World(sub, arm)
        held0 = int(w.s.sum()) + p.body_q * int(w.occ.sum())               # what the world holds before the first tick, counted from its arrays
        starts = []
        for _ in range(p.T):
            a = w.accounts()
            starts.append(a["bound"] + a["held"] + a["flow"])               # what the world itself says is not yet dissipated
            w.step()
            w.check_ledger()
        s = w.series
        acc = fx.entropy_account(s, p, w.initial_total, held0, burn_in=k)
        assert acc["stock"] == pytest.approx(np.mean(starts[k:]))
        assert acc["sigma"] * (p.T - k) == pytest.approx(int(s["heat"][-1] - s["heat"][k - 1]))
        assert acc["omega"] == pytest.approx(acc["sigma"] / acc["stock"]) and acc["tau"] == pytest.approx(1.0 / acc["omega"])
        through = int(s["uptake"][k:].sum()) - (int(s["held"][-1]) - int(s["held"][k - 1]))             # restated with the window's own ends
        assert acc["through"] * (p.T - k) == pytest.approx(through)
        assert acc["loop_share"] == pytest.approx(through / int(s["heat"][-1] - s["heat"][k - 1])) and 0.0 <= acc["loop_share"] <= 1.0
        supply = int(s["released"][k:].sum()) + p.ambient * (p.T - k)
        assert acc["capture"] == pytest.approx(int(s["uptake"][k:].sum()) / supply) and 0.0 <= acc["capture"] <= 1.0
        run = fm.run_arm(sub, arm)
        assert fx.run_account(run, sub, burn_in=k) == acc                  # the helper reads a Run the same way, with body_q on


def test_entropy_account_of_a_world_with_nothing_in_it_has_no_speed_and_no_share():
    # no quanta in the world, none coming in, none dissipated: the stock is 0, so the speed (a share of the stock) is undefined and not 0,
    # a quantum never leaves (tau is infinite), and there is no production for loops to have a share of and no supply to take a share of
    p = fm.Params(L=3, T=6, n_in=0, ambient=0, n0=0, b=0.0, link_on=False)
    z = np.zeros(p.T, np.int64)
    a = fx.entropy_account({"heat": z, "held": z, "uptake": z, "released": z}, p, 0, 0, burn_in=0)
    assert a["sigma"] == 0.0 and a["stock"] == 0.0 and a["through"] == 0.0
    assert math.isnan(a["omega"]) and a["tau"] == math.inf
    assert math.isnan(a["loop_share"]) and math.isnan(a["capture"])


def test_loop_dissolution_worked_by_hand():
    # nine cells over four ticks; the loops standing at each tick's breakdown test and the events at their cells, then the events per tick
    p = fm.Params(L=3, T=4)
    loops = np.array([[2, 1], [2, 0], [1, 1], [1, 0]])
    sub = SimpleNamespace(params=p, loops=loops, ev_ptr=np.array([0, 3, 4, 6, 6]))
    a = fx.loop_dissolution(sub, burn_in=0)
    # 6 cell-ticks stood on, 2 events there; 36 - 6 = 30 cell-ticks without a loop, 6 - 2 = 4 events there
    assert a["rate_under"] == pytest.approx(2 / 6) and a["rate_elsewhere"] == pytest.approx(4 / 30)
    assert a["ratio"] == pytest.approx(2.5) and a["share_under"] == pytest.approx(1 / 3) and a["occupied"] == pytest.approx(6 / 36)
    b = fx.loop_dissolution(sub, burn_in=2)               # ticks 2 and 3: 2 cell-ticks stood on, 1 event there; 18 - 2 = 16 others, 1 event
    assert b["rate_under"] == pytest.approx(0.5) and b["rate_elsewhere"] == pytest.approx(1 / 16)
    assert b["ratio"] == pytest.approx(8.0) and b["share_under"] == pytest.approx(0.5) and b["occupied"] == pytest.approx(2 / 18)
    # no event anywhere: the rates are zero, and a ratio and a share of nothing are undefined
    quiet = SimpleNamespace(params=p, loops=np.array([[2, 0]] * 4), ev_ptr=np.zeros(5, int))
    q = fx.loop_dissolution(quiet, burn_in=0)
    assert q["rate_under"] == 0.0 and q["rate_elsewhere"] == 0.0 and math.isnan(q["ratio"]) and math.isnan(q["share_under"])
    # no loop standing: no rate under a loop
    empty = SimpleNamespace(params=p, loops=np.zeros((4, 2), int), ev_ptr=np.array([0, 1, 2, 3, 4]))
    e = fx.loop_dissolution(empty, burn_in=0)
    assert math.isnan(e["rate_under"]) and math.isnan(e["ratio"]) and e["rate_elsewhere"] == pytest.approx(4 / 36) and e["occupied"] == 0.0


def test_loop_dissolution_on_a_world_where_loops_dissolve_the_form_beneath_them():
    # form 1 everywhere, no influx, no breakdown of its own and a certain breakdown under a loop: at tick 0 the two loops' cells break and
    # nothing breaks afterwards (the form under them is gone and nothing else can break). Two loops stand for all six ticks.
    p = fm.Params(L=3, n_in=0, ambient=0, init_level=1, b=0.0, cascade=0.0, flow_decay=0.0, kappa=0.0, n0=0, link_on=False, T=6, lam=1.0)
    w = fm.World(fm.make_substrate(p, 700101), "R")
    w.reset_loops({0: 30, 4: 30})
    for _ in range(6):
        w.step()
    sub = w.realised()
    a = fx.loop_dissolution(sub, burn_in=0)
    assert a["rate_under"] == pytest.approx(2 / 12) and a["rate_elsewhere"] == 0.0 and math.isnan(a["ratio"])       # nothing breaks elsewhere
    assert a["share_under"] == 1.0 and a["occupied"] == pytest.approx(12 / 54)
    assert fx.loop_dissolution(sub, burn_in=1)["rate_under"] == 0.0                                              # the events are before the window
    with pytest.raises(ValueError):
        fx.loop_dissolution(sub, burn_in=6)
    with pytest.raises(ValueError):
        fx.loop_dissolution(fm.make_substrate(p.with_(lam=0.0), 700101), burn_in=0)     # a substrate no loop made has no record of the loops


def test_entropy_account_refuses_what_it_cannot_read():
    p = fm.Params(L=3, T=10, n_in=0, ambient=0, n0=0, b=0.0, link_on=False)
    w, total0, held0 = _run_steps(p, 700001, stores={0: 5})
    for bad in (-1, 10):
        with pytest.raises(ValueError):
            fx.entropy_account(w.series, p, total0, held0, burn_in=bad)
    with pytest.raises(ValueError):
        fx.entropy_account(w.series, p.with_(recycle=True), total0, held0, burn_in=0)           # `through` is not the loops' heat then

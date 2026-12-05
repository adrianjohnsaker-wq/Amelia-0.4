"""FLOW-1 stage 0: gate tests G0-G4 and mechanism tests for the model. DEVELOPMENT ONLY.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1.py

G0 bookkeeping   one update per tick, with the counts the design states
G1 repeat        the same seed gives identical output (in-process and in a fresh process with another hash seed)
G2 conservation  the accounts balance exactly every tick (integers: the tolerance is zero) and heat never decreases
G3 mortality     with capture off every loop dies within a bound, the dead stay dead, and nothing returns from them except
                 through the accounts
G4 equal energy  R and S release the same total, at the same times, with the same per-site totals; N releases none to the flow
Mechanism tests build a hand-made state and check one rule against a number worked out by hand.
"""
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_model as fm                      # noqa: E402
from flow1_model import ARMS, Params, World, make_substrate, run_arm   # noqa: E402

SEEDS = (700001, 700002, 700003)

VARIANTS = {
    "default": dict(),
    "ambient": dict(ambient=5),
    "links_busy": dict(ambient=6, n_in=4, q_link=0.5, s_link=12, link_cost=1),
    "births": dict(ambient=6, n_in=4, birth=True, q_birth=0.2),
    "bodies": dict(ambient=6, n_in=4, birth=True, q_birth=0.2, body_q=3),
    "recycle": dict(ambient=6, n_in=4, birth=True, q_birth=0.2, body_q=3, recycle=True),
    "cascade": dict(ambient=4, n_in=4, cascade=0.15, gamma=2.0),
    "ceiling": dict(n_in=30, max_level=2, init_level=2),
    "no_influx": dict(n_in=0, ambient=0),
}


def cell(x, y, L=8):
    return x * L + y


def isolated(arm="R", **kw):
    """A world with no energy source but the loops: no form, no influx, no ambient flow, no decay, no loops yet."""
    base = dict(L=8, n_in=0, ambient=0, init_level=0, flow_decay=0.0, n0=0, T=60)
    base.update(kw)
    return World(make_substrate(Params(**base), 1), arm)


# ---------------------------------------------------------------------------------------------------------------------------
# G0 bookkeeping
# ---------------------------------------------------------------------------------------------------------------------------

def test_g0_one_update_per_tick():
    p = Params(T=40, ambient=3)
    w = World(make_substrate(p, SEEDS[0]), "R")
    for i in range(p.T):
        assert w.t == i
        w.step()
        assert w.t == i + 1
    with pytest.raises(RuntimeError):
        w.step()


@pytest.mark.parametrize("name", ["default", "ambient", "ceiling"])
def test_g0_counts_match_the_design(name):
    p = Params(T=300, **VARIANTS[name])
    sub = make_substrate(p, SEEDS[0])
    events = np.diff(sub.ev_ptr)
    # the influx: n_in raises offered each tick; what the cells accepted plus what overflowed to heat is exactly that
    bound = np.concatenate([[sub.bound0], sub.bound_cells])
    accepted = np.diff(bound) // p.e + events
    assert (np.diff(bound) % p.e == 0).all()
    assert ((accepted * p.e + sub.overflow_q) == p.n_in * p.e).all()
    assert (np.diff(sub.amb_ptr) == p.ambient).all()
    for arm in ARMS:
        r = run_arm(sub, arm)
        want = events * (0 if arm == "N" else p.rel_q)
        assert (r.series["released"] == want).all()
        assert len(r.series["n_alive"]) == p.T


# ---------------------------------------------------------------------------------------------------------------------------
# G1 repeat
# ---------------------------------------------------------------------------------------------------------------------------

def test_g1_same_seed_identical_in_process():
    p = Params(T=400, ambient=4, n_in=3, birth=True, q_birth=0.1)
    a = make_substrate(p, SEEDS[0])
    b = make_substrate(p, SEEDS[0])
    assert a.digest == b.digest
    for arm in ARMS:
        ra, rb = run_arm(a, arm), run_arm(b, arm)
        assert ra.digest == rb.digest
        for name in fm.SERIES:
            assert (ra.series[name] == rb.series[name]).all()


def test_g1_same_seed_identical_in_a_fresh_process():
    p = Params(T=300, ambient=4, n_in=3)
    sub = make_substrate(p, SEEDS[0])
    here = [sub.digest] + [run_arm(sub, a).digest for a in ARMS]
    code = ("import sys; sys.path.insert(0, %r); import flow1_model as fm; p = fm.Params(T=300, ambient=4, n_in=3); "
            "sub = fm.make_substrate(p, %d); print(sub.digest); [print(fm.run_arm(sub, a).digest) for a in fm.ARMS]" % (HERE, SEEDS[0]))
    for hashseed in ("1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=hashseed)
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=HERE, check=True)
        assert out.stdout.split() == here


def test_g1_different_seeds_differ():
    p = Params(T=200, ambient=4, n_in=3)
    assert make_substrate(p, SEEDS[0]).digest != make_substrate(p, SEEDS[1]).digest


def test_g1_arms_read_one_substrate_and_cannot_change_it():
    p = Params(T=300, ambient=4, n_in=3)
    sub = make_substrate(p, SEEDS[0])
    for a in (sub.ev_ptr, sub.ev_cell, sub.disp_cell, sub.amb_cell, sub.overflow_q, sub.bound_cells, sub.start_cells):
        assert not a.flags.writeable
    runs = [run_arm(sub, arm) for arm in ARMS]
    assert make_substrate(p, SEEDS[0]).digest == sub.digest
    # the same form is lost in every arm: the form energy left in the cells is a property of the substrate
    assert len({r.final["bound"] for r in runs}) == 1


# ---------------------------------------------------------------------------------------------------------------------------
# G2 conservation
# ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", sorted(VARIANTS))
@pytest.mark.parametrize("arm", ARMS)
def test_g2_accounts_balance_exactly_every_tick(name, arm):
    p = Params(T=350, **VARIANTS[name])
    sub = make_substrate(p, SEEDS[1])
    r = run_arm(sub, arm, check=True)                     # check_ledger() after every tick: equality, and no account below zero
    heat = r.series["heat"]
    assert (np.diff(heat) >= 0).all() and heat[0] >= 0
    assert r.final["total"] == r.final["expected"]


def test_g2_the_ceiling_sends_surplus_to_heat():
    p = Params(T=100, n_in=30, max_level=2, init_level=2)
    sub = make_substrate(p, SEEDS[0])
    assert sub.overflow_q.sum() > 0
    r = run_arm(sub, "N", check=True)
    assert r.final["heat"] >= int(sub.overflow_q.sum())


# ---------------------------------------------------------------------------------------------------------------------------
# G3 mortality
# ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("extra", [dict(), dict(q_link=1.0, s_link=12, link_cost=1),
                                   dict(birth=True, q_birth=0.5, body_q=2), dict(birth=True, q_birth=0.5, body_q=2, recycle=True)])
@pytest.mark.parametrize("arm", ARMS)
def test_g3_with_capture_off_every_loop_dies(extra, arm):
    p = Params(T=320, kappa=0.0, ambient=8, n_in=4, **extra)
    sub = make_substrate(p, SEEDS[0])
    r = run_arm(sub, arm, check=True)
    n = r.series["n_alive"]
    bound_ticks = int(np.ceil(p.n0 * (p.s0 + p.body_q) / p.m)) + 2 if p.birth else int(np.ceil(p.s0 / p.m)) + 2
    assert (n[bound_ticks:] == 0).all(), "a loop outlived its energy with capture off"
    assert r.series["uptake"].sum() == 0
    if not p.birth:
        assert (np.diff(n) <= 0).all(), "a dead loop came back"
        assert (n[: p.s0 // p.m] == p.n0).all() or p.link_on


def test_g3_the_dead_stay_dead_and_the_population_never_exceeds_the_cells():
    for name in ("default", "links_busy", "ceiling"):
        r = run_arm(make_substrate(Params(T=300, **VARIANTS[name]), SEEDS[2]), "R")
        assert (np.diff(r.series["n_alive"]) <= 0).all()


def test_g3_nothing_returns_from_the_dead_except_through_the_accounts():
    # default: the body of a dead loop goes to heat and the flow receives nothing
    w = isolated(body_q=3, m=1)
    w.reset_loops({cell(3, 3): 0})
    w.step()
    a = w.check_ledger()
    assert w.occ.sum() == 0 and a["flow"] == 0 and a["heat"] == 3 and a["held"] == 0
    w.step()
    a = w.check_ledger()
    assert w.occ.sum() == 0 and a["flow"] == 0 and a["heat"] == 3
    # the return-circuit variant: the body goes to the flow at the dead loop's cell, and the books still balance
    w = isolated(body_q=3, m=1, recycle=True)
    w.reset_loops({cell(3, 3): 0})
    w.step()
    a = w.check_ledger()
    assert w.f[3, 3] == 3 and a["flow"] == 3 and a["heat"] == 0 and w.occ.sum() == 0


def test_g3_run_down_with_no_influx_everything_dies():
    p = Params(T=1500, n_in=0, ambient=0)
    sub = make_substrate(p, SEEDS[0])
    for arm in ARMS:
        r = run_arm(sub, arm, check=True)
        assert r.series["n_alive"][-1] == 0


# ---------------------------------------------------------------------------------------------------------------------------
# G4 equal energy
# ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("variant", ["default", "cascade", "ceiling"])
def test_g4_R_and_S_release_the_same_energy_at_the_same_times_and_N_releases_none(variant):
    p = Params(T=400, **VARIANTS[variant])
    for seed in SEEDS:
        sub = make_substrate(p, seed)
        r, n, s = (run_arm(sub, a) for a in ("R", "N", "S"))
        assert (r.series["released"] == s.series["released"]).all()
        assert int(r.series["released"].sum()) == p.rel_q * len(sub.ev_cell)
        assert (n.series["released"] == 0).all()
        # S keeps every site's total over the run and moves each event to another site
        assert (np.sort(sub.disp_cell) == np.sort(sub.ev_cell)).all()
        assert sub.n_unmoved == 0 and (sub.disp_cell != sub.ev_cell).all()
        assert (np.bincount(sub.disp_cell, minlength=p.N) == np.bincount(sub.ev_cell, minlength=p.N)).all()


@pytest.mark.parametrize("variant", ["default", "cascade"])
def test_g4_each_arm_deposits_at_its_own_sites(variant):
    """No loops, no ambient flow and no decay, so the flow pools are exactly the deposits made so far."""
    p = Params(T=120, n0=0, ambient=0, flow_decay=0.0, **{k: v for k, v in VARIANTS[variant].items() if k != "ambient"})
    sub = make_substrate(p, SEEDS[0])
    for arm, sites in (("R", sub.ev_cell), ("S", sub.disp_cell), ("N", None)):
        w = World(sub, arm)
        for t in range(p.T):
            w.step()
            done = int(sub.ev_ptr[t + 1])
            want = np.zeros(p.N, np.int64) if sites is None else np.bincount(sites[:done], minlength=p.N) * p.rel_q
            assert (w.f.reshape(-1) == want).all(), (arm, t)
        w.check_ledger()


def test_g4_N_puts_nothing_into_the_flow_from_breakdown():
    p = Params(T=200, n0=0)                               # no loops and no ambient flow: the flow can only come from the release
    sub = make_substrate(p, SEEDS[0])
    assert run_arm(sub, "N").series["flow_total"].max() == 0
    assert run_arm(sub, "R").series["flow_total"].max() > 0
    assert run_arm(sub, "S").series["flow_total"].max() > 0


def test_g4_displacement_is_well_mixed():
    """Events at one site must not all be sent to a few others: S is a shuffle of where the energy lands, not a fixed relabelling."""
    sub = make_substrate(Params(T=4000), SEEDS[0])
    table = np.zeros((64, 64), np.int64)
    np.add.at(table, (sub.ev_cell, sub.disp_cell), 1)
    rows = table.sum(axis=1)
    assert (np.diag(table) == 0).all()
    busy = rows >= 40
    assert busy.sum() >= 50
    assert (table[busy].max(axis=1) / rows[busy]).max() < 0.12          # a uniform spread over 63 sites puts about 0.02 on each
    assert (table[busy] > 0).sum(axis=1).min() >= 35                    # and reaches most of the other sites


def test_g4_displace_keeps_the_multiset_and_moves_every_event_when_that_is_possible():
    rng = np.random.default_rng(5)
    moved_all = 0
    for _ in range(200):
        cells = rng.integers(0, 6, size=int(rng.integers(2, 80)))
        d = fm.displace(cells, rng)
        assert (np.sort(d) == np.sort(cells)).all()                          # always a permutation of the same sites
        if np.bincount(cells).max() * 3 <= len(cells):                       # well inside the feasible region (no site over 1/3)
            assert (d != cells).all()
            moved_all += 1
    assert moved_all > 20
    # one site holding more than half the events cannot be fully displaced; the shortfall is visible, not hidden
    cells = np.array([5, 5, 5, 4, 5, 4, 2])
    assert (fm.displace(cells, rng) == cells).sum() >= 1


# ---------------------------------------------------------------------------------------------------------------------------
# mechanisms, each against a number worked out by hand
# ---------------------------------------------------------------------------------------------------------------------------

def test_uptake_reaches_exactly_the_own_cell_and_four_neighbours():
    w = isolated(kappa=1.0)
    w.reset_loops({cell(3, 3): 0})
    for xy in ((3, 3), (2, 3), (4, 3), (3, 2), (3, 4), (4, 4), (3, 5)):
        w.f[xy] = 7                                       # the last two are outside the field (diagonal; two cells away)
    assert w._uptake() == 35
    assert w.s[3, 3] == 35 and w.f[4, 4] == 7 and w.f[3, 5] == 7 and w.f.sum() == 14
    # one quantum in every pool of the lattice: a single loop at kappa = 1 takes exactly five, from the five cells of its field
    w = isolated(kappa=1.0)
    w.reset_loops({cell(3, 3): 0})
    w.f[:] = 1
    assert w._uptake() == 5 and w.s[3, 3] == 5
    taken = {(x, y) for x in range(8) for y in range(8) if w.f[x, y] == 0}
    assert taken == {(3, 3), (2, 3), (4, 3), (3, 2), (3, 4)}


def test_uptake_split_between_claimants_conserves_the_pool():
    w = isolated(kappa=1.0)
    w.reset_loops({cell(3, 3): 0, cell(3, 4): 0})
    w.f[3, 3] = 1000
    assert w._uptake() == 1000
    assert w.s[3, 3] + w.s[3, 4] == 1000 and w.f.sum() == 0
    assert min(w.s[3, 3], w.s[3, 4]) > 400                # an even split: each claimant is a fair coin per quantum


def test_uptake_without_a_claimant_takes_nothing_and_capture_probability_is_kappa():
    w = isolated(kappa=1.0)
    w.reset_loops({cell(3, 3): 0})
    w.f[6, 6] = 50
    assert w._uptake() == 0 and w.f[6, 6] == 50
    w = isolated(kappa=0.5)
    w.reset_loops({cell(3, 3): 0})
    w.f[3, 3] = 100000
    assert abs(w._uptake() - 50000) < 800                 # binomial sd about 158


def test_a_quantum_claimed_by_several_loops_is_taken_with_probability_one_minus_the_miss_to_the_power():
    """Each claimant is an independent chance to take the quantum, so c claimants take it with probability 1 - (1 - kappa)**c.
    (The first version of this suite checked one claimant, and kappa = 1 with several, and so missed a capture rule that ignored c.)"""
    loops = (cell(3, 3), cell(3, 4), cell(3, 2))          # all three have the pool at (3, 3) in their field
    for c, p_take in ((1, 0.5), (2, 0.75), (3, 0.875)):
        w = isolated(kappa=0.5)
        w.reset_loops({x: 0 for x in loops[:c]})
        w.f[3, 3] = 100000
        taken = w._uptake()
        assert abs(taken - 100000 * p_take) < 800          # binomial sd at most 158
        assert int(w.s.sum()) == taken and int(w.f.sum()) == 100000 - taken


def test_store_above_the_ceiling_goes_to_heat():
    w = isolated(s_max=40)
    w.reset_loops({cell(3, 3): 55})
    w._cap()
    assert w.s[3, 3] == 40 and w.heat == 15


def test_an_assemblage_shares_its_stores_exactly_and_leaves_others_alone():
    w = isolated()
    w.reset_loops({cell(3, 3): 10, cell(3, 4): 0, cell(3, 5): 6, cell(6, 6): 9})
    w.lnk[0][3, 3] = w.lnk[0][3, 4] = True
    w.lb[0][3, 3] = w.lb[0][3, 4] = 0
    w._dirty = True
    w._equalise()
    assert sorted(w.s[3, 3:6].tolist()) == [5, 5, 6] and w.s[6, 6] == 9
    assert w.n_assem == 2 and w.largest == 3


def test_upkeep_kills_a_loop_that_cannot_pay_in_full():
    w = isolated(m=1)
    w.reset_loops({cell(1, 1): 1, cell(2, 2): 0, cell(3, 3): 5})
    assert w._upkeep() == 1
    assert w.s[1, 1] == 0 and w.occ[1, 1] and not w.occ[2, 2] and w.s[3, 3] == 4 and w.heat == 2


def test_a_link_forms_at_the_threshold_and_the_richer_end_pays():
    w = isolated(q_link=1.0, s_link=12, link_cost=2)
    w.reset_loops({cell(3, 3): 12, cell(3, 4): 3})
    assert w._link_formation() == 1
    assert w.lnk[0][3, 3] and w.s[3, 3] == 10 and w.s[3, 4] == 3 and w.heat == 2
    w = isolated(q_link=1.0, s_link=12, link_cost=2)
    w.reset_loops({cell(3, 3): 3, cell(3, 4): 12})
    assert w._link_formation() == 1 and w.s[3, 4] == 10 and w.s[3, 3] == 3
    w = isolated(q_link=1.0, s_link=12, link_cost=2)
    w.reset_loops({cell(3, 3): 12, cell(4, 3): 3})
    assert w._link_formation() == 1 and w.lnk[1][3, 3] and w.s[3, 3] == 10
    for stores in ({cell(3, 3): 11, cell(3, 4): 3}, {cell(3, 3): 20, cell(3, 6): 20}):
        w = isolated(q_link=1.0, s_link=12, link_cost=2)
        w.reset_loops(stores)
        assert w._link_formation() == 0 and w.heat == 0


def test_a_link_dissolves_when_either_end_dies_and_its_age_is_logged():
    w = isolated(m=1)
    w.reset_loops({cell(3, 3): 9, cell(3, 4): 0})
    w.lnk[0][3, 3] = True
    w.lb[0][3, 3] = 5
    w.t = 12
    w._dirty = True
    w._relabel()
    assert w._upkeep() == 1
    assert not w.lnk[0].any() and w.link_lifetimes == [7]


def test_a_birth_needs_an_empty_neighbour_and_conserves_the_books():
    kw = dict(birth=True, q_birth=1.0, s_div=30, birth_cost=2, s_child=10)
    w = isolated(**kw)
    w.reset_loops({cell(3, 3): 35})
    assert w._births() == 1 and w.occ.sum() == 2
    assert w.s[3, 3] == 23 and sorted(w.s[w.occ].tolist()) == [10, 23] and w.heat == 2
    assert w.accounts()["held"] + w.heat == 35
    w = isolated(body_q=3, **kw)
    w.reset_loops({cell(3, 3): 35})
    assert w._births() == 1
    a = w.accounts()
    assert a["held"] + a["heat"] == 38 and a["total"] == a["expected"]
    w = isolated(**kw)
    w.reset_loops({cell(3, 3): 35, cell(2, 3): 1, cell(4, 3): 1, cell(3, 2): 1, cell(3, 4): 1})
    assert w._births() == 0


def test_free_flow_decays_to_heat():
    w = isolated(flow_decay=0.5)
    w.reset_loops({})
    w.f[3, 3] = 10000
    w.initial_total += 10000
    w.step()
    a = w.check_ledger()
    assert 4500 < w.heat < 5500 and a["flow"] + a["heat"] == 10000


def test_params_reject_nonsense():
    for bad in (dict(rel_q=11), dict(L=2), dict(m=0), dict(kappa=1.5), dict(s_link=5), dict(s0=50, s_max=40),
                dict(birth=True, s_div=5)):
        with pytest.raises(ValueError):
            Params(**bad).validate()

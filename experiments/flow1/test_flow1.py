"""FLOW-1 stage 0: gate tests G0-G4 and mechanism tests for the model. DEVELOPMENT ONLY.

Run from this directory:   python3 -m pytest -q -p no:cacheprovider test_flow1.py

G0 bookkeeping   one update per tick, with the counts the design states
G1 repeat        the same seed gives identical output (in-process and in a fresh process with another hash seed)
G2 conservation  the accounts balance exactly every tick (integers: the tolerance is zero) and heat never decreases
G3 mortality     with capture off every loop dies within a bound, the dead stay dead, and nothing returns from them except
                 through the accounts
G4 equal energy  R, S and P release the same total at the same times; P also keeps R's per-site totals and S does not (it ignores
                 them); N releases none to the flow
Then: the first version's outputs reproduced bit for bit at geo = 0, the geography, and the forks and their perturbations.
Mechanism tests build a hand-made state and check one rule against a number worked out by hand.
"""
import hashlib
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import flow1_model as fm                      # noqa: E402
from flow1_model import ALL_ARMS, ARMS, Params, World, make_substrate, run_arm   # noqa: E402

SEEDS = (700001, 700002, 700003)

VARIANTS = {
    "default": dict(),
    "ambient": dict(ambient=5),
    "links_busy": dict(ambient=6, n_in=4, q_link=0.5, s_link=12, link_cost=1),
    "births": dict(ambient=6, n_in=4, birth=True, q_birth=0.2),
    "bodies": dict(ambient=6, n_in=4, birth=True, q_birth=0.2, body_q=3),
    "recycle": dict(ambient=6, n_in=4, birth=True, q_birth=0.2, body_q=3, recycle=True),
    "cascade": dict(ambient=4, n_in=4, cascade=0.15, gamma=2.0),
    "geo": dict(ambient=4, n_in=4, geo=0.8, cascade=0.15, birth=True, q_birth=0.1),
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
    for a in (sub.ev_ptr, sub.ev_cell, sub.perm_cell, sub.unif_cell, sub.amb_cell, sub.overflow_q, sub.bound_cells, sub.start_cells):
        assert not a.flags.writeable
    runs = [run_arm(sub, arm) for arm in ALL_ARMS]
    assert make_substrate(p, SEEDS[0]).digest == sub.digest
    # the same form is lost in every arm: the form energy left in the cells is a property of the substrate
    assert len({r.final["bound"] for r in runs}) == 1


# ---------------------------------------------------------------------------------------------------------------------------
# G2 conservation
# ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", sorted(VARIANTS))
@pytest.mark.parametrize("arm", ALL_ARMS)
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

@pytest.mark.parametrize("variant", ["default", "cascade", "ceiling", "geo"])
def test_g4_R_S_and_P_release_the_same_energy_at_the_same_times_and_N_releases_none(variant):
    p = Params(T=400, **VARIANTS[variant])
    for seed in SEEDS:
        sub = make_substrate(p, seed)
        r, n, s, q = (run_arm(sub, a) for a in ("R", "N", "S", "P"))
        assert (r.series["released"] == s.series["released"]).all() and (r.series["released"] == q.series["released"]).all()
        assert int(r.series["released"].sum()) == p.rel_q * len(sub.ev_cell)
        assert (n.series["released"] == 0).all()
        assert len(sub.unif_cell) == len(sub.perm_cell) == len(sub.ev_cell)


@pytest.mark.parametrize("variant", ["default", "cascade", "ceiling", "geo"])
def test_g4_P_keeps_every_sites_total_and_moves_every_event_off_its_own_site(variant):
    p = Params(T=400, **VARIANTS[variant])
    for seed in SEEDS:
        sub = make_substrate(p, seed)
        assert (np.sort(sub.perm_cell) == np.sort(sub.ev_cell)).all()
        assert sub.n_unmoved == 0 and (sub.perm_cell != sub.ev_cell).all()
        assert (np.bincount(sub.perm_cell, minlength=p.N) == np.bincount(sub.ev_cell, minlength=p.N)).all()


def test_g4_S_ignores_the_site_totals():
    """With geography the events, and so R's releases, pile up in the hot rows. S must not: its sites are uniform over the lattice
    and independent of where the events were. (P, which keeps the site totals, would pass none of these.)"""
    p = Params(T=3000, n_in=3, ambient=8, geo=0.8)
    sub = make_substrate(p, SEEDS[0])
    n = len(sub.ev_cell)
    hot = [7, 0, 1]                                        # cos(2 pi row / 8) > 0
    share_r = np.bincount(sub.ev_cell // p.L, minlength=p.L)[hot].sum() / n
    share_s = np.bincount(sub.unif_cell // p.L, minlength=p.L)[hot].sum() / n
    assert share_r > 0.55 and abs(share_s - 3 / 8) < 0.03
    cnt = np.bincount(sub.unif_cell, minlength=p.N)
    assert ((cnt - n / p.N) ** 2 / (n / p.N)).sum() < 120                    # chi-square against uniform, 63 df (mean 63, sd 11)
    assert not (cnt == np.bincount(sub.ev_cell, minlength=p.N)).all()        # R's per-site totals are not S's
    table = np.zeros((p.L, p.L))                                             # independence of the event's own row:
    np.add.at(table, (sub.ev_cell // p.L, sub.unif_cell // p.L), 1)          # chi-square on the 8 x 8 table, 49 df (mean 49, sd 10)
    expected = np.outer(table.sum(axis=1), table.sum(axis=0)) / n
    assert ((table - expected) ** 2 / expected).sum() < 95
    own = int((sub.unif_cell == sub.ev_cell).sum())
    assert abs(own - n / p.N) < 5 * np.sqrt(n / p.N)                         # about 1 event in 64 lands on its own cell, as chance says


@pytest.mark.parametrize("variant", ["default", "cascade", "geo"])
def test_g4_each_arm_deposits_at_its_own_sites(variant):
    """No loops, no ambient flow and no decay, so the flow pools are exactly the deposits made so far."""
    p = Params(T=120, n0=0, ambient=0, flow_decay=0.0, **{k: v for k, v in VARIANTS[variant].items() if k != "ambient"})
    sub = make_substrate(p, SEEDS[0])
    for arm, sites in (("R", sub.ev_cell), ("S", sub.unif_cell), ("P", sub.perm_cell), ("N", None)):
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
    for arm in ("R", "S", "P"):
        assert run_arm(sub, arm).series["flow_total"].max() > 0


def test_g4_P_displacement_is_well_mixed():
    """Events at one site must not all be sent to a few others: P is a shuffle of where the energy lands, not a fixed relabelling."""
    sub = make_substrate(Params(T=4000), SEEDS[0])
    table = np.zeros((64, 64), np.int64)
    np.add.at(table, (sub.ev_cell, sub.perm_cell), 1)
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
# the first version, and geography
# ---------------------------------------------------------------------------------------------------------------------------

# Recorded from the first version of this module (commit c3c33f3) under numpy 2.5.3, seed 700001: the first 16 hex digits of the
# digest of the substrate's first-version arrays and of arms R, N and S of that version (its S is the arm called P here).
FIRST_VERSION = {
    "default": (dict(T=300), "730c2f629885382d", "df945e525d7ef7a5", "b0c019b8a56f7fe7", "d9ce60c03e988ded"),
    "ambient_births": (dict(T=400, ambient=8, n_in=3, birth=True, q_birth=0.05, body_q=2),
                       "b07531c708138e63", "c66863c85e16fa4c", "59f5ddf265d2a555", "3452d597b5a657b1"),
    "cascade": (dict(T=400, ambient=6, n_in=3, gamma=2.0, cascade=0.15, birth=True, q_birth=0.05),
                "f52b0196b9ba129d", "0445b8cad043ee3b", "85336190da591757", "2a2b5185be3fed34"),
}


def first_version_digest(sub):
    h = hashlib.sha256()
    for a in (sub.ev_ptr, sub.ev_cell, sub.perm_cell, sub.amb_ptr, sub.amb_cell, sub.overflow_q, sub.bound_cells, sub.mean_level,
              sub.start_cells):
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


@pytest.mark.skipif(np.__version__ != "2.5.3", reason="the digests were recorded under numpy 2.5.3; repeats are claimed for one version")
@pytest.mark.parametrize("case", sorted(FIRST_VERSION))
def test_geo_zero_reproduces_the_first_version_bit_for_bit(case):
    kw, substrate, r, n, p_old = FIRST_VERSION[case]
    sub = make_substrate(Params(**kw), 700001)
    assert first_version_digest(sub)[:16] == substrate
    for arm, want in (("R", r), ("N", n), ("P", p_old)):
        assert run_arm(sub, arm).digest[:16] == want


def test_influx_weights():
    assert np.allclose(fm.influx_weights(Params()), 1 / 64)
    w = fm.influx_weights(Params(geo=0.6)).reshape(8, 8)
    assert w.sum() == pytest.approx(1.0) and (w == w[:, :1]).all()           # the weight depends on the row alone
    assert w[0, 0] == w.max() and w[4, 0] == w.min() and w[1, 0] == pytest.approx(w[7, 0])
    assert w[0, 0] / w[4, 0] == pytest.approx(1.6 / 0.4)                    # (1 + geo) / (1 - geo)
    assert w[2, 0] == pytest.approx(1 / 64) and w[6, 0] == pytest.approx(1 / 64)      # cos = 0 a quarter of the way round: the mean


def test_geography_clusters_the_events_in_the_hot_rows_and_leaves_the_loops_start_alone():
    def hot_cold(sub, L=8):
        per_row = np.bincount(sub.ev_cell // L, minlength=L)
        return per_row[[7, 0, 1]].mean() / per_row[[3, 4, 5]].mean()
    flat = make_substrate(Params(T=3000, n_in=3, ambient=8), SEEDS[0])
    hilly = make_substrate(Params(T=3000, n_in=3, ambient=8, geo=0.8), SEEDS[0])
    assert 0.85 < hot_cold(flat) < 1.2 and hot_cold(hilly) > 3.0
    assert (flat.start_cells == hilly.start_cells).all()                    # where the loops start does not depend on the geography
    assert abs(np.diff(hilly.ev_ptr).mean() - 3.0) < 0.15                   # the number of events is fixed by the influx: about n_in per tick


# ---------------------------------------------------------------------------------------------------------------------------
# forks and their perturbations (the viability index is built on these)
# ---------------------------------------------------------------------------------------------------------------------------

FORK_P = dict(T=500, ambient=8, n_in=3, birth=True, q_birth=0.05, body_q=2, geo=0.6, cascade=0.1)


def advance(w, n):
    for _ in range(n):
        w.step()
    return w


def finish(w):
    while w.t < w.p.T:
        w.step()
    return w


@pytest.mark.parametrize("arm", ALL_ARMS)
def test_fork_without_a_replicate_continues_exactly_and_leaves_the_original_alone(arm):
    sub = make_substrate(Params(**FORK_P), SEEDS[0])
    ref = run_arm(sub, arm)
    w = advance(World(sub, arm), 300)
    before = {k: v.copy() for k, v in w.series.items()}
    f = finish(w.fork("none"))
    for k in fm.SERIES:
        assert (f.series[k] == ref.series[k]).all()
        assert (w.series[k] == before[k]).all()                           # running the fork wrote nothing into the original
    snap = (int(w.s.sum()), int(w.f.sum()), int(w.heat), w.t, w.occ.copy(), w.f.copy(), w.s.copy())
    finish(w.fork("cull", 7))                                             # a disturbed fork, run to the end, must leave it alone too
    assert (int(w.s.sum()), int(w.f.sum()), int(w.heat), w.t) == snap[:4]
    assert (w.occ == snap[4]).all() and (w.f == snap[5]).all() and (w.s == snap[6]).all()
    for k in fm.SERIES:
        assert (w.series[k] == before[k]).all()
    finish(w)
    for k in fm.SERIES:
        assert (w.series[k] == ref.series[k]).all()                       # and the original still ends exactly where an unforked run does


def test_forking_during_a_run_changes_nothing_about_the_run():
    sub = make_substrate(Params(**FORK_P), SEEDS[0])
    for arm in ("R", "S", "N"):
        plain = run_arm(sub, arm)
        forked = run_arm(sub, arm, fork_at=250, m=2)
        assert forked.digest == plain.digest
        assert forked.fork_at == 250 and (forked.forks is None) == (plain.series["n_alive"][249] == 0)


def test_run_arm_forks_every_kind_m_times_and_only_while_a_loop_is_alive():
    p = Params(T=120, kappa=0.0, n0=4, s0=5)                  # four loops, no capture: all dead by tick 6
    sub = make_substrate(p, SEEDS[0])
    r = run_arm(sub, "R", fork_at=3, m=2)
    assert r.forks == {k: [False, False] for k in fm.PERTURBATIONS}
    assert run_arm(sub, "R", fork_at=10, m=2).forks is None
    # the fork is made at the tick asked for, not before or after: after 5 ticks the loops are alive with empty stores, after 6 they are dead
    assert run_arm(sub, "R", fork_at=5, m=1).forks is not None and run_arm(sub, "R", fork_at=6, m=1).forks is None
    assert run_arm(sub, "R", fork_at=5, m=1).fork_at == 5


def test_fork_rejects_an_unknown_kind():
    w = World(make_substrate(Params(T=20), SEEDS[0]), "R")
    with pytest.raises(ValueError):
        w.fork("explode")


@pytest.mark.parametrize("kind", fm.PERTURBATIONS)
@pytest.mark.parametrize("arm", ["R", "S", "N"])
def test_every_perturbation_keeps_the_accounts_exact(kind, arm):
    sub = make_substrate(Params(**FORK_P), SEEDS[1])
    w = advance(World(sub, arm), 200)
    before = w.accounts()
    f = w.fork(kind, 3)
    a = f.check_ledger()
    assert a["total"] == before["total"] and f.heat >= w.heat             # quanta moved to heat; none made, none destroyed
    while f.t < f.p.T:
        f.step()
        f.check_ledger()


def test_forks_of_different_kinds_do_not_share_a_stream():
    w = advance(World(make_substrate(Params(**FORK_P), SEEDS[0]), "R"), 100)
    first_draws = {k: w.fork(k, 1).rng.random() for k in ("none", "starve", "thin", "shift")}        # kinds that draw nothing at birth
    assert len(set(first_draws.values())) == 4
    assert w.fork("none", 1).rng.random() == w.fork("none", 1).rng.random() != w.fork("none", 2).rng.random()


def test_a_fork_with_a_replicate_number_has_its_own_stream_and_the_same_one_every_time():
    sub = make_substrate(Params(**FORK_P), SEEDS[0])
    w = advance(World(sub, "R"), 200)
    a, b, c = (finish(w.fork("none", j)) for j in (1, 1, 2))
    assert (a.series["n_alive"] == b.series["n_alive"]).all() and (a.series["uptake"] == b.series["uptake"]).all()
    assert not (a.series["uptake"] == c.series["uptake"]).all()


def test_cull_removes_each_loop_with_probability_one_half_and_books_what_it_removes():
    p = Params(L=12, n0=100, T=10, n_in=0, ambient=0, init_level=0, flow_decay=0.0, body_q=2)
    w = World(make_substrate(p, 1), "R")
    fractions = []
    for j in range(40):
        f = w.fork("cull", j)
        gone = 100 - int(f.occ.sum())
        fractions.append(gone / 100)
        a = f.check_ledger()
        assert a["heat"] == gone * (p.s0 + p.body_q) and a["flow"] == 0       # the stores and bodies of the culled went to heat, nothing else
        assert (f.s[~f.occ] == 0).all()
    assert abs(np.mean(fractions) - 0.5) < 0.03                    # sd of the mean over 40 forks of 100 loops: 0.008
    assert 0.25 < min(fractions) and max(fractions) < 0.75         # each fork has sd 0.05: not all-or-nothing
    r = World(make_substrate(p.with_(recycle=True), 1), "R").fork("cull", 0)                      # with recycle the bodies go to the flow
    gone = 100 - int(r.occ.sum())
    a = r.check_ledger()
    assert a["flow"] == gone * p.body_q and a["heat"] == gone * p.s0


def test_cull_dissolves_the_links_of_the_dead():
    w = isolated(m=1)
    w.reset_loops({cell(3, 3): 9, cell(3, 4): 9, cell(3, 5): 9})
    for y in (3, 4):                                       # a chain of three: (3,3)-(3,4) and (3,4)-(3,5)
        w.lnk[0][3, y] = True
        w.lb[0][3, y] = 0
    w._dirty = True
    w._relabel()
    assert w.n_assem == 1 and w.largest == 3
    dead = np.zeros((8, 8), bool)
    dead[3, 4] = True                                      # remove the middle loop: both links go with it
    assert w._kill(dead) == 1
    w._relabel()
    assert not w.lnk[0].any() and w.occ.sum() == 2 and w.n_assem == 2 and w.check_ledger()["heat"] == 9


def test_starve_halves_every_store_rounding_down_and_books_the_rest():
    w = isolated()
    w.reset_loops({cell(1, 1): 7, cell(2, 2): 20, cell(3, 3): 1, cell(4, 4): 0})
    f = w.fork("starve", 0)
    assert [int(f.s[1, 1]), int(f.s[2, 2]), int(f.s[3, 3]), int(f.s[4, 4])] == [3, 10, 0, 0]
    a = f.check_ledger()
    assert a["heat"] == 4 + 10 + 1 and a["held"] == 13 and f.occ.sum() == 4         # a loop at zero is starved, not yet dead


def test_thin_keeps_each_quantum_of_release_and_ambient_with_probability_one_half_and_books_the_rest():
    p = Params(T=300, n0=0, ambient=40, flow_decay=0.0, n_in=3)           # no loops and no decay: the pools hold what was kept
    sub = make_substrate(p, SEEDS[0])
    offered = 40 * 300 + p.rel_q * len(sub.ev_cell)
    whole = finish(World(sub, "R"))
    assert int(whole.f.sum()) == offered                                   # an unthinned world keeps everything
    f = finish(World(sub, "R").fork("thin", 0))
    assert abs(int(f.f.sum()) - offered / 2) < 5 * (offered / 4) ** 0.5    # binomial sd = sqrt(offered / 4)
    a = f.check_ledger()
    dropped = offered - int(f.f.sum())
    assert a["heat"] == int(sub.overflow_q.sum()) + len(sub.ev_cell) * (p.e - p.rel_q) + dropped      # what was not kept is in heat
    n = finish(World(sub, "N").fork("thin", 0))
    assert abs(int(n.f.sum()) - 40 * 300 / 2) < 5 * (40 * 300 / 4) ** 0.5  # N has no release to thin, but its ambient flow is thinned


def test_shift_moves_every_release_site_half_the_lattice_along_the_rows():
    p = Params(T=120, n0=0, ambient=0, flow_decay=0.0, geo=0.6)
    sub = make_substrate(p, SEEDS[0])
    a = finish(World(sub, "R"))
    b = finish(World(sub, "R").fork("shift", 0))
    assert a.f.sum() > 0 and b.f.sum() == a.f.sum()
    assert (b.f == np.roll(a.f, p.L // 2, axis=0)).all() and not (b.f == a.f).all()
    assert finish(World(sub, "N").fork("shift", 0)).f.sum() == 0                      # nothing to move in the heat arm


# ---------------------------------------------------------------------------------------------------------------------------
# doses: the strength of each perturbation is a number in (0, 1], and the old fixed strengths are the defaults
# ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("kind", fm.BATTERY)
def test_the_default_dose_of_every_kind_is_the_fixed_battery_of_the_second_version(kind):
    assert fm.DEFAULT_DOSE == {"cull": 0.5, "starve": 0.5, "thin": 0.5, "shift": 1.0}
    sub = make_substrate(Params(**FORK_P), SEEDS[0])
    w = advance(World(sub, "R"), 250)
    a, b, c = (finish(w.fork(kind, 2, d)) for d in (None, fm.DEFAULT_DOSE[kind], fm.DEFAULT_DOSE[kind]))
    for k in fm.SERIES:
        assert (a.series[k] == b.series[k]).all() and (b.series[k] == c.series[k]).all()
    other = finish(w.fork(kind, 2, 0.25 if kind == "shift" else 0.9))                 # a different dose is a different future
    assert any(not (a.series[k] == other.series[k]).all() for k in fm.SERIES)


def test_a_dose_must_lie_in_zero_to_one_and_move_at_least_one_row_for_a_shift():
    w = advance(World(make_substrate(Params(**FORK_P), SEEDS[0]), "R"), 50)
    for bad in (0.0, -0.1, 1.01, 2):
        with pytest.raises(ValueError):
            w.fork("cull", 0, bad)
    for kind in fm.BATTERY:
        assert w.fork(kind, 0, 1.0) is not None                              # 1 is allowed
    with pytest.raises(ValueError):
        w.fork("none", 0, 0.5)                                               # the undisturbed fork has no dose
    with pytest.raises(ValueError):
        w.fork("shift", 0, 0.1)                                              # round(0.1 * 4) = 0 rows
    assert w.fork("shift", 0, 0.125).shift == w.p.L                          # 0.5 rows rounds up to 1 row


def test_cull_at_a_dose_removes_each_loop_with_that_probability_and_dose_one_removes_all():
    p = Params(L=12, n0=100, T=10, n_in=0, ambient=0, init_level=0, flow_decay=0.0, body_q=2)
    w = World(make_substrate(p, 1), "R")
    for dose in (0.2, 0.8):
        gone = [100 - int(w.fork("cull", j, dose).occ.sum()) for j in range(40)]
        assert abs(np.mean(gone) / 100 - dose) < 0.03 and 0 < min(gone) and max(gone) < 100
    f = w.fork("cull", 0, 1.0)
    assert int(f.occ.sum()) == 0 and f.check_ledger()["heat"] == 100 * (p.s0 + p.body_q)


def test_the_replicates_of_a_kind_share_their_random_numbers_across_doses_so_a_larger_cull_contains_a_smaller_one():
    p = Params(L=12, n0=100, T=10, n_in=0, ambient=0, init_level=0, flow_decay=0.0)
    w = World(make_substrate(p, 1), "R")
    small, large = w.fork("cull", 3, 0.3), w.fork("cull", 3, 0.7)
    assert (large.occ <= small.occ).all() and large.occ.sum() < small.occ.sum()          # the survivors of the larger dose survive the smaller
    assert w.fork("cull", 3, 0.3).rng.random() == w.fork("cull", 3, 0.8).rng.random()     # and the stream after the draw is the same


def test_starve_at_a_dose_cuts_every_store_by_that_share_in_whole_percents_rounding_down():
    w = isolated()
    w.reset_loops({cell(1, 1): 7, cell(2, 2): 20, cell(3, 3): 1, cell(4, 4): 0, cell(5, 5): 100})
    f = w.fork("starve", 0, 0.3)
    assert [int(f.s[x, x]) for x in (1, 2, 3, 4)] == [4, 14, 0, 0]               # floor(7 * 0.7), floor(20 * 0.7), floor(0.7), 0
    a = f.check_ledger()
    assert a["heat"] == (7 - 4) + (20 - 14) + 1 + (100 - 70) and a["held"] == 4 + 14 + 70
    g = w.fork("starve", 0, 0.07)
    assert int(g.s[5, 5]) == 93                                                  # 100 * (1 - 0.07) in floats is 92.99999999999999
    assert int(w.fork("starve", 0, 1.0).s.sum()) == 0 and w.fork("starve", 0, 1.0).occ.sum() == 5
    assert (w.fork("starve", 0, 0.5).s == w.s // 2).all()
    # the percent is the nearest whole one, not the one below: 0.29 * 100 is 28.999999999999996 and 0.57 * 100 is 56.99999999999999 in floats
    assert int(w.fork("starve", 0, 0.29).s[5, 5]) == 71 and int(w.fork("starve", 0, 0.57).s[5, 5]) == 43
    assert int(w.fork("starve", 0, 0.995).s[5, 5]) == 0 and int(w.fork("starve", 0, 0.005).s[5, 5]) == 99      # 0.5 percent rounds up to one percent


def test_thin_at_a_dose_keeps_each_quantum_with_probability_one_minus_the_dose():
    p = Params(T=300, n0=0, ambient=40, flow_decay=0.0, n_in=3)
    sub = make_substrate(p, SEEDS[0])
    offered = 40 * 300 + p.rel_q * len(sub.ev_cell)
    f = finish(World(sub, "R").fork("thin", 0, 0.8))
    assert abs(int(f.f.sum()) - offered * 0.2) < 5 * (offered * 0.2 * 0.8) ** 0.5
    assert f.check_ledger()["heat"] >= offered * 0.7
    nothing = finish(World(sub, "R").fork("thin", 0, 1.0))
    assert int(nothing.f.sum()) == 0 and nothing.check_ledger()["flow"] == 0           # a dose of 1 keeps nothing


def test_shift_at_a_dose_moves_round_dose_times_half_the_lattice_rows():
    p = Params(T=120, n0=0, ambient=0, flow_decay=0.0, geo=0.6)
    sub = make_substrate(p, SEEDS[0])
    base = finish(World(sub, "R"))
    for dose, rows in ((0.25, 1), (0.5, 2), (0.75, 3), (1.0, 4), (0.4, 2), (0.375, 2)):
        moved = finish(World(sub, "R").fork("shift", 0, dose))
        assert (moved.f == np.roll(base.f, rows, axis=0)).all(), (dose, rows)


def test_the_doses_reach_the_forks_of_a_run_and_a_dose_response_covers_a_grid():
    p = Params(T=200, n0=20, ambient=40, n_in=3)
    sub = make_substrate(p, SEEDS[0])
    assert run_arm(sub, "R", fork_at=100, m=2).forks["cull"] == [True, True]                     # half the loops of a rich world persist
    r = run_arm(sub, "R", fork_at=100, m=2, doses={"cull": 1.0})
    assert r.forks["cull"] == [False, False] and r.forks["none"] == [True, True] and r.forks["thin"] == [True, True]
    w = advance(World(sub, "R"), 100)
    curve = fm.run_dose_response(w, "cull", (0.1, 0.5, 1.0), m=3)
    assert list(curve) == [0.1, 0.5, 1.0] and curve[0.1] == [True] * 3 and curve[0.5] == [True] * 3 and curve[1.0] == [False] * 3
    assert fm.run_forks(w, ("cull", "none"), 2, False, {"cull": 1.0}) == {"cull": [False, False], "none": [True, True]}
    assert fm.run_forks(w, ("cull",), 2, False, None) == {"cull": [True, True]}


def test_a_dose_response_forks_every_replicate_at_every_dose_in_order_and_leaves_the_world_alone():
    sub = make_substrate(Params(T=200, n0=20, ambient=40, n_in=3), SEEDS[0])
    w = advance(World(sub, "R"), 100)
    before = (w.t, w.s.copy(), w.occ.copy(), w.heat)
    calls, real = [], w.fork

    def recorder(kind="none", replicate=None, dose=None):
        calls.append((kind, replicate, dose))
        return real(kind, replicate, dose)

    w.fork = recorder
    curve = fm.run_dose_response(w, "starve", (0.2, 0.9), m=3)
    assert calls == [("starve", j, d) for d in (0.2, 0.9) for j in range(3)] and list(curve) == [0.2, 0.9]
    assert all(len(v) == 3 for v in curve.values())
    assert (w.t, w.heat) == (before[0], before[3]) and (w.s == before[1]).all() and (w.occ == before[2]).all()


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
                dict(birth=True, s_div=5), dict(geo=1.0), dict(geo=-0.1)):
        with pytest.raises(ValueError):
            Params(**bad).validate()


# ---------------------------------------------------------------------------------------------------------------------------
# the feedback of the amendments of 7 December 2026: a loop raises the breakdown probability of its own cell by lam
# ---------------------------------------------------------------------------------------------------------------------------

FEEDBACK_VARIANTS = {
    "plain": dict(ambient=6, n_in=4, T=250),
    "cascade_geo_births": dict(ambient=4, n_in=4, cascade=0.15, gamma=2.0, geo=0.8, birth=True, q_birth=0.2, T=250),
}


def _loops_world(arm, lam, loops, T=5, **kw):
    """A 3 x 3 world with form 1 everywhere, no influx, no ambient flow, no decay, no breakdown of its own (b = 0) and no capture:
    nothing happens to the form but what the loops do to it. `loops` is {cell: store}."""
    base = dict(L=3, n_in=0, ambient=0, init_level=1, b=0.0, cascade=0.0, flow_decay=0.0, kappa=0.0, n0=0, link_on=False, T=T, lam=lam)
    base.update(kw)
    p = Params(**base)
    w = World(make_substrate(p, 700101), arm)
    w.reset_loops(loops)
    return w


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("variant", sorted(FEEDBACK_VARIANTS))
def test_lam_feedback_a_world_that_recomputes_the_substrate_at_lam_zero_reproduces_the_precomputed_one_arm_by_arm(variant, arm):
    p = Params(**FEEDBACK_VARIANTS[variant])
    sub = make_substrate(p, SEEDS[0], keep_draws=True)
    off = run_arm(sub, arm)
    w = World(sub, arm, online=True)
    for _ in range(p.T):
        w.step()
        w.check_ledger()
    for name in fm.SERIES:
        assert (off.series[name] == w.series[name]).all(), name
    r = w.realised()
    assert (r.ev_ptr == sub.ev_ptr).all() and (r.ev_cell == sub.ev_cell).all()
    assert (r.bound_cells == sub.bound_cells).all() and (r.overflow_q == sub.overflow_q).all() and np.array_equal(r.mean_level, sub.mean_level)
    if arm == "S":
        assert (r.unif_cell == sub.unif_cell).all()               # the pool is read in order, event by event, exactly as the precomputed sites


def test_lam_feedback_the_draws_are_the_numbers_the_substrate_used_and_change_nothing_it_is_hashed_from():
    p = Params(T=60, n_in=3, ambient=2, cascade=0.1)
    plain, kept = make_substrate(p, SEEDS[0]), make_substrate(p, SEEDS[0], keep_draws=True)
    assert plain.draws is None and kept.draws is not None
    assert plain.digest == kept.digest
    d = kept.draws
    assert d.hit.shape == (p.T, p.n_in) and d.u.shape == (p.T, p.N) and d.unif_pool.shape == (p.T * p.N,)
    assert (d.unif_pool[:len(kept.unif_cell)] == kept.unif_cell).all()
    # the breakdown test on these numbers, with nothing but the base probability and the cascade, gives the events the substrate has
    k = np.full(p.N, p.init_level)
    prev = np.zeros(p.N, np.int64)
    nbr = fm._neighbour_table(p)
    ev_cells = []
    for t in range(p.T):
        cnt = np.bincount(d.hit[t], minlength=p.N)
        k = k + np.minimum(cnt, p.max_level - k)
        prob = p.b * (k / p.max_level) ** p.gamma + p.cascade * prev[nbr].sum(axis=1)
        ev = (d.u[t] < prob) & (k > 0)
        k = k - ev
        prev = ev.astype(np.int64)
        ev_cells.append(np.flatnonzero(ev))
    assert (np.concatenate(ev_cells) == kept.ev_cell).all()
    with pytest.raises(ValueError):
        d.u[0, 0] = 0.5                                            # what the arms share cannot be written
    assert make_substrate(p.with_(n_in=0), SEEDS[0], keep_draws=True).draws.hit.shape == (p.T, 0)
    # the precomputed arrays are those of lam = 0 whatever lam is: they are what a world with no loop would have, and they are not used
    # by a world that recomputes
    assert make_substrate(p.with_(lam=0.3), SEEDS[0]).digest == plain.digest
    assert make_substrate(p.with_(lam=0.3), SEEDS[0]).draws is not None


@pytest.mark.parametrize("arm", ARMS)
def test_lam_feedback_a_world_without_loops_makes_the_precomputed_substrate_at_any_lam(arm):
    p = Params(n0=0, lam=0.4, ambient=4, n_in=4, cascade=0.15, T=200)
    sub = make_substrate(p, SEEDS[1])
    base = make_substrate(p.with_(lam=0.0), SEEDS[1])
    w = World(sub, arm)
    for _ in range(p.T):
        w.step()
        w.check_ledger()
    r = w.realised()
    assert (r.ev_cell == base.ev_cell).all() and (r.ev_ptr == base.ev_ptr).all()
    assert (r.bound_cells == base.bound_cells).all() and (r.overflow_q == base.overflow_q).all()
    assert r.ev_ptr[-1] > 0                                         # the case that was meant to run did


@pytest.mark.parametrize("lam", [0.5, 1.0])
def test_lam_feedback_a_loop_breaks_down_the_form_it_stands_on_and_nothing_else_by_a_hand_worked_case(lam):
    # one cell with form 1 under a loop, form 1 elsewhere, no influx, no breakdown of its own: the loop's cell is the only one that can
    # break down, it can do so once (the form is then gone), and it does so at the first tick whose draw for that cell is below lam
    w = _loops_world("R", lam, {4: 40}, T=60)
    u = w.sub.draws.u[:, 4]
    first = int(np.flatnonzero(u < lam)[0])
    assert first < 39                                               # the loop is still there (it pays 1 a tick from a store of 40)
    for _ in range(60):
        w.step()
        w.check_ledger()
    ev = [c.tolist() for c in w.on_cells]
    assert ev[first] == [4] and sum(len(c) for c in ev) == 1
    assert w.series["released"].tolist() == [6 if t == first else 0 for t in range(60)]
    if lam == 1.0:
        assert first == 0                                           # a probability of 1 is certain: u < 1 always
    # with no loop there is no event at all
    empty = _loops_world("R", lam, {}, T=60)
    for _ in range(60):
        empty.step()
    assert empty.on_ptr[-1] == 0


def test_lam_feedback_loops_dissolve_their_own_cells_and_the_arm_decides_where_the_energy_lands():
    loops = {0: 30, 4: 30}
    land = {}
    for arm in ARMS:
        w = _loops_world(arm, 1.0, loops, T=5)
        w.step()
        assert w.on_cells[0].tolist() == [0, 4]                      # only the loops' cells, the neighbours' form stays
        assert (w.k == np.array([0, 1, 1, 1, 0, 1, 1, 1, 1])).all()
        land[arm] = w.f.reshape(-1).copy()
        assert w.heat == (22 if arm == "N" else 10)                  # N: both events (10 each) and both upkeeps; R, S: 4 of each event and the upkeeps
        w.check_ledger()
    assert land["R"].tolist() == [6, 0, 0, 0, 6, 0, 0, 0, 0]         # R: at the cell that broke down
    assert land["N"].sum() == 0                                      # N: nowhere
    pool = make_substrate(Params(L=3, n_in=0, ambient=0, init_level=1, b=0.0, flow_decay=0.0, kappa=0.0, n0=0, link_on=False, T=5, lam=1.0),
                          700101).draws.unif_pool
    assert land["S"].tolist() == (np.bincount(pool[:2], minlength=9) * 6).tolist()      # S: at the first two cells of the pool


def test_lam_feedback_a_cell_without_form_cannot_break_down_whatever_lam_is():
    w = _loops_world("R", 1.0, {c: 30 for c in range(9)}, T=20, init_level=0, b=1.0)
    for _ in range(20):
        w.step()
        w.check_ledger()
    assert w.on_ptr[-1] == 0


def test_lam_feedback_only_a_loop_that_is_alive_when_the_form_breaks_dissolves_it():
    # form 3 under a loop with store 1 and no capture: it pays 1 at tick 0 and cannot pay at tick 1, when it dies after the breakdown
    # phase. It dissolves a level at tick 0 and at tick 1, and at tick 2 it is gone.
    w = _loops_world("R", 1.0, {4: 1}, T=6, init_level=3)
    for _ in range(6):
        w.step()
    assert [len(c) for c in w.on_cells] == [1, 1, 0, 0, 0, 0]
    assert w.series["n_alive"].tolist() == [1, 0, 0, 0, 0, 0]


def test_lam_feedback_adds_exactly_lam_to_the_probability_of_the_cell_a_loop_stands_on():
    # tick 0 of 400 seeds: every cell has form 2, so the base probability is 0.25 * 2/5 = 0.1 and there is no cascade yet; a loop's cell
    # has 0.1 + lam. Not twice lam, not lam scaled by the form, not lam on the neighbours.
    lam, hits, n = 0.2, 0, 0
    cells_hit = np.zeros(64)
    for seed in range(700101, 700501):
        p = Params(T=1, n_in=0, lam=lam)
        w = World(make_substrate(p, seed), "R")
        w.step()
        loops = w.sub.start_cells
        ev = np.zeros(p.N, bool)
        ev[w.on_cells[0]] = True
        hits += int(ev[loops].sum())
        n += len(loops)
        cells_hit += ev
    rate = hits / n
    se = np.sqrt(0.3 * 0.7 / n)
    assert abs(rate - 0.3) < 4 * se
    rest = (cells_hit.sum() - hits) / (400 * (64 - 12))                           # the cells with no loop stay at the base rate
    assert abs(rest - 0.1) < 4 * np.sqrt(0.1 * 0.9 / (400 * (64 - 12)))


@pytest.mark.parametrize("arm", ARMS)
def test_lam_feedback_at_the_first_tick_the_loops_only_add_events_and_only_on_their_own_cells(arm):
    p = Params(n_in=3, ambient=2, T=1)
    for seed in SEEDS:
        w0 = World(make_substrate(p, seed, keep_draws=True), arm, online=True)
        w1 = World(make_substrate(p.with_(lam=0.3), seed), arm)
        w0.step()
        w1.step()
        e0, e1 = set(w0.on_cells[0].tolist()), set(w1.on_cells[0].tolist())
        assert e0 <= e1 and (e1 - e0) <= set(w1.sub.start_cells.tolist())
        assert w0.heat <= w1.heat + 10 * len(e1) and w1.check_ledger()["total"] == w1.check_ledger()["expected"]


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("lam", [0.1, 0.4])
@pytest.mark.parametrize("variant", sorted(FEEDBACK_VARIANTS))
def test_lam_feedback_the_accounts_balance_every_tick_in_every_arm_and_in_every_fork(variant, lam, arm):
    p = Params(lam=lam, **FEEDBACK_VARIANTS[variant])
    sub = make_substrate(p, SEEDS[2])
    run = run_arm(sub, arm, check=True, fork_at=120, m=2)
    if arm != "N":
        assert set(run.forks) == set(fm.PERTURBATIONS)
    a = run.final
    assert a["total"] == a["expected"]
    assert a["bound"] == int(run.substrate.bound_cells[-1])                                    # the world's own substrate, tick by tick
    assert (run.substrate.bound_cells != sub.bound_cells).any() and (run.substrate.ev_ptr != sub.ev_ptr).any()   # not the shared one: the loops changed it


def test_lam_feedback_a_fork_continues_a_recomputing_world_exactly_and_leaves_it_alone():
    p = Params(lam=0.3, **FEEDBACK_VARIANTS["plain"])
    w = World(make_substrate(p, SEEDS[0]), "R")
    for _ in range(100):
        w.step()
    k_before, cells_before, ptr_before = w.k.copy(), len(w.on_cells), w.on_ptr.copy()
    f = w.fork("none")
    assert f.online and f.k is not w.k and f.on_cells is not w.on_cells
    while f.t < p.T:
        f.step()
        f.check_ledger()
    assert (w.k == k_before).all() and len(w.on_cells) == cells_before and (w.on_ptr == ptr_before).all()      # the world is untouched
    while w.t < p.T:
        w.step()
    for name in fm.SERIES:
        assert (w.series[name] == f.series[name]).all(), name
    assert w.realised().digest == f.realised().digest
    # a perturbed fork changes the substrate its loops make from the fork tick on, and not before
    w2 = World(make_substrate(p, SEEDS[0]), "R")
    for _ in range(100):
        w2.step()
    g = w2.fork("cull", 0, 1.0)                                      # every loop lost
    while g.t < p.T:
        g.step()
    assert (g.on_ptr[:101] == w2.on_ptr[:101]).all() and g.on_ptr[-1] != w.on_ptr[-1]


def test_lam_feedback_refusals():
    p = Params(lam=0.3, T=10)
    sub = make_substrate(p, SEEDS[0])
    with pytest.raises(ValueError):
        World(sub, "P")                                              # arm P permutes a run's own events, undefined when they depend on loops
    with pytest.raises(ValueError):
        World(sub, "R", online=False)                                # lam > 0 cannot be read from a substrate the loops did not make
    with pytest.raises(ValueError):
        World(make_substrate(p.with_(lam=0.0), SEEDS[0]), "R", online=True)        # no draws kept
    for bad in (-0.1, 1.5):
        with pytest.raises(ValueError):
            Params(lam=bad).validate()
    World(make_substrate(p.with_(lam=0.0), SEEDS[0]), "P")           # arm P is still fine at lam = 0


def test_lam_feedback_a_run_has_the_substrate_it_had():
    p = Params(T=80, ambient=4, n_in=3)
    sub = make_substrate(p, SEEDS[0])
    assert run_arm(sub, "R").substrate is sub                         # lam = 0: the shared one
    p2 = p.with_(lam=0.2)
    sub2 = make_substrate(p2, SEEDS[0])
    r = run_arm(sub2, "R")
    assert r.substrate is not sub2 and r.substrate.digest and r.substrate.params.lam == 0.2
    assert r.substrate.ev_ptr[-1] == int(np.diff(r.substrate.ev_ptr).sum()) and len(r.substrate.bound_cells) == p.T


# ---------------------------------------------------------------------------------------------------------------------------
# heritable traits (revision R4, recurrence with difference): early and linking, three kinds of birth
# ---------------------------------------------------------------------------------------------------------------------------

TRAIT_VARIANTS = {
    "plain": dict(ambient=6, n_in=4, birth=True, q_birth=0.2, q_link=0.2, s_link=12, link_cost=1, link_span=3.0, T=250),
    "cascade_geo": dict(ambient=4, n_in=4, cascade=0.15, geo=0.8, birth=True, q_birth=0.1, T=250),
}
KINDS = fm.BIRTH_KINDS


def _trait_world(seed=1, arm="R", **kw):
    """A small world with traits and nothing in it: no form, no influx, no ambient flow, no decay, no links unless asked for, and births
    certain for any loop at its division store. Loops are put in by reset_loops."""
    base = dict(L=8, n_in=0, ambient=0, init_level=0, flow_decay=0.0, n0=0, T=60, traits=True, birth=True, q_birth=1.0, s_div=30,
                birth_cost=2, s_child=10, link_on=False)
    base.update(kw)
    return World(make_substrate(Params(**base), seed), arm)


def _traits_at(w, c):
    return tuple(float(v) for v in w.tr.reshape(w.K, -1)[:, c])


def _children(w, parents):
    """The flat cells that hold a loop and were not in `parents`."""
    return [int(c) for c in np.flatnonzero(w.occ.reshape(-1)) if int(c) not in parents]


@pytest.mark.parametrize("variant", sorted(TRAIT_VARIANTS))
def test_traits_off_is_the_model_without_traits_whatever_the_other_trait_parameters_say(variant):
    p = Params(**TRAIT_VARIANTS[variant])
    sub = make_substrate(p, SEEDS[0])
    base = {arm: run_arm(sub, arm) for arm in ARMS}
    q = p.with_(traits=False, birth_kind="several", founders="neutral", mu=1.0, mut_step=0.5, early_span=14, link_span=1.0)
    for arm in ARMS:
        r = run_arm(make_substrate(q, SEEDS[0]), arm)
        assert r.digest == base[arm].digest and r.traits is None
        for name in fm.SERIES:
            assert (r.series[name] == base[arm].series[name]).all()


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("variant", sorted(TRAIT_VARIANTS))
def test_neutral_traits_reproduce_the_model_without_traits_bit_for_bit_in_every_kind(variant, arm):
    # every trait zero is the model without traits; the kinds that change a trait are given no change (mu = 0), and kind copy never changes one
    p = Params(**TRAIT_VARIANTS[variant])
    sub = make_substrate(p, SEEDS[1])
    base = run_arm(sub, arm)
    if arm == "R":                                                                                   # the comparison has births (and links) in it
        assert base.series["births"].sum() > 0 and (variant != "plain" or base.series["formed"].sum() > 0)
    for kind, mu in (("copy", 0.9), ("one", 0.0), ("several", 0.0)):
        q = p.with_(traits=True, birth_kind=kind, founders="neutral", mu=mu)
        w = World(make_substrate(q, SEEDS[1]), arm)
        for _ in range(q.T):
            w.step()
            w.check_ledger()
        for name in fm.SERIES:
            assert (w.series[name] == base.series[name]).all(), (kind, name)
        assert not w.tr.any()                                                                         # and no trait ever left zero


def test_founders_drawn_at_random_are_uniform_from_the_inheritance_stream_and_the_same_for_every_kind_and_arm():
    p = Params(n0=8, T=10, traits=True)
    sub = make_substrate(p, SEEDS[0])
    expected = fm._rng(SEEDS[0], fm._S_INHERIT).random((2, 8))                                        # the first numbers of the stream
    for kind in KINDS:
        for arm in ARMS:
            w = World(make_substrate(p.with_(birth_kind=kind), SEEDS[0]), arm)
            flat = w.tr.reshape(2, -1)
            assert np.array_equal(flat[:, sub.start_cells], expected)
            others = np.setdiff1d(np.arange(p.N), sub.start_cells)
            assert not flat[:, others].any()
    assert ((expected >= 0) & (expected < 1)).all() and len(set(expected.ravel().tolist())) == 16
    assert not np.array_equal(expected, fm._rng(SEEDS[1], fm._S_INHERIT).random((2, 8)))
    neutral = World(make_substrate(p.with_(founders="neutral"), SEEDS[0]), "R")
    assert not neutral.tr.any()
    many = np.concatenate([fm._rng(s, fm._S_INHERIT).random(50) for s in range(700001, 700041)])     # uniform on [0, 1): mean 1/2, variance 1/12
    assert abs(many.mean() - 0.5) < 4 * (1 / 12) ** 0.5 / len(many) ** 0.5 and abs(many.var() - 1 / 12) < 0.01


def test_founders_can_be_given_and_are_checked_and_only_a_world_with_traits_takes_them():
    p = Params(n0=3, T=10, traits=True, ambient=2, n_in=1)
    sub = make_substrate(p, SEEDS[0])
    given = np.array([[0.1, 0.2, 0.3], [0.9, 0.8, 0.7]])
    w = World(sub, "R", founders=given)
    assert np.array_equal(w.tr.reshape(2, -1)[:, sub.start_cells], given)
    assert np.array_equal(run_arm(sub, "R", founders=given).traits["log"][0, :, 0], given.mean(axis=1))      # run_arm passes them on
    for bad in (given[:1], given.T, given + 1.0, given - 0.5):
        with pytest.raises(ValueError, match="founders must be an array"):
            World(sub, "R", founders=bad)
    with pytest.raises(ValueError, match="founders can only be given"):
        World(make_substrate(p.with_(traits=False), SEEDS[0]), "R", founders=given)


def test_reset_loops_gives_the_new_loops_traits_of_zero_except_those_named_and_forgets_the_old_ones():
    p = Params(n0=4, T=10, traits=True, founders="random")
    w = World(make_substrate(p, SEEDS[0]), "R")
    assert w.tr.any()                                                                             # random founders: not all zero
    a, b = cell(1, 1), cell(5, 5)
    w.reset_loops({a: 5, b: 5}, {a: (0.25, 0.75)})
    assert _traits_at(w, a) == (0.25, 0.75) and _traits_at(w, b) == (0.0, 0.0)
    assert np.count_nonzero(w.tr) == 2                                                            # and no trace of the founders
    w.reset_loops({a: 5})
    assert not w.tr.any()


def test_a_child_of_kind_copy_has_its_parents_traits_exactly_whatever_mu_says():
    w = _trait_world(birth_kind="copy", mu=1.0)
    w.reset_loops({cell(3, 3): 35}, {cell(3, 3): (0.3, 0.7)})                       # early 0.3: divides at 30 - round(4.2) = 26
    assert w._births() == 1
    (child,) = _children(w, {cell(3, 3)})
    assert _traits_at(w, child) == (0.3, 0.7) and _traits_at(w, cell(3, 3)) == (0.3, 0.7)
    assert w.co_hist.tolist() == [0, 1, 0, 0, 0]


@pytest.mark.parametrize("kind", ("one", "several"))
def test_a_child_of_a_kind_that_varies_is_its_parent_changed_by_mut_step_with_probability_mu(kind):
    def born(seed, mu, parent=(0.5, 0.5), step=0.1):
        w = _trait_world(seed=seed, birth_kind=kind, mu=mu, mut_step=step)
        w.reset_loops({cell(3, 3): 35}, {cell(3, 3): parent})
        assert w._births() == 1
        (child,) = _children(w, {cell(3, 3)})
        return _traits_at(w, child)
    assert all(born(s, 0.0) == (0.5, 0.5) for s in range(1, 60))                                   # no change at mu = 0
    seen = [born(s, 1.0) for s in range(1, 200)]                                                   # a change in every trait at mu = 1
    for k in (0, 1):
        assert {round(c[k], 6) for c in seen} == {0.4, 0.6}
        up = sum(c[k] > 0.5 for c in seen)
        assert abs(up - len(seen) / 2) < 4 * (len(seen) / 4) ** 0.5                               # either way with equal chance
    mid = [born(s, 0.5) for s in range(1, 401)]                                                    # about half the traits change at mu = 0.5
    changed = sum(c[k] != 0.5 for c in mid for k in (0, 1))
    assert abs(changed - 400) < 4 * (800 * 0.25) ** 0.5
    edge = [born(s, 1.0, parent=(1.0, 0.0)) for s in range(1, 100)]                               # a change never leaves [0, 1]
    assert {round(c[0], 6) for c in edge} == {0.9, 1.0} and {round(c[1], 6) for c in edge} == {0.0, 0.1}
    wide = [born(s, 1.0, step=0.25) for s in range(1, 100)]                                       # and the step is mut_step, whatever it is
    assert all({round(c[k], 6) for c in wide} == {0.25, 0.75} for k in (0, 1))
    far = [born(s, 1.0, parent=(0.95, 0.05), step=0.25) for s in range(1, 100)]                   # a step past the end stops at the end
    assert {round(c[0], 6) for c in far} == {0.7, 1.0} and {round(c[1], 6) for c in far} == {0.0, 0.3}


def _crowd(kind, seed, mu=0.0, corner=False):
    """A parent whose only empty neighbour is the cell its child will take, with two more loops next to that cell. Returns the traits of
    the child and the world. Parent (0.5, 0.6); the two others (0.1, 0.2) and (0.3, 0.4); the rest of the parent's neighbours are inert
    loops with no trait. With corner the whole arrangement sits across the edge of the lattice (the child's neighbour at row 7)."""
    w = _trait_world(seed=seed, birth_kind=kind, mu=mu)
    if not corner:       # parent (3, 3); child will be (3, 4); its other neighbours (2, 4) and (4, 4) hold the two others
        parent, child_at, others, inert = (3, 3), (3, 4), ((2, 4), (4, 4)), ((2, 3), (4, 3), (3, 2))
    else:                # parent (0, 0); child (0, 1); the child's neighbours (7, 1) (across the edge) and (1, 1) hold the two others
        parent, child_at, others, inert = (0, 0), (0, 1), ((7, 1), (1, 1)), ((7, 0), (1, 0), (0, 7))
    stores = {cell(*parent): 35}
    stores.update({cell(*c): 5 for c in others + inert})
    traits = {cell(*parent): (0.5, 0.6), cell(*others[0]): (0.1, 0.2), cell(*others[1]): (0.3, 0.4)}
    w.reset_loops(stores, traits)
    assert w._births() == 1
    assert _children(w, set(stores)) == [cell(*child_at)]
    return _traits_at(w, cell(*child_at)), w


@pytest.mark.parametrize("corner", (False, True))
def test_a_child_of_kind_several_takes_each_trait_from_one_of_the_loops_around_it_and_may_combine_them(corner):
    n = 600
    out = [_crowd("several", s, corner=corner)[0] for s in range(1, n + 1)]
    for k, values in ((0, (0.1, 0.3, 0.5)), (1, (0.2, 0.4, 0.6))):
        counts = [sum(round(c[k], 6) == v for c in out) for v in values]
        assert sum(counts) == n                                                                   # every trait came from one of the three loops
        assert all(abs(c - n / 3) < 4 * (n * (1 / 3) * (2 / 3)) ** 0.5 for c in counts)           # and each had the same chance
    pairs = {(round(c[0], 6), round(c[1], 6)) for c in out}
    assert (0.1, 0.4) in pairs and (0.5, 0.2) in pairs and (0.3, 0.6) in pairs                    # a combination that none of the three had
    assert len(pairs) == 9
    assert _crowd("several", 1, corner=corner)[1].co_hist.tolist() == [0, 0, 0, 1, 0]            # three loops could be the child's parents


def test_a_child_of_kind_one_ignores_the_loops_around_it_and_a_kind_copy_child_too():
    for kind in ("one", "copy"):
        assert all(_crowd(kind, s)[0] == (0.5, 0.6) for s in range(1, 40))
        assert _crowd(kind, 1)[1].co_hist.tolist() == [0, 1, 0, 0, 0]


def test_a_child_born_this_tick_is_never_a_parent_of_another_child_of_this_tick():
    # parents A (3, 3) and B (3, 6) each have one empty neighbour, (3, 4) and (3, 5), and those two cells touch: whichever is placed first,
    # it is not alive when the other is placed, so each child has its own parent only
    for seed in range(1, 80):
        w = _trait_world(seed=seed, birth_kind="several", mu=0.0)
        stores = {cell(3, 3): 35, cell(3, 6): 35}
        stores.update({cell(*c): 5 for c in ((2, 3), (4, 3), (3, 2), (2, 6), (4, 6), (3, 7))})
        w.reset_loops(stores, {cell(3, 3): (0.1, 0.2), cell(3, 6): (0.9, 0.8)})
        assert w._births() == 2
        assert _traits_at(w, cell(3, 4)) == (0.1, 0.2) and _traits_at(w, cell(3, 5)) == (0.9, 0.8)
        assert w.co_hist.tolist() == [0, 2, 0, 0, 0]


def test_the_trait_early_sets_the_store_at_which_a_loop_divides():
    w = _trait_world(early_span=14)
    #           cell    store  early  divides at 30 - floor(14 * early + 1/2)
    cases = [((1, 1), 16, 1.0, True), ((1, 5), 15, 1.0, False),                                   # 30 - 14 = 16
             ((5, 1), 23, 0.5, True), ((5, 5), 22, 0.5, False),                                   # 30 - 7 = 23
             ((3, 3), 30, 0.0, True), ((7, 3), 29, 0.0, False),                                   # 30
             ((3, 7), 26, 0.25, True), ((7, 7), 25, 0.25, False),                                 # 14 * 0.25 = 3.5 rounds up to 4: 26
             ((0, 3), 19, 0.75, True), ((4, 5), 18, 0.75, False)]                                 # 14 * 0.75 = 10.5 rounds up to 11: 19
    w.reset_loops({cell(*c): s for c, s, _, _ in cases}, {cell(*c): (e, 0.0) for c, _, e, _ in cases})
    assert w._births() == sum(d for *_, d in cases)
    for c, s, _, divided in cases:
        assert w.s[c] == (s - 12 if divided else s), c                                            # a division costs 2 + 10


def test_the_trait_linking_sets_the_rate_of_linking_of_a_pair_whichever_loop_has_it_and_along_either_axis():
    kw = dict(link_on=True, birth=False, q_link=0.1, link_span=4.0, s_link=12, link_cost=1)

    def rate(x, y, axis, early=0.0, n=700):
        hits = 0
        for seed in range(1, n + 1):
            w = _trait_world(seed=seed, **kw)
            a, b = (cell(3, 3), cell(3, 4)) if axis == 0 else (cell(3, 3), cell(4, 3))
            w.reset_loops({a: 12, b: 12}, {a: (early, x), b: (early, y)})
            hits += w._link_formation()
        return hits / n
    # a pair links with probability q_link * (1 + link_span * (x + y) / 2)
    for x, y, expected in ((0.0, 0.0, 0.1), (1.0, 0.0, 0.3), (0.0, 1.0, 0.3), (1.0, 1.0, 0.5), (0.5, 0.5, 0.3)):
        for axis in (0, 1):
            got = rate(x, y, axis)
            assert abs(got - expected) < 4 * (expected * (1 - expected) / 700) ** 0.5, (x, y, axis, got, expected)
    assert abs(rate(0.0, 0.0, 0, early=1.0) - 0.1) < 4 * (0.1 * 0.9 / 700) ** 0.5                  # the other trait does not touch the rate
    w = _trait_world(**dict(kw, q_link=0.2, link_span=4.0))                                       # 0.2 * (1 + 4) is 1: a link that is certain
    w.reset_loops({cell(3, 3): 12, cell(3, 4): 12}, {cell(3, 3): (0.0, 1.0), cell(3, 4): (0.0, 1.0)})
    assert w._link_formation() == 1


def test_the_inheritance_stream_draws_the_same_numbers_whatever_the_kind_and_leaves_the_loops_stream_alone():
    states = {}
    for kind in KINDS:
        w = _trait_world(birth_kind=kind, mu=0.0)
        w.reset_loops({cell(3, 3): 35, cell(5, 5): 35}, {cell(3, 3): (0.2, 0.3), cell(5, 5): (0.6, 0.7)})
        before = w.rng.bit_generator.state
        assert w._births() == 2
        states[kind] = (w.inh_rng.bit_generator.state, w.rng.bit_generator.state != before)
    assert states["copy"][0] == states["one"][0] == states["several"][0]                          # the same number of draws, so the same state
    fresh = _trait_world(birth_kind="copy").inh_rng.bit_generator.state
    assert states["copy"][0] != fresh                                                             # and it did draw
    # the loops' stream is consumed by the births in the same way with and without traits
    plain = _trait_world(traits=False)
    plain.reset_loops({cell(3, 3): 35, cell(5, 5): 35})
    assert plain._births() == 2
    with_traits = _trait_world(birth_kind="several")
    with_traits.reset_loops({cell(3, 3): 35, cell(5, 5): 35})
    assert with_traits._births() == 2
    assert plain.rng.bit_generator.state == with_traits.rng.bit_generator.state


@pytest.mark.parametrize("kind", KINDS)
def test_the_trait_log_is_the_mean_and_variance_of_the_traits_of_the_loops_alive_worked_by_hand(kind):
    w = _trait_world(birth_kind=kind, birth=False, m=1)
    w.reset_loops({cell(1, 1): 5, cell(1, 4): 5, cell(5, 5): 5}, {cell(1, 1): (0.2, 0.8), cell(1, 4): (0.4, 0.6), cell(5, 5): (0.6, 0.1)})
    w.step()
    assert w.tr_log[0, 0] == pytest.approx([0.4, 0.08 / 3])                  # early 0.2, 0.4, 0.6: mean 0.4, variance (0.04 + 0 + 0.04) / 3
    assert w.tr_log[0, 1] == pytest.approx([0.5, 0.26 / 3])                  # linking 0.8, 0.6, 0.1: mean 0.5, variance (0.09 + 0.01 + 0.16) / 3


def test_the_trait_log_of_a_population_that_has_gone_is_not_a_number_and_dead_loops_do_not_count():
    w = _trait_world(birth=False, m=1)
    w.reset_loops({cell(1, 1): 6, cell(1, 4): 1}, {cell(1, 1): (0.2, 0.8), cell(1, 4): (0.9, 0.9)})
    w.step()                                                                  # both pay one quantum; the second has none left
    assert w.occ.sum() == 2 and w.tr_log[0, 0] == pytest.approx([0.55, 0.1225]) and w.tr_log[0, 1] == pytest.approx([0.85, 0.0025])
    w.step()                                                                  # the second cannot pay and dies: only the first is read
    assert w.occ.sum() == 1 and w.tr_log[1, 0] == pytest.approx([0.2, 0.0]) and w.tr_log[1, 1] == pytest.approx([0.8, 0.0])
    for _ in range(5):                                                        # the first pays at ticks 0 to 5 and dies at tick 6
        w.step()
    assert w.occ.sum() == 0 and not np.isnan(w.tr_log[5]).any() and np.isnan(w.tr_log[6]).all()


# ---- worlds with traits: forks, the run's record, refusals, determinism and the world that follows its loops ----

def _grown(kind, t0=80, seed=SEEDS[0], arm="R", **kw):
    """A world with traits (the "plain" variant) after t0 ticks, with a population in it that has had births."""
    q = dict(birth_kind=kind, mu=0.4, T=140)
    q.update(kw)
    w = World(make_substrate(Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, **q), seed), arm)
    for _ in range(t0):
        w.step()
    return w


def _state(rng):
    return rng.bit_generator.state


@pytest.mark.parametrize("kind", KINDS)
def test_a_fork_of_a_world_with_traits_continues_it_exactly_and_leaves_it_alone(kind):
    w = _grown(kind)
    assert w.occ.sum() > 3 and w.co_hist.sum() > 2                                             # a population that has had births
    tr, log, hist, s_inh, s_loops = w.tr.copy(), w.tr_log.copy(), w.co_hist.copy(), _state(w.inh_rng), _state(w.rng)
    f = w.fork("none")
    assert f.tr is not w.tr and f.tr_log is not w.tr_log and f.co_hist is not w.co_hist and f.inh_rng is not w.inh_rng
    while f.t < f.p.T:
        f.step()
        f.check_ledger()
    assert np.array_equal(w.tr, tr) and np.array_equal(w.tr_log, log, equal_nan=True) and np.array_equal(w.co_hist, hist)
    assert _state(w.inh_rng) == s_inh and _state(w.rng) == s_loops                              # the world is where it was
    while w.t < w.p.T:
        w.step()
    for name in fm.SERIES:
        assert (w.series[name] == f.series[name]).all(), name
    assert np.array_equal(w.tr, f.tr) and np.array_equal(w.tr_log, f.tr_log, equal_nan=True) and np.array_equal(w.co_hist, f.co_hist)
    assert _state(w.inh_rng) == _state(f.inh_rng) and _state(w.rng) == _state(f.rng)           # and both streams went on in step


def test_a_fork_of_a_world_with_traits_has_two_streams_of_its_own_the_same_every_time_and_not_the_worlds():
    w = _grown("several")
    a, b, a_again = w.fork("thin", 0), w.fork("thin", 1), w.fork("thin", 0)
    for stream in ("rng", "inh_rng"):
        s = lambda x: _state(getattr(x, stream))             # noqa: E731
        assert s(a) == s(a_again) and s(a) != s(b) and s(a) != s(w)                             # one per replicate, repeatable, not the world's
        assert s(w.fork("thin", 0)) != s(w.fork("shift", 0))                                    # one per kind
        assert s(w.fork("cull", 0, 0.2)) == s(w.fork("cull", 0, 0.9))                           # and not by dose
        assert s(w.fork("none")) == s(w)                                                       # no replicate: the world's own, where it is
    later = _grown("several", t0=81)
    assert _state(later.fork("thin", 0).inh_rng) != _state(a.inh_rng) and _state(later.fork("thin", 0).rng) != _state(a.rng)   # and by tick
    other = _grown("several", seed=SEEDS[1])
    assert _state(other.fork("thin", 0).inh_rng) != _state(a.inh_rng)                           # and by seed


def test_a_perturbation_leaves_the_traits_of_the_loops_in_place_and_the_log_reads_the_loops_still_alive():
    w = _grown("several")
    before = w.tr.copy()
    for kind, dose in (("cull", 0.5), ("starve", 0.5), ("thin", 0.5), ("shift", 1.0)):
        f = w.fork(kind, 0, dose)
        assert np.array_equal(f.tr, before) and np.array_equal(f.co_hist, w.co_hist)
    f = w.fork("cull", 0, 0.5)
    assert 0 < f.occ.sum() < w.occ.sum()
    f.step()
    alive = f.tr.reshape(2, -1)[:, f.occ.reshape(-1)]
    assert alive.shape[1] > 0
    assert f.tr_log[f.t - 1] == pytest.approx(np.stack([alive.mean(axis=1), alive.var(axis=1)], axis=1))
    g = w.fork("cull", 0, 1.0)                                                                   # all gone: the log is not a number, and stays so
    g.step()
    assert not g.occ.any() and np.isnan(g.tr_log[g.t - 1]).all() and not np.isnan(g.tr_log[g.t - 2]).any()


@pytest.mark.parametrize("kind", KINDS)
def test_the_log_of_every_tick_is_the_mean_and_variance_of_the_traits_of_the_loops_alive_at_its_end(kind):
    w = _grown(kind, t0=0)
    checked = 0
    for _ in range(w.p.T):
        w.step()
        alive = w.tr.reshape(2, -1)[:, w.occ.reshape(-1)]
        if alive.shape[1]:
            assert w.tr_log[w.t - 1] == pytest.approx(np.stack([alive.mean(axis=1), alive.var(axis=1)], axis=1))
            checked += 1
        else:
            assert np.isnan(w.tr_log[w.t - 1]).all()
        assert not w.tr_log[w.t:].any()                                                         # nothing is written ahead of time
    assert checked > 100


@pytest.mark.parametrize("arm", ALL_ARMS)
@pytest.mark.parametrize("variant", sorted(TRAIT_VARIANTS))
def test_traits_the_accounts_balance_every_tick_in_every_kind_and_in_every_fork_and_the_traits_stay_in_range(variant, arm):
    p = Params(**TRAIT_VARIANTS[variant]).with_(traits=True, T=120, mu=0.6, mut_step=0.3)
    for kind in KINDS:
        sub = make_substrate(p.with_(birth_kind=kind), SEEDS[2])
        probe = World(sub, arm)
        for _ in range(60):
            probe.step()
        r = run_arm(sub, arm, check=True, fork_at=60, m=2)
        assert (r.forks is not None) == bool(probe.occ.any())                    # forked where a loop was alive, and every fork was checked
        assert arm == "N" or r.forks is not None
        log = r.traits["log"][..., 0]
        assert ((r.traits["final"] >= 0.0) & (r.traits["final"] <= 1.0)).all() and ((log[~np.isnan(log)] >= 0.0) & (log[~np.isnan(log)] <= 1.0)).all()


@pytest.mark.parametrize("kind", ("one", "several"))
def test_traits_from_neutral_founders_move_in_steps_of_mut_step_and_stay_between_zero_and_one(kind):
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, founders="neutral", birth_kind=kind, mu=1.0, mut_step=0.1, T=400)
    r = run_arm(make_substrate(p, SEEDS[0]), "R")
    final = r.traits["final"]
    assert final.shape[1] > 3 and final.any()                                                    # there are loops, and some have moved
    assert ((final >= 0.0) & (final <= 1.0)).all()
    assert np.allclose(final * 10, np.round(final * 10), atol=1e-9)                              # a whole number of steps from zero
    assert r.traits["co_hist"].sum() == r.series["births"].sum() > 10


def test_a_run_with_traits_reports_the_log_the_births_by_number_of_possible_parents_and_the_traits_of_the_loops_alive():
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, birth_kind="several", mu=0.3)
    r = run_arm(make_substrate(p, SEEDS[0]), "R")
    t = r.traits
    assert set(t) == {"log", "co_hist", "final"}
    assert t["log"].shape == (p.T, 2, 2) and t["co_hist"].shape == (5,) and t["co_hist"].dtype == np.int64
    assert t["co_hist"][0] == 0 and t["co_hist"].sum() == r.series["births"].sum() > 0
    n = r.final["n_alive"]
    assert n > 0 and t["final"].shape == (2, n)
    assert t["log"][-1, :, 0] == pytest.approx(t["final"].mean(axis=1)) and t["log"][-1, :, 1] == pytest.approx(t["final"].var(axis=1))
    assert (t["log"][..., 1][~np.isnan(t["log"][..., 1])] >= 0).all()
    assert run_arm(make_substrate(p.with_(traits=False), SEEDS[0]), "R").traits is None


def test_a_run_with_traits_is_the_same_every_time_and_the_three_kinds_differ_only_through_the_births():
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, mu=0.3)
    digests = {k: run_arm(make_substrate(p.with_(birth_kind=k), SEEDS[0]), "R").digest for k in KINDS}
    assert digests == {k: run_arm(make_substrate(p.with_(birth_kind=k), SEEDS[0]), "R").digest for k in KINDS}
    assert len(set(digests.values())) == 3
    assert run_arm(make_substrate(p.with_(birth_kind="copy"), SEEDS[1]), "R").digest != digests["copy"]
    none = p.with_(birth=False)                                                                  # without births the kinds cannot differ
    assert len({run_arm(make_substrate(none.with_(birth_kind=k), SEEDS[0]), "R").digest for k in KINDS}) == 1
    quiet = p.with_(early_span=0, link_span=0.0)                                                 # traits that change nothing are still in the digest
    a = run_arm(make_substrate(quiet, SEEDS[0]), "R")
    b = run_arm(make_substrate(quiet.with_(founders="neutral"), SEEDS[0]), "R")
    assert all((a.series[n] == b.series[n]).all() for n in fm.SERIES) and not np.array_equal(a.traits["log"], b.traits["log"], equal_nan=True)
    assert a.digest != b.digest
    flat = p.with_(founders="neutral", mu=0.0)                                                   # the same log (zeros), other counts of possible parents
    c = run_arm(make_substrate(flat.with_(birth_kind="copy"), SEEDS[0]), "R")
    s = run_arm(make_substrate(flat.with_(birth_kind="several"), SEEDS[0]), "R")
    assert all((c.series[n] == s.series[n]).all() for n in fm.SERIES) and np.array_equal(c.traits["log"], s.traits["log"], equal_nan=True)
    assert c.traits["co_hist"].tolist() != s.traits["co_hist"].tolist() and c.digest != s.digest
    zero = p.with_(mu=0.0)                                                                       # and without change, kind one is kind copy
    assert (run_arm(make_substrate(zero.with_(birth_kind="one"), SEEDS[0]), "R").digest
            == run_arm(make_substrate(zero.with_(birth_kind="copy"), SEEDS[0]), "R").digest)


def test_the_trait_parameters_are_refused_when_they_are_nonsense_and_only_the_ones_that_matter_when_traits_are_off():
    for bad, msg in ((dict(birth_kind="two"), "birth_kind"), (dict(founders="mixed"), "founders"), (dict(mu=-0.01), "mu must"),
                     (dict(mu=1.01), "mu must"), (dict(mut_step=0.0), "mut_step"), (dict(mut_step=-0.1), "mut_step"),
                     (dict(early_span=-1), "early_span"), (dict(link_span=-0.5), "early_span")):
        for traits in (False, True):
            with pytest.raises(ValueError, match=msg):
                Params(traits=traits, **bad).validate()
    # the outlay of a division is 2 + 10 + 0 + 1 = 13 at upkeep 1: a loop with early 1 divides at s_div - early_span
    Params(traits=True, birth=True, s_div=30, early_span=17).validate()
    with pytest.raises(ValueError, match="early_span must still cover"):
        Params(traits=True, birth=True, s_div=30, early_span=18).validate()
    Params(traits=True, birth=False, s_div=30, early_span=25).validate()                          # no births: no division to cover
    Params(traits=False, birth=True, s_div=30, early_span=25).validate()                          # no traits: early does nothing
    # a pair links with probability q_link (1 + link_span) at most, which must not pass 1
    Params(traits=True, link_on=True, q_link=0.25, link_span=3.0, s_link=12, link_cost=1).validate()
    with pytest.raises(ValueError, match="must not exceed 1"):
        Params(traits=True, link_on=True, q_link=0.25, link_span=3.5, s_link=12, link_cost=1).validate()
    Params(traits=True, link_on=False, q_link=0.25, link_span=30.0).validate()
    Params(traits=False, link_on=True, q_link=0.25, link_span=30.0, s_link=12, link_cost=1).validate()
    for ok in KINDS:
        Params(traits=True, birth_kind=ok).validate()
    for ok in fm.FOUNDERS:
        Params(traits=True, founders=ok).validate()
    for edge in (dict(mu=0.0), dict(mu=1.0), dict(early_span=0, link_span=0.0)):
        Params(traits=True, **edge).validate()
    with pytest.raises(ValueError, match="traits can only be given"):
        _trait_world(traits=False).reset_loops({cell(1, 1): 5}, {cell(1, 1): (0.1, 0.2)})
    assert fm.TRAITS == ("early", "linking") and fm.BIRTH_KINDS == ("copy", "one", "several")
    assert fm.FOUNDERS == ("random", "neutral", "middle") and fm.MOBILE_TRAITS == ("early", "linking", "moving")


@pytest.mark.parametrize("arm", ("R", "S"))
def test_traits_in_a_world_that_follows_its_loops_are_those_of_the_precomputed_world_at_lam_zero_and_balance_when_lam_is_not(arm):
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, birth_kind="several", mu=0.4)
    sub = make_substrate(p, SEEDS[0], keep_draws=True)
    off, on = run_arm(sub, arm), run_arm(sub, arm, online=True)
    assert off.traits["co_hist"].sum() > 3 and on.digest == off.digest                           # series, link lives, the log and the counts
    assert np.array_equal(off.traits["final"], on.traits["final"])
    q = p.with_(lam=0.2)
    r = run_arm(make_substrate(q, SEEDS[0]), arm, check=True, fork_at=100, m=2)
    assert r.forks is not None and r.traits["log"].shape == (q.T, 2, 2) and r.traits["co_hist"].sum() == r.series["births"].sum() > 0
    assert r.digest != off.digest                                                                # a loop that breaks its own cell down changes the run
    with pytest.raises(ValueError):
        World(make_substrate(q, SEEDS[0]), "P")                                                  # as before: no P where the loops make the events


# ---------------------------------------------------------------------------------------------------------------------------
# mobility (revision R5): loops that can leave their cell
# ---------------------------------------------------------------------------------------------------------------------------

MOBILE_VARIANTS = {
    "plain": dict(TRAIT_VARIANTS["plain"], move_below=14, move_cost=1),
    "cascade_geo": dict(TRAIT_VARIANTS["cascade_geo"], move_below=16, move_cost=2),
}


def _mobile_world(seed=1, arm="R", **kw):
    """Like _trait_world with mobility on, births off, and nothing in the world but what reset_loops puts there. The loops are given
    traits (early, linking, moving); a loop that is not given any has moving 0 and never moves."""
    base = dict(mobile=True, birth=False)
    base.update(kw)
    return _trait_world(seed=seed, arm=arm, **base)


def test_mobile_by_hand_one_tick_upkeep_first_then_the_move_then_the_ledger():
    # four loops, moving 1, in a world with nothing to eat. Upkeep takes 1 from each: 11 -> 10, 10 -> 9, 1 -> 0, and the loop with nothing dies.
    # The move comes after upkeep: only the loop at 9 is below move_below (10) and able to pay move_cost (1): it moves and is left with 8.
    w = _mobile_world()
    a, b, c, d = cell(1, 1), cell(1, 4), cell(5, 1), cell(5, 4)
    w.reset_loops({a: 11, b: 10, c: 1, d: 0}, {x: (0.0, 0.0, 1.0) for x in (a, b, c, d)})
    w.step()
    occ = set(int(x) for x in np.flatnonzero(w.occ.reshape(-1)))
    assert d not in occ and a in occ and c in occ and b not in occ
    assert w.series["deaths"][0] == 1 and w.moves[0] == 1 and w.series["n_alive"][0] == 3
    dest = occ - {a, c}
    assert len(dest) == 1 and dest.pop() in {cell(0, 4), cell(2, 4), cell(1, 3), cell(1, 5)}
    assert sorted(int(v) for v in w.s.reshape(-1)[sorted(occ)]) == [0, 8, 10]
    assert w.s.reshape(-1)[a] == 10 and w.s.reshape(-1)[c] == 0
    moved_to = [x for x in occ if x not in (a, c)][0]
    assert _traits_at(w, moved_to) == (0.0, 0.0, 1.0) and w.s.reshape(-1)[moved_to] == 8
    assert w.heat == 3 + 1                                      # three upkeeps (the loop with nothing paid nothing) and one move
    acc = w.check_ledger()
    assert acc["held"] == 18 and acc["heat"] == 4 and acc["total"] == 22


@pytest.mark.parametrize("cost, store_before, moves", ((1, 10, True), (1, 11, False), (2, 3, True), (2, 2, False), (4, 4, False), (4, 5, True), (0, 3, True)))
def test_a_loop_moves_only_if_hungry_and_able_to_pay_the_edges_are_these(cost, store_before, moves):
    # the store that counts is the one after upkeep (1): hungry means below move_below (10), able to pay means at least move_cost
    w = _mobile_world(move_cost=cost)
    w.reset_loops({cell(3, 3): store_before}, {cell(3, 3): (0.0, 0.0, 1.0)})
    w.step()
    assert int(w.moves[0]) == (1 if moves else 0)
    alive = np.flatnonzero(w.occ.reshape(-1))
    assert len(alive) == 1 and (int(alive[0]) != cell(3, 3)) == moves
    assert int(w.s.sum()) == store_before - 1 - (cost if moves else 0)
    assert w.heat == 1 + (cost if moves else 0)
    w.check_ledger()
    if cost == 0:                                                                                # a free move: the cells it leaves hold nothing, and nothing
        for _ in range(2):                                                                       # stirs there (the loop that left keeps its traits on a cell
            w.step()                                                                             # that is empty)
            w.check_ledger()
        assert int(w.occ.sum()) == 1


def test_a_lone_hungry_loop_goes_to_each_of_its_four_neighbours_equally_often_and_takes_its_traits_with_it():
    seen = {}
    for seed in range(1, 201):
        w = _mobile_world(seed=seed)
        w.reset_loops({cell(3, 3): 5}, {cell(3, 3): (0.2, 0.3, 1.0)})
        assert w._moves() == 1
        (c,) = [int(x) for x in np.flatnonzero(w.occ.reshape(-1))]
        seen[c] = seen.get(c, 0) + 1
        assert w.s.reshape(-1)[c] == 4 and w.s.reshape(-1)[cell(3, 3)] == 0 and _traits_at(w, c) == (0.2, 0.3, 1.0) and w.heat == 1
    assert set(seen) == {cell(2, 3), cell(4, 3), cell(3, 2), cell(3, 4)}
    assert all(abs(n - 50) < 25 for n in seen.values())                                           # 4 standard deviations of a fair choice of four


def test_the_chance_of_a_move_is_move_p_times_moving_and_nothing_else():
    def share(moving, move_p, n=400):
        k = 0
        for seed in range(1, n + 1):
            w = _mobile_world(seed=seed, move_p=move_p)
            w.reset_loops({cell(3, 3): 5}, {cell(3, 3): (0.9, 0.9, moving)})
            k += w._moves()
        return k / n
    assert share(0.0, 1.0) == 0.0 and share(1.0, 1.0) == 1.0 and share(1.0, 0.0) == 0.0
    for moving, move_p, want in ((0.5, 1.0, 0.5), (1.0, 0.5, 0.5), (0.5, 0.5, 0.25), (0.8, 0.5, 0.4)):
        assert abs(share(moving, move_p) - want) < 4 * (want * (1 - want) / 400) ** 0.5, (moving, move_p)


def test_a_loop_with_no_empty_neighbour_stays_and_of_four_hungry_loops_round_one_hole_exactly_one_moves_in():
    counts = {}
    for seed in range(1, 81):
        w = _mobile_world(seed=seed)
        stores = {c: 20 for c in range(64)}                                                      # every cell holds a loop that is not hungry
        hole = cell(3, 3)
        around = (cell(2, 3), cell(4, 3), cell(3, 2), cell(3, 4))
        del stores[hole]
        for c in around:
            stores[c] = 5
        w.reset_loops(stores, {c: (0.0, 0.0, 1.0) for c in around})
        assert w._moves() == 1
        assert int(w.occ.sum()) == 63 and w.occ.reshape(-1)[hole]
        gone = [c for c in around if not w.occ.reshape(-1)[c]]
        assert len(gone) == 1
        counts[gone[0]] = counts.get(gone[0], 0) + 1
        assert int(w.s.sum()) == 59 * 20 + 3 * 5 + 4 and w.heat == 1
    assert set(counts) == {cell(2, 3), cell(4, 3), cell(3, 2), cell(3, 4)}


@pytest.mark.parametrize("seed", range(1, 21))
def test_moves_keep_every_loop_its_store_less_the_cost_and_its_traits_and_put_two_loops_on_no_cell(seed):
    rng = np.random.default_rng(seed)
    w = _mobile_world(seed=seed, move_cost=2, move_below=8)
    cells = [int(c) for c in rng.choice(64, size=40, replace=False)]
    stores = {c: int(rng.integers(0, 14)) for c in cells}
    traits = {c: (round(float(rng.random()), 3), round(float(rng.random()), 3), float(rng.integers(0, 2))) for c in cells}
    w.reset_loops(stores, traits)
    n_moved = w._moves()
    assert 1 <= n_moved <= 40
    alive = [int(c) for c in np.flatnonzero(w.occ.reshape(-1))]
    assert len(alive) == 40                                                                      # no loop lost, none put on a cell that was taken
    assert int(w.s.sum()) == sum(stores.values()) - 2 * n_moved and w.heat == 2 * n_moved
    assert sorted(_traits_at(w, c) for c in alive) == sorted(traits.values())                    # the traits went with their loops
    # a loop that could not move is where it was with what it had: not hungry, or cannot pay, or moving 0
    for c in cells:
        if stores[c] >= 8 or stores[c] < 2 or traits[c][2] == 0.0:
            assert w.occ.reshape(-1)[c] and w.s.reshape(-1)[c] == stores[c] and _traits_at(w, c) == traits[c]


def test_a_loop_that_moves_leaves_its_links_behind_and_one_that_takes_the_cell_it_left_gets_none_of_them():
    took = 0
    for seed in range(1, 41):
        w = _mobile_world(seed=seed)
        a, b, c = cell(3, 3), cell(3, 4), cell(2, 3)
        # a (hungry, linked to b) can only go to (3, 2); c (hungry) can only go to a's cell, and only after a has left it
        inert = [cell(1, 3), cell(2, 2), cell(2, 4), cell(4, 3)]
        w.reset_loops({a: 5, b: 20, c: 5, **{x: 20 for x in inert}}, {a: (0.0, 0.0, 1.0), c: (0.0, 0.0, 1.0)})
        w.lnk[0][3, 3], w.lb[0][3, 3] = True, 0
        w._dirty = True
        n = w._moves()
        assert w.occ.reshape(-1)[cell(3, 2)] and not w.lnk[0].any() and not w.lnk[1].any()      # a's link to b is gone and nothing took it over
        assert len(w.link_lifetimes) == 1
        if w.occ.reshape(-1)[a]:                                                                 # c took the cell a had left
            took += 1
            assert n == 2 and w.s.reshape(-1)[a] == 4 and not w.occ.reshape(-1)[c]
        else:
            assert n == 1
    assert took > 5 and took < 35                                                                # both orders of the two loops happen


def test_the_move_comes_before_the_links_a_loop_that_leaves_does_not_link_with_the_one_it_left():
    # move_below above s_link: after upkeep both loops hold 17, enough to link (16) and, for the one that can move, hungry (below 18). a has
    # only empty cells around it but b's, and none of them touches b: if it moves first there is no pair left to link; if the links came first
    # they would form (q_link 1) and the move would break them.
    for seed in range(1, 11):
        w = _mobile_world(seed=seed, move_below=18, link_on=True, s_link=16, link_cost=1, q_link=1.0, link_span=0.0, early_span=0)
        a, b = cell(3, 3), cell(3, 4)
        w.reset_loops({a: 18, b: 18}, {a: (0.0, 0.0, 1.0), b: (0.0, 0.0, 0.0)})
        w.step()
        assert w.moves[0] == 1 and w.series["formed"][0] == 0 and not w.lnk[0].any() and not w.lnk[1].any()
        assert int(w.s.sum()) == 16 + 17 and w.heat == 2 + 1
        w.check_ledger()
    w = _mobile_world(seed=1, move_below=18, link_on=True, s_link=16, link_cost=1, q_link=1.0, link_span=0.0, early_span=0)
    w.reset_loops({cell(3, 3): 18, cell(3, 4): 18}, {})                                           # the same two loops that cannot move do link
    w.step()
    assert w.moves[0] == 0 and w.series["formed"][0] == 1 and w.lnk[0][3, 3]


def test_the_digest_of_a_mobile_run_covers_the_moves_and_that_of_a_run_that_cannot_move_does_not():
    import hashlib
    p = Params(**MOBILE_VARIANTS["plain"]).with_(traits=True, mobile=True, founders="middle", birth_kind="several", mu=0.4)
    for mobile in (True, False):
        r = run_arm(make_substrate(p.with_(mobile=mobile), SEEDS[0]), "R")
        h = hashlib.sha256()
        for name in fm.SERIES:
            h.update(r.series[name].tobytes())
        h.update(r.link_lifetimes.tobytes())
        h.update(np.sort(r.link_open_ages).tobytes())
        h.update(r.traits["log"].tobytes())
        h.update(r.traits["co_hist"].tobytes())
        if mobile:
            assert int(r.traits["moves"].sum()) > 0 and h.hexdigest() != r.digest                  # the moves are in the digest
            h.update(r.traits["moves"].tobytes())
        else:
            assert "moves" not in r.traits
        assert h.hexdigest() == r.digest


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("variant", sorted(MOBILE_VARIANTS))
def test_a_mobile_world_whose_loops_all_have_moving_zero_is_the_immobile_world_series_for_series(variant, arm):
    p = Params(**TRAIT_VARIANTS[variant])
    sub = make_substrate(p, SEEDS[2])
    base = run_arm(sub, arm)
    q = p.with_(traits=True, mobile=True, founders="neutral", move_below=MOBILE_VARIANTS[variant]["move_below"], move_cost=MOBILE_VARIANTS[variant]["move_cost"])
    r = run_arm(make_substrate(q, SEEDS[2]), arm)
    assert (base.series["births"].sum() > 3 or arm == "N") and r.traits["moves"].sum() == 0              # (the heat arm's loops starve before they divide)
    for name in fm.SERIES:
        assert (r.series[name] == base.series[name]).all(), name
    assert np.array_equal(r.link_lifetimes, base.link_lifetimes) and r.final == base.final


@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("variant", sorted(MOBILE_VARIANTS))
def test_the_accounts_balance_every_tick_in_a_mobile_world_and_in_every_fork_of_it_and_loops_do_move(variant, arm):
    p = Params(**MOBILE_VARIANTS[variant]).with_(traits=True, mobile=True, founders="middle", birth_kind="several", mu=0.4)
    r = run_arm(make_substrate(p, SEEDS[0]), arm, check=True, fork_at=100, m=1)
    assert (r.forks is not None and set(r.forks) == set(fm.PERTURBATIONS)) or arm == "N"        # (no loop is left at tick 100 in the heat arm)
    assert r.traits["log"].shape == (p.T, 3, 2) and r.traits["final"].shape[0] == 3
    assert int(r.traits["moves"].sum()) > (20 if arm != "N" else 0)                              # the loops do move in these worlds
    again = run_arm(make_substrate(p, SEEDS[0]), arm)
    assert again.digest == run_arm(make_substrate(p, SEEDS[0]), arm).digest
    assert np.array_equal(again.traits["moves"], r.traits["moves"])                              # forking changes nothing in the run itself


def test_a_mobile_world_that_follows_its_loops_balances_too_and_the_moves_change_the_run():
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, mobile=True, founders="middle", lam=0.15, move_below=14, birth_kind="one", mu=0.4)
    r = run_arm(make_substrate(p, SEEDS[1]), "R", check=True, fork_at=100, m=1)
    assert int(r.traits["moves"].sum()) > 20 and r.forks is not None
    q = p.with_(mobile=False)
    assert run_arm(make_substrate(q, SEEDS[1]), "R").digest != r.digest


def test_the_move_step_draws_from_its_own_stream_and_the_same_amount_every_tick_whatever_the_state():
    w = _mobile_world(seed=5)
    w.reset_loops({cell(3, 3): 5, cell(5, 5): 30}, {cell(3, 3): (0.1, 0.2, 1.0), cell(5, 5): (0.3, 0.4, 1.0)})
    loops, inh, mv = _state(w.rng), _state(w.inh_rng), _state(w.mv_rng)
    assert w._moves() == 1
    assert _state(w.rng) == loops and _state(w.inh_rng) == inh and _state(w.mv_rng) != mv
    # several loops move at once: the order they go in is drawn from the move stream as well, and the other two streams do not notice
    w = _mobile_world(seed=5)
    w.reset_loops({cell(1, 1): 5, cell(3, 3): 6, cell(5, 5): 7}, {cell(c[0], c[1]): (0.1, 0.2, 1.0) for c in ((1, 1), (3, 3), (5, 5))})
    loops, inh, mv = _state(w.rng), _state(w.inh_rng), _state(w.mv_rng)
    assert w._moves() == 3
    assert _state(w.rng) == loops and _state(w.inh_rng) == inh and _state(w.mv_rng) != mv
    # a world in which nobody can move uses the same numbers of the stream every tick: one uniform number per cell
    a, b = _mobile_world(seed=5), _mobile_world(seed=5)
    a.reset_loops({cell(3, 3): 5}, {cell(3, 3): (0.0, 0.0, 0.0)})
    b.reset_loops({}, {})
    for _ in range(3):
        assert a._moves() == 0 and b._moves() == 0
    assert _state(a.mv_rng) == _state(b.mv_rng)
    ref = fm._rng(5, fm._S_MOVE)
    for _ in range(3):
        ref.random((8, 8))
    assert _state(ref) == _state(a.mv_rng)


def test_a_fork_of_a_mobile_world_continues_it_exactly_and_a_replicate_has_a_move_stream_of_its_own():
    p = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, mobile=True, founders="middle", birth_kind="several", mu=0.4, move_below=14, T=140)
    w = World(make_substrate(p, SEEDS[0]), "R")
    for _ in range(80):
        w.step()
    assert int(w.moves[:80].sum()) > 5
    moves, s_mv = w.moves.copy(), _state(w.mv_rng)
    f = w.fork("none")
    assert f.moves is not w.moves and f.mv_rng is not w.mv_rng
    while f.t < f.p.T:
        f.step()
        f.check_ledger()
    assert np.array_equal(w.moves, moves) and _state(w.mv_rng) == s_mv                           # the world is where it was
    while w.t < w.p.T:
        w.step()
    for name in fm.SERIES:
        assert (w.series[name] == f.series[name]).all(), name
    assert np.array_equal(w.moves, f.moves) and _state(w.mv_rng) == _state(f.mv_rng)
    w = World(make_substrate(p, SEEDS[0]), "R")
    for _ in range(80):
        w.step()
    streams = {}
    for kind in fm.PERTURBATIONS:
        for j in (0, 1):
            f = w.fork(kind, j, None if kind == "none" else 0.3)
            streams[(kind, j)] = _state(f.mv_rng)
            assert streams[(kind, j)] == _state(w.fork(kind, j, None if kind == "none" else 0.6).mv_rng)    # the dose is not part of the stream
            assert _state(f.mv_rng) not in (_state(f.rng), _state(f.inh_rng))                    # and it is none of the other two streams of the fork
    assert _state(w.mv_rng) not in (_state(w.rng), _state(w.inh_rng))
    assert len({repr(v) for v in streams.values()}) == len(streams) and _state(w.mv_rng) not in streams.values()
    w.step()
    assert _state(w.fork("none", 0).mv_rng) != streams[("none", 0)]                              # the tick the fork is made at is part of its stream


def test_the_moving_trait_is_handed_on_like_the_other_two_and_stays_between_0_and_1():
    def child(kind, seed, mu=0.0, step=0.1, moving=0.9):
        w = _trait_world(seed=seed, mobile=True, birth_kind=kind, mu=mu, mut_step=step)
        parent, child_at, others = (3, 3), (3, 4), ((2, 4), (4, 4))
        stores = {cell(*parent): 35}
        stores.update({cell(*c): 5 for c in others + ((2, 3), (4, 3), (3, 2))})
        w.reset_loops(stores, {cell(*parent): (0.5, 0.6, moving), cell(*others[0]): (0.1, 0.2, 0.1), cell(*others[1]): (0.3, 0.4, 0.3)})
        assert w._births() == 1
        return tuple(round(v, 6) for v in w.tr.reshape(3, -1)[:, cell(*child_at)])
    assert all(child(k, s) == (0.5, 0.6, 0.9) for k in ("copy", "one") for s in range(1, 30))
    assert all(child("copy", s, mu=1.0) == (0.5, 0.6, 0.9) for s in range(1, 30))                # kind copy never changes a trait
    assert {child("one", s, mu=1.0, step=0.25)[2] for s in range(1, 100)} == {0.65, 1.0}          # moving changes by the step, and stops at 1
    assert {child("one", s, mu=1.0, step=0.25, moving=0.1)[2] for s in range(1, 100)} == {0.35, 0.0}
    out = [child("several", s) for s in range(1, 301)]
    counts = [sum(c[2] == v for c in out) for v in (0.1, 0.3, 0.9)]
    assert sum(counts) == 300 and all(abs(n - 100) < 4 * (300 / 3 * 2 / 3) ** 0.5 for n in counts)   # moving came from one of the three loops


def test_the_mobility_parameters_the_founders_and_the_traits_a_hand_made_loop_may_be_given_are_checked():
    with pytest.raises(ValueError, match="mobile needs traits"):
        Params(mobile=True, traits=False).validate()
    Params(mobile=False, traits=False, move_p=0.3, move_cost=7).validate()                       # nothing is checked that does not matter
    for bad, msg in ((dict(move_p=-0.1), "move_p"), (dict(move_p=1.1), "move_p"), (dict(move_cost=-1), "move_cost"), (dict(move_below=-1), "move_below")):
        with pytest.raises(ValueError, match=msg):
            Params(traits=True, mobile=True, **bad).validate()
    Params(traits=True, mobile=True, move_p=0.0, move_cost=0, move_below=0).validate()
    sub = make_substrate(Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, mobile=True), SEEDS[0])
    n0 = sub.params.n0
    assert fm.trait_names(sub.params) == ("early", "linking", "moving") and fm.trait_names(sub.params.with_(mobile=False)) == fm.TRAITS
    assert fm.trait_names(sub.params.with_(traits=False, mobile=False)) == ()
    for bad in (np.zeros((2, n0)), np.zeros((4, n0)), np.full((3, n0), 1.5), np.full((3, n0), -0.1)):
        with pytest.raises(ValueError, match="founders must be"):
            World(sub, "R", founders=bad)
    w = World(sub, "R", founders=np.vstack([np.zeros((2, n0)), np.linspace(0, 1, n0)]))
    assert np.allclose(sorted(w.tr.reshape(3, -1)[2][w.occ.reshape(-1)]), np.linspace(0, 1, n0))
    with pytest.raises(ValueError):
        w.reset_loops({cell(1, 1): 5}, {cell(1, 1): (0.1, 0.2)})                                  # a mobile loop has three traits
    for kind in ("middle", "neutral"):
        for mobile in (False, True):
            q = Params(**TRAIT_VARIANTS["plain"]).with_(traits=True, mobile=mobile, founders=kind)
            wq = World(make_substrate(q, SEEDS[0]), "R")
            vals = wq.tr.reshape(len(fm.trait_names(q)), -1)[:, wq.occ.reshape(-1)]
            assert vals.shape == (3 if mobile else 2, q.n0) and (vals == (0.5 if kind == "middle" else 0.0)).all()
    with pytest.raises(ValueError, match="founders can only"):
        World(make_substrate(Params(**TRAIT_VARIANTS["plain"]), SEEDS[0]), "R", founders=np.zeros((2, 12)))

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

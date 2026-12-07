"""FLOW-1, stage 0: a driven-dissipative lattice with a switchable release.   DEVELOPMENT ONLY.

Nothing here is registered, sealed or run for a result. It is the standalone model that stage 0 of the design note asks for
("Virulence as released flow: design note for an experimental model"), written with neutral vocabulary and with every energy
quantity an integer, so the accounts balance exactly and a test can say so with ``==``.

What is modelled
----------------
A torus of L x L cells. Each cell holds a form level k in 0..max_level and so holds bound energy k*e (e quanta per level).
Energy exists in four ledger lines that make up the note's three accounts:
    bound  = form in the cells (+ the bodies of loops, if body_q > 0, and the stores of loops: both are "held")
    flow   = free energy in the cells' pools
    heat   = everything that has been dissipated, cumulative, never returned
The total of all lines after t ticks equals the starting total plus t times the constant influx. Nothing can raise or lower the
influx, and nothing leaves heat.

One tick, in this order (the contract that test G0 checks):
  1. influx   n_in cells (uniform, with replacement) each gain one form level; a cell at max_level cannot hold it, and the
              surplus goes to heat (the ceiling).                                   [substrate: the same in every arm]
  2. ambient  `ambient` quanta are placed straight into the flow at uniform cells.  [substrate: the same in every arm]
  3. breakdown each cell loses one form level with probability  b*(k/max_level)**gamma  plus  cascade * (neighbours that broke
              down on the previous tick). Each event frees e quanta.                [substrate: the same in every arm]
  4. release  of each freed e, rel_q go to the flow and e - rel_q to heat. WHERE they enter the flow is the arm:
                R  at the cell that broke down;
                N  nowhere: all e go to heat (rel_q is taken as 0);
                S  at a cell drawn uniformly over the lattice, independently for each event: the same energy at the same times as
                   R, but where it is released says nothing about where the breakdown was, and the per-site totals are not kept.
                   This is the arm that tests PLACE.
                P  (a diagnostic, not one of the three arms; it was S in the first version of this module) at the cell of another
                   breakdown event of the same run: the sites are permuted over the whole run, so every site receives, over the run,
                   exactly the energy it would have received in R, at the same times, and no event is released at its own site.
                   This tests PAIRING of a release with its breakdown, which is not the same thing as place.
  5. uptake   every loop captures quanta from the pools of its own cell and its four neighbours. A quantum is captured with
              probability kappa per claimant; a quantum claimed by several loops goes to one of them uniformly.
  6. cap      store above s_max is lost to heat.
  7. share    loops joined by links form an assemblage and share their stores equally (remainders go to random members).
  8. upkeep   every loop pays m quanta to heat. A loop that cannot pay in full pays what it has and dies. A dead loop stays dead:
              its store is zero, its body (if any) goes to heat, or to the flow at its cell if `recycle` is on (the return-circuit
              variant), and its links dissolve.
  8b. moves   (revision R5, off by default) a hungry loop may leave its cell for an empty neighbouring one, at a cost (below).
  9. links    a loop whose store is at least s_link may join an adjacent unlinked loop (probability q_link), at link_cost paid
              to heat by the loop with the larger store.
 10. births   (revision R1, off by default) a loop whose store is at least s_div may place a child on an empty adjacent cell
              (probability q_birth), paying birth_cost to heat, s_child to the child and body_q for the child's body.
 11. decay    every free quantum is lost to heat with probability flow_decay.

Revisions to the design note's candidate model, all switchable and all recorded in README.md
  ambient   a baseline flow common to every arm, so the heat arm N has something to live on. Without it N is starvation by
            construction (see README, finding 1). ambient = 0 gives the note's pure model.
  births    the note's loops can only die. births = True lets the population renew. births = False is the note as written.
  The note's "ceiling on total bound energy" is realised cell by cell (max_level); its sum is the total ceiling.
  The note's K (top form level) is called max_level here, because the note also uses K for the retention count in G6.
  geo       (revision R2) geography. The influx is not uniform: a raise is offered to a cell with weight 1 + geo*cos(2*pi*row/L), so
            the rows near row 0 receive more and the rows near row L/2 less, and breakdown follows the form, so the events cluster in
            the same rows. geo = 0 is the first version and reproduces its substrates and its R, N and permutation runs bit for bit.
            The ambient flow stays uniform.
  lam       (revision R3, the feedback of the amendments of 7 December 2026) a loop standing on a cell adds lam to that cell's breakdown
            probability at tick 3 (the cell must still hold form to break down). A loop then dissolves the form beneath it; in arm R the
            energy released lands at its own cell and the loop can take it. lam = 0, the default, is the first three versions: the loops
            cannot change the substrate and every run is the one they made, bit for bit. With lam > 0 the form levels and the events can
            no longer be computed once per seed. Each world recomputes them tick by tick from the substrate's stored random numbers
            (`Draws`: the cells offered a raise, one uniform number per cell for the breakdown test, the pool the uniform release sites
            are read from), so the arms of a seed still share their random numbers and an arm difference is not a difference of the draw.
            The substrate a run actually had is on `Run.substrate`. Arm P, which permutes a run's own event sites over the run, is
            undefined when the events depend on the loops, and a world refuses it.
  traits    (revision R4, the recurrence with difference of the amendments of 7 December 2026) each loop carries two traits in [0, 1] that
            it hands on to its children. `early` lowers the store at which a loop may divide: a loop with early x divides at a store of
            s_div - round(early_span * x). `linking` raises the rate at which a loop links with a neighbour: a pair with linking x and y
            links with probability q_link * (1 + link_span * (x + y) / 2). Neither has a cost of its own; each acts through a
            mechanism that has one (a divided loop is left with a small store; a link is paid for and makes its loops share their
            stores). The first loops carry traits drawn uniformly (founders "random") or all zero (founders "neutral"), and a child's
            traits depend on `birth_kind`:
              copy     the child's traits are its parent's, exactly: repetition without difference;
              one      each trait is the parent's, and with probability mu is changed by mut_step up or down (kept in [0, 1]):
                       repetition with difference from one parent;
              several  each trait is taken from one of the loops that were alive when the child was placed and stand next to its cell
                       (the parent is always one of them), chosen at random for each trait, and then changed as in kind one: the child
                       repeats several loops at once, and may carry a combination that none of them had.
            Traits all zero reproduce the model without traits bit for bit (the trait stream is separate from the loops'), and so does
            `traits` False, the default, whatever the other trait parameters say. A world that carries traits also keeps, tick by tick,
            the mean and variance of each trait among the loops alive, and a count of births by the number of loops the child could
            take its traits from.

  mobile    (revision R5, the line of flight of the operator's note of 7 December 2026) loops can leave their cell. With `mobile` on (it needs
            `traits`) a loop carries a third heritable trait, `moving`, in [0, 1], handed on like the other two. After upkeep (step 8b) every
            loop whose store is at least `move_cost` and below `move_below` (it is hungry) moves, with probability `move_p` times its moving,
            to an empty neighbouring cell chosen uniformly: it takes its store and its traits with it, pays `move_cost` to heat, and its links
            dissolve at once. The loops that move are taken one at a time in random order, so no two take one cell. The destination is blind
            (a loop does not sense where the flow is). The draws come from a stream of their own, a fixed number every tick, so a world with
            `mobile` on and the moving of every loop at 0 is the immobile world, series for series; `mobile` False, the default, is the
            earlier model bit for bit. A mobile world also keeps the number of moves per tick (`World.moves`).

Forks (for the viability index). World.fork(kind, replicate, dose) copies the whole state at the current tick, gives the copy its own
loop stream, and perturbs it by a dose in (0, 1]. Without a dose the strengths are those of the second version (DEFAULT_DOSE):
  cull    every loop is lost with probability dose, 1/2 by default (store to heat; body to heat, or to the flow at its cell if
          `recycle` is on)
  starve  every store is cut by the share dose, rounded down, 1/2 by default (halved); what is removed goes to heat
  thin    from then on each quantum of release and of ambient flow is kept with probability 1 - dose, 1/2 by default; the rest goes to
          heat
  shift   from then on every release site is moved round(dose * L//2) rows along the lattice, L//2 rows by default (dose 1)
Every perturbation keeps the accounts exact: what leaves a store or a flow enters heat, so the total is unchanged. A fork never
touches the world it was copied from, and fork("none") without a replicate number is an exact continuation of it. The dose is not part
of a fork's random stream, so the replicates of one kind share their random numbers across doses.

Randomness: numpy Generator(PCG64) streams from SeedSequence([seed, stream, ...]); no stream is shared between the substrate, the
displacement, the initial placement, the loops, the uniform release sites and the forks. Every arm of a seed reads the same
substrate and starts its loop stream from the same state. Bit-for-bit repeats are only claimed for a fixed numpy version.
"""
from __future__ import annotations

import copy
import hashlib
from dataclasses import dataclass, replace

import numpy as np

ARMS = ("R", "N", "S")                       # the three arms of the design
ALL_ARMS = ARMS + ("P",)                     # P, the permutation arm of the first version, is kept as a diagnostic
_S_SUBSTRATE, _S_DISPLACE, _S_PLACE, _S_LOOPS, _S_UNIFORM, _S_FORK, _S_INHERIT, _S_FORK_INHERIT = 0, 1, 2, 3, 4, 5, 6, 7
_S_MOVE, _S_FORK_MOVE = 8, 9
TRAITS = ("early", "linking")                # the heritable traits, in the order of the rows of World.tr
MOBILE_TRAITS = TRAITS + ("moving",)         # the traits of a world in which loops can move (the third row is the propensity to leave)
BIRTH_KINDS = ("copy", "one", "several")     # how a child's traits come from its parents (see the module docstring)
FOUNDERS = ("random", "neutral", "middle")   # the traits of the first loops: uniform, all 0, all 0.5
PERTURBATIONS = ("none", "cull", "starve", "thin", "shift")
BATTERY = PERTURBATIONS[1:]                  # the perturbations the viability index is taken over; "none" is its baseline and is
                                             # forked too, so a run that is forked has five kinds of fork
DEFAULT_DOSE = {"cull": 0.5, "starve": 0.5, "thin": 0.5, "shift": 1.0}     # the fixed battery of the second version; the probe's rule SR-3
                                                                           # sets the strengths of the calibrated battery
FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))          # a loop's receptive field: its cell and the four neighbours
NEIGHBOURS = ((-1, 0), (1, 0), (0, -1), (0, 1))
SERIES = ("n_alive", "total_store", "n_assem", "largest", "released", "uptake", "deaths", "births", "formed",
          "flow_total", "heat", "held")


def _rng(seed, *stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([int(seed)] + [int(s) for s in stream])))


def trait_names(p):
    """The heritable traits of a world with these parameters, in the order of the rows of World.tr (empty without traits)."""
    return (MOBILE_TRAITS if p.mobile else TRAITS) if p.traits else ()


@dataclass(frozen=True)
class Params:
    # lattice and substrate
    L: int = 8                 # side of the torus; N = L*L cells
    e: int = 10                # quanta per form level
    max_level: int = 5         # top form level (the design note's K)
    init_level: int = 2        # every cell starts here
    n_in: int = 2              # form-level raises per tick (the constant influx to the cells, n_in*e quanta)
    geo: float = 0.0           # geography of the influx: a raise lands on a cell with weight 1 + geo*cos(2*pi*row/L); 0 is uniform
    b: float = 0.25            # breakdown probability at the top level
    gamma: float = 1.0         # steepness of the rise with level
    cascade: float = 0.0       # added breakdown probability per neighbour that broke down on the previous tick
    lam: float = 0.0           # added breakdown probability at a cell for a loop standing on it (0: loops cannot change the substrate)
    ambient: int = 0           # quanta per tick placed straight into the flow (the same in every arm)
    # release and flow
    rel_q: int = 6             # of each freed e, how many go to the flow in arms R and S (eta = rel_q / e)
    flow_decay: float = 0.2    # per quantum, per tick, loss of free flow to heat
    # loops
    n0: int = 12               # loops at the start
    s0: int = 20               # their starting store
    s_max: int = 40            # store ceiling; surplus goes to heat
    kappa: float = 0.5         # per quantum capture probability for a claimant
    m: int = 1                 # upkeep per tick
    body_q: int = 0            # quanta bound in a loop's body
    recycle: bool = False      # the return-circuit variant: a dead loop's body goes to the flow instead of heat
    # links
    link_on: bool = True
    s_link: int = 16
    link_cost: int = 2
    q_link: float = 0.05
    # births (revision R1)
    birth: bool = False
    s_div: int = 30
    birth_cost: int = 2
    s_child: int = 10
    q_birth: float = 0.05
    # heritable traits (revision R4)
    traits: bool = False       # loops carry traits and hand them on at birth (births must be on for them to be handed on)
    birth_kind: str = "copy"   # copy | one | several: where a child's traits come from (the module docstring)
    founders: str = "random"   # random | neutral: the traits of the first loops
    mu: float = 0.2            # probability that a trait of a child is changed (kinds one and several)
    mut_step: float = 0.1      # the size of a change
    early_span: int = 14       # the trait `early` lowers the division store by up to this much
    link_span: float = 6.0     # the trait `linking` raises the link probability by up to this factor
    # mobility (revision R5)
    mobile: bool = False       # loops can leave their cell: a third trait, `moving`, in [0, 1] (needs traits)
    move_below: int = 10       # a loop whose store is below this is hungry and may move
    move_cost: int = 1         # what a move costs the loop, to heat; a loop with a smaller store does not move
    move_p: float = 1.0        # a hungry loop with moving x moves with probability move_p * x
    # horizon
    T: int = 3000

    @property
    def N(self):
        return self.L * self.L

    def with_(self, **kw):
        return replace(self, **kw)

    def validate(self):
        def need(ok, msg):
            if not ok:
                raise ValueError("Params: " + msg)
        need(self.L >= 3, "L must be at least 3 so a loop's five cells are distinct")
        need(self.e >= 1 and self.max_level >= 1, "e and max_level must be positive")
        need(0 <= self.init_level <= self.max_level, "init_level out of range")
        need(0 <= self.rel_q <= self.e, "rel_q must lie in 0..e")
        need(self.n_in >= 0 and self.ambient >= 0, "influx quantities must be non-negative")
        for name in ("b", "cascade", "lam", "flow_decay", "kappa", "q_link", "q_birth"):
            need(0.0 <= getattr(self, name) <= 1.0, name + " must lie in [0, 1]")
        need(0.0 <= self.geo < 1.0, "geo must lie in [0, 1) so that every cell can receive influx")
        need(self.gamma > 0, "gamma must be positive")
        need(0 <= self.n0 <= self.N, "n0 must lie in 0..N")
        need(self.m >= 1, "m must be at least 1, or loops could not die")
        need(0 <= self.s0 <= self.s_max, "s0 must lie in 0..s_max")
        need(self.body_q >= 0, "body_q must be non-negative")
        need(self.T >= 1, "T must be positive")
        if self.link_on:
            need(self.s_link >= 4 * self.link_cost + self.m, "s_link must cover four link costs plus upkeep (a loop has four edges)")
            need(self.s_link <= self.s_max, "s_link above s_max could never be reached")
        if self.birth:
            need(self.s_div >= self.birth_cost + self.s_child + self.body_q + self.m, "s_div must cover the birth outlay plus upkeep")
            need(self.s_div <= self.s_max and self.s_child <= self.s_max, "s_div and s_child must not exceed s_max")
        need(self.birth_kind in BIRTH_KINDS, "birth_kind must be one of " + repr(BIRTH_KINDS))
        need(self.founders in FOUNDERS, "founders must be one of " + repr(FOUNDERS))
        need(0.0 <= self.mu <= 1.0, "mu must lie in [0, 1]")
        need(self.mut_step > 0.0, "mut_step must be positive")
        need(self.early_span >= 0 and self.link_span >= 0.0, "early_span and link_span must be non-negative")
        need(self.move_below >= 0 and self.move_cost >= 0, "move_below and move_cost must be non-negative")
        need(0.0 <= self.move_p <= 1.0, "move_p must lie in [0, 1]")
        need(self.traits or not self.mobile, "mobile needs traits: the propensity to move is a trait")
        if self.traits:
            if self.birth:
                need(self.s_div - self.early_span >= self.birth_cost + self.s_child + self.body_q + self.m,
                     "s_div less early_span must still cover the birth outlay plus upkeep")
            if self.link_on:
                need(self.q_link * (1.0 + self.link_span) <= 1.0, "q_link times (1 + link_span) must not exceed 1")
        return self


# --------------------------------------------------------------------------------------------------------------------------
# the substrate: the part of a seed that no arm can change
# --------------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Draws:
    """The random numbers of the substrate's tick, kept so that a world in which loops change the breakdown (lam > 0) can recompute the
    form levels and the events for itself from the very numbers the precomputed substrate used."""
    hit: np.ndarray           # (T, n_in): the cells offered a raise at each tick
    u: np.ndarray             # (T, N): one uniform number per cell and tick, the breakdown test is u < probability
    unif_pool: np.ndarray     # (T*N,): the cells the uniform release sites (arm S) are read from, in order, event by event; at most N
                              # events happen in a tick, so a run cannot use it up


@dataclass(frozen=True)
class Substrate:
    seed: int
    params: Params
    ev_ptr: np.ndarray        # events of tick t are ev_cell[ev_ptr[t]:ev_ptr[t+1]]
    ev_cell: np.ndarray       # flat cell index of each breakdown event
    perm_cell: np.ndarray     # the site arm P releases at, event by event (the event sites, permuted over the run)
    unif_cell: np.ndarray     # the site arm S releases at, event by event (uniform over the lattice, independent of ev_cell)
    amb_ptr: np.ndarray
    amb_cell: np.ndarray      # one quantum each
    overflow_q: np.ndarray    # quanta lost at the ceiling, per tick
    bound_cells: np.ndarray   # form energy in the cells after each tick
    mean_level: np.ndarray    # mean form level after each tick
    start_cells: np.ndarray   # where the loops start
    bound0: int
    digest: str
    n_unmoved: int = 0        # events whose permuted site (arm P) is still their own (0 unless one site holds over half the events)
    draws: Draws | None = None   # the random numbers behind the substrate, kept when lam > 0 or when asked for (never part of the digest)
    loops: np.ndarray | None = None   # (T, 2), only for the substrate a recomputing world made: the loops standing when each tick's
                                      # breakdown was tested, and how many of the tick's events were at their cells


def influx_weights(p: Params):
    """Probability that one raise of the influx lands on each cell: uniform when geo = 0, otherwise proportional to
    1 + geo*cos(2*pi*row/L) with row = cell // L (the hot rows are those near row 0, the cold rows those near row L/2)."""
    if p.geo == 0.0:
        return np.full(p.N, 1.0 / p.N)
    w = 1.0 + p.geo * np.cos(2.0 * np.pi * (np.arange(p.N) // p.L) / p.L)
    return w / w.sum()


def _neighbour_table(p: Params):
    nbr = np.empty((p.N, 4), dtype=np.int64)
    for c in range(p.N):
        x, y = divmod(c, p.L)
        for j, (dx, dy) in enumerate(NEIGHBOURS):
            nbr[c, j] = ((x + dx) % p.L) * p.L + (y + dy) % p.L
    return nbr


def displace(cells, rng, max_rounds=400):
    """A random permutation of the event sites, repaired so that no event keeps its own site. That is possible only when no site
    holds more than half the events; otherwise the repair is best effort and the caller reads the number left unmoved."""
    cells = np.asarray(cells)
    n = len(cells)
    if n == 0:
        return cells.copy()
    disp = cells[rng.permutation(n)]
    for _ in range(max_rounds):
        same = np.flatnonzero(disp == cells)
        if not len(same):
            break
        partners = rng.integers(0, n, size=len(same))
        for j, q in zip(same, partners):
            disp[j], disp[q] = disp[q], disp[j]
    return disp


def make_substrate(p: Params, seed: int, keep_draws: bool = False) -> Substrate:
    p.validate()
    keep = keep_draws or p.lam > 0
    hit_rows, u_rows = [], []
    N, T = p.N, p.T
    rng, rng_disp, rng_place = _rng(seed, _S_SUBSTRATE), _rng(seed, _S_DISPLACE), _rng(seed, _S_PLACE)
    k = np.full(N, p.init_level, dtype=np.int64)
    ev_ptr = np.zeros(T + 1, dtype=np.int64)
    amb_ptr = np.zeros(T + 1, dtype=np.int64)
    overflow = np.zeros(T, dtype=np.int64)
    bound = np.zeros(T, dtype=np.int64)
    mean_level = np.zeros(T)
    ev_chunks, amb_chunks = [], []
    nbr = np.empty((N, 4), dtype=np.int64)
    for c in range(N):
        x, y = divmod(c, p.L)
        for j, (dx, dy) in enumerate(NEIGHBOURS):
            nbr[c, j] = ((x + dx) % p.L) * p.L + (y + dy) % p.L
    prev = np.zeros(N, dtype=np.int64)
    if p.geo:
        cdf = np.cumsum(influx_weights(p))
        cdf[-1] = 1.0
    for t in range(T):
        if p.n_in:
            if p.geo:
                hit = np.minimum(np.searchsorted(cdf, rng.random(p.n_in), side="right"), N - 1)
            else:
                hit = rng.integers(0, N, size=p.n_in)                  # the first version's draw, unchanged
            if keep:
                hit_rows.append(hit)
            cnt = np.bincount(hit, minlength=N)
            add = np.minimum(cnt, p.max_level - k)
            k += add
            overflow[t] = int((cnt - add).sum()) * p.e
        elif keep:
            hit_rows.append(np.empty(0, np.int64))
        if p.ambient:
            amb_chunks.append(rng.integers(0, N, size=p.ambient))
        prob = p.b * (k / p.max_level) ** p.gamma
        if p.cascade:
            prob = prob + p.cascade * prev[nbr].sum(axis=1)
        u = rng.random(N)
        if keep:
            u_rows.append(u)
        ev = (u < np.minimum(prob, 1.0)) & (k > 0)
        k -= ev
        prev = ev.astype(np.int64)
        cells = np.flatnonzero(ev)
        ev_chunks.append(cells)
        ev_ptr[t + 1] = ev_ptr[t] + len(cells)
        amb_ptr[t + 1] = amb_ptr[t] + (p.ambient if p.ambient else 0)
        bound[t] = p.e * int(k.sum())
        mean_level[t] = k.mean()
    ev_cell = np.concatenate(ev_chunks).astype(np.int64) if ev_chunks else np.empty(0, np.int64)
    amb_cell = np.concatenate(amb_chunks).astype(np.int64) if amb_chunks else np.empty(0, np.int64)
    perm_cell = displace(ev_cell, rng_disp)
    unif_cell = _rng(seed, _S_UNIFORM).integers(0, N, size=len(ev_cell)).astype(np.int64)
    start = np.sort(rng_place.choice(N, size=p.n0, replace=False)).astype(np.int64) if p.n0 else np.empty(0, np.int64)
    h = hashlib.sha256()
    # the first version's arrays come first and in their old order, the uniform sites last: a test recomputes the old digest from
    # the first nine to show that geo = 0 leaves them as they were
    arrays = (ev_ptr, ev_cell, perm_cell, amb_ptr, amb_cell, overflow, bound, mean_level, start, unif_cell)
    for a in arrays:
        h.update(np.ascontiguousarray(a).tobytes())
        a.setflags(write=False)               # no arm may change what every arm shares
    draws = None
    if keep:
        draws = Draws(np.stack(hit_rows).astype(np.int64).reshape(T, p.n_in), np.stack(u_rows),
                      _rng(seed, _S_UNIFORM).integers(0, N, size=T * N).astype(np.int64))
        for a in (draws.hit, draws.u, draws.unif_pool):
            a.setflags(write=False)
    return Substrate(seed, p, ev_ptr, ev_cell, perm_cell, unif_cell, amb_ptr, amb_cell, overflow, bound, mean_level, start,
                     p.e * p.init_level * N, h.hexdigest(), int((perm_cell == ev_cell).sum()), draws)


# --------------------------------------------------------------------------------------------------------------------------
# one arm of one seed
# --------------------------------------------------------------------------------------------------------------------------

class World:
    def __init__(self, sub: Substrate, arm: str, online: bool | None = None, founders=None):
        """`online` None: the world recomputes the substrate from its stored draws exactly when lam > 0. True forces that (it needs the
        substrate's draws, and at lam = 0 it must reproduce the precomputed substrate: a check the tests make); False at lam > 0 is refused.
        `founders` (a world with traits only): the traits of the first loops as an array of shape (len(trait_names(p)), n0) with values in
        [0, 1], in the order of the substrate's start cells, instead of those the parameter `founders` gives."""
        if arm not in ALL_ARMS:
            raise ValueError("arm must be one of " + repr(ALL_ARMS))
        p = sub.params
        self.online = (p.lam > 0) if online is None else bool(online)
        if p.lam > 0 and not self.online:
            raise ValueError("lam > 0 means the loops change the substrate: the world must recompute it")
        if self.online:
            if arm == "P":
                raise ValueError("arm P permutes a run's own event sites over the run: it is undefined when the events depend on the loops")
            if sub.draws is None:
                raise ValueError("a world that recomputes the substrate needs its draws: make_substrate(p, seed, keep_draws=True)")
        self.p, self.sub, self.arm = p, sub, arm
        L = p.L
        self.rng = _rng(sub.seed, _S_LOOPS)
        self.sites = {"R": sub.ev_cell, "S": sub.unif_cell, "P": sub.perm_cell}.get(arm)      # N releases nowhere
        self.thin = 1.0           # perturbations, set only on a fork: the share of future release and ambient flow that is kept,
        self.shift = 0            # and the number of cells added (mod N) to every release site
        self.t = 0
        self.f = np.zeros((L, L), np.int64)
        self.occ = np.zeros((L, L), bool)
        self.s = np.zeros((L, L), np.int64)
        self.lnk = [np.zeros((L, L), bool), np.zeros((L, L), bool)]     # [0]: (x,y)-(x,y+1)   [1]: (x,y)-(x+1,y)
        self.lb = [np.full((L, L), -1, np.int64), np.full((L, L), -1, np.int64)]
        self.heat = 0
        self.link_lifetimes = []
        self.series = {name: np.zeros(p.T, np.int64) for name in SERIES}
        self.occ.reshape(-1)[sub.start_cells] = True
        self.s[self.occ] = p.s0
        self._dirty = True
        self._eq = None
        self.n_assem, self.largest = 0, 0
        self.initial_total = sub.bound0 + p.n0 * (p.s0 + p.body_q)
        self.traits = p.traits
        self.mobile = p.mobile
        self.K = len(trait_names(p))                                     # the number of traits (0 without them)
        if self.traits:
            K = self.K
            self.inh_rng = _rng(sub.seed, _S_INHERIT)                    # the traits' own stream: the loops' stream is not touched
            self.tr = np.zeros((K, L, L))                                # the traits of the loop on each cell (read where a loop stands)
            self.tr_log = np.zeros((p.T, K, 2))                          # mean and variance of each trait among the loops alive, per tick
            self.co_hist = np.zeros(5, np.int64)                         # births by the number of loops the child could take its traits from
            if founders is None:
                founders = {"random": lambda: self.inh_rng.random((K, p.n0)), "neutral": lambda: np.zeros((K, p.n0)),
                            "middle": lambda: np.full((K, p.n0), 0.5)}[p.founders]()
            else:
                founders = np.asarray(founders, float)
                if founders.shape != (K, p.n0) or (founders < 0).any() or (founders > 1).any():
                    raise ValueError("founders must be an array of shape (%d, %d) with values in [0, 1]" % (K, p.n0))
            self.tr.reshape(K, -1)[:, sub.start_cells] = founders
        elif founders is not None:
            raise ValueError("founders can only be given to a world that carries traits")
        if self.mobile:
            self.mv_rng = _rng(sub.seed, _S_MOVE)                        # the moves' own stream: neither the loops' nor the traits'
            self.moves = np.zeros(p.T, np.int64)                         # moves made at each tick
        if self.online:
            self.k = np.full(p.N, p.init_level, np.int64)               # this world's own form levels
            self.prev = np.zeros(p.N, np.int64)                         # the cells that broke down on the previous tick
            self.nbr = _neighbour_table(p)
            self.on_overflow = np.zeros(p.T, np.int64)                  # what this world's substrate did, tick by tick
            self.on_bound = np.zeros(p.T, np.int64)
            self.on_mean = np.zeros(p.T)
            self.on_ptr = np.zeros(p.T + 1, np.int64)
            self.on_loops = np.zeros((p.T, 2), np.int64)
            self.on_cells = []                                          # the event cells of each tick
            self.on_pos = 0                                             # how much of the uniform pool arm S has read
        self._relabel()

    # ---- ledger -----------------------------------------------------------------------------------------------------
    def accounts(self):
        p = self.p
        bound_cells = self.on_bound if self.online else self.sub.bound_cells
        bound = int(self.sub.bound0 if self.t == 0 else bound_cells[self.t - 1])
        held = int(self.s.sum()) + p.body_q * int(self.occ.sum())
        flow = int(self.f.sum())
        total = bound + held + flow + self.heat
        expected = self.initial_total + self.t * (p.n_in * p.e + p.ambient)
        return {"bound": bound, "held": held, "flow": flow, "heat": self.heat, "total": total, "expected": expected}

    def check_ledger(self):
        a = self.accounts()
        if a["total"] != a["expected"] or min(a["bound"], a["held"], a["flow"], a["heat"]) < 0:
            raise AssertionError("ledger broken at tick %d: %r" % (self.t, a))
        return a

    # ---- hand-built starts (tests, and any experiment that needs a declared initial state) ------------------------------
    def reset_loops(self, stores, traits=None):
        """Replace the loops by {flat cell index: store}. Declares a new starting state: the starting total is recomputed. A world with
        traits gives them all zero except those in `traits`, {flat cell index: (early, linking)} ((early, linking, moving) in a mobile world)."""
        p = self.p
        if self.traits:
            self.tr[:] = 0.0
            for c, v in (traits or {}).items():
                self.tr.reshape(self.K, -1)[:, c] = v
        elif traits:
            raise ValueError("traits can only be given to a world that carries them")
        self.occ[:] = False
        self.s[:] = 0
        for c, v in stores.items():
            self.occ.reshape(-1)[c] = True
            self.s.reshape(-1)[c] = v
        for i in (0, 1):
            self.lnk[i][:] = False
            self.lb[i][:] = -1
        self.f[:] = 0
        self.heat = 0
        self.initial_total = self.sub.bound0 + int(self.s.sum()) + p.body_q * len(stores)
        self._dirty = True
        self._relabel()

    # ---- one tick ---------------------------------------------------------------------------------------------------
    def step(self):
        p, sub, t, N = self.p, self.sub, self.t, self.p.N
        if t >= p.T:
            raise RuntimeError("horizon reached")
        fv = self.f.reshape(-1)
        # 1-3: the substrate's tick (the arm reads it, never writes it); with lam > 0 this world recomputes it from the stored draws
        if self.online:
            overflow, ev_cells = self._form_tick(t)
            self.heat += overflow
            n_ev = len(ev_cells)
        else:
            self.heat += int(sub.overflow_q[t])
            a, b = int(sub.ev_ptr[t]), int(sub.ev_ptr[t + 1])
            n_ev = b - a
        c, d = int(sub.amb_ptr[t]), int(sub.amb_ptr[t + 1])
        if d > c:
            fv += self._thinned(np.bincount(sub.amb_cell[c:d], minlength=N))
        # 4: release
        rel = 0 if self.arm == "N" else p.rel_q
        released = n_ev * rel
        if released:
            if not self.online:
                sites = self.sites[a:b]
            elif self.arm == "R":
                sites = ev_cells
            else:
                sites = sub.draws.unif_pool[self.on_pos:self.on_pos + n_ev]
            if self.shift:
                sites = (sites + self.shift) % N
            fv += self._thinned(np.bincount(sites, minlength=N) * rel)
        if self.online and self.arm == "S":
            self.on_pos += n_ev
        self.heat += n_ev * p.e - released
        # 5: uptake
        uptake = self._uptake() if (p.kappa > 0 and self.occ.any() and self.f.any()) else 0
        # 6, 7: cap, share
        self._cap()
        self._equalise()
        # 8: upkeep and death
        deaths = self._upkeep()
        # 8b: moves (revision R5)
        if self.mobile:
            self.moves[t] = self._moves()
        # 9, 10: links, births
        formed = self._link_formation() if p.link_on else 0
        births = self._births() if p.birth else 0
        # 11: decay
        if p.flow_decay > 0 and self.f.any():
            dec = self.rng.binomial(self.f, p.flow_decay)
            self.f -= dec
            self.heat += int(dec.sum())
        if self._dirty:
            self._relabel()
        # record
        ser = self.series
        n_alive = int(self.occ.sum())
        ser["n_alive"][t] = n_alive
        ser["total_store"][t] = int(self.s.sum())
        ser["n_assem"][t] = self.n_assem
        ser["largest"][t] = self.largest
        ser["released"][t] = released
        ser["uptake"][t] = uptake
        ser["deaths"][t] = deaths
        ser["births"][t] = births
        ser["formed"][t] = formed
        ser["flow_total"][t] = int(self.f.sum())
        ser["heat"][t] = self.heat
        ser["held"][t] = int(self.s.sum()) + p.body_q * n_alive
        if self.traits:
            if n_alive:
                v = self.tr.reshape(self.K, -1)[:, self.occ.reshape(-1)]
                self.tr_log[t, :, 0] = v.mean(axis=1)
                self.tr_log[t, :, 1] = v.var(axis=1)
            else:
                self.tr_log[t] = np.nan
        self.t = t + 1

    # ---- the substrate, recomputed by a world in which loops change the breakdown (lam > 0) ------------------------------
    def _form_tick(self, t):
        """Ticks 1-3 of the substrate for this world, from the stored draws: the same arithmetic as make_substrate, with lam added to the
        breakdown probability of every cell a loop stands on. Returns the quanta lost at the ceiling and the cells that broke down."""
        p, d, N = self.p, self.sub.draws, self.p.N
        k = self.k
        overflow = 0
        if p.n_in:
            cnt = np.bincount(d.hit[t], minlength=N)
            add = np.minimum(cnt, p.max_level - k)
            k += add
            overflow = int((cnt - add).sum()) * p.e
        prob = p.b * (k / p.max_level) ** p.gamma
        if p.cascade:
            prob = prob + p.cascade * self.prev[self.nbr].sum(axis=1)
        if p.lam:
            prob = prob + p.lam * self.occ.reshape(-1)
        ev = (d.u[t] < np.minimum(prob, 1.0)) & (k > 0)
        k -= ev
        self.prev = ev.astype(np.int64)
        cells = np.flatnonzero(ev)
        self.on_overflow[t] = overflow
        self.on_bound[t] = p.e * int(k.sum())
        self.on_mean[t] = k.mean()
        self.on_ptr[t + 1] = self.on_ptr[t] + len(cells)
        occ = self.occ.reshape(-1)
        self.on_loops[t, 0] = int(occ.sum())
        self.on_loops[t, 1] = int(occ[cells].sum())
        self.on_cells.append(cells)
        return overflow, cells

    def realised(self):
        """The substrate this world has had up to now: its own form levels, events and ceiling losses when it recomputes them (lam > 0),
        else the substrate it read. Arm P's permuted sites are undefined for a recomputed substrate (empty); arm S's are the sites it used."""
        if not self.online:
            return self.sub
        sub = self.sub
        ev = np.concatenate(self.on_cells).astype(np.int64) if self.on_cells else np.empty(0, np.int64)
        used = sub.draws.unif_pool[:self.on_pos].copy() if self.arm == "S" else np.empty(0, np.int64)
        h = hashlib.sha256()
        for a in (self.on_ptr, ev, self.on_overflow, self.on_bound, self.on_mean):
            h.update(np.ascontiguousarray(a).tobytes())
        return Substrate(sub.seed, self.p, self.on_ptr.copy(), ev, np.empty(0, np.int64), used, sub.amb_ptr, sub.amb_cell,
                         self.on_overflow.copy(), self.on_bound.copy(), self.on_mean.copy(), sub.start_cells, sub.bound0,
                         h.hexdigest(), 0, None, self.on_loops.copy())

    # ---- forks: a copy of the world at this tick, perturbed ---------------------------------------------------------------
    def _thinned(self, deposit):
        """What reaches the pools of a deposit: all of it, unless this world is a thinned fork, whose dropped quanta go to heat."""
        if self.thin >= 1.0:
            return deposit
        kept = self.rng.binomial(deposit, self.thin)
        self.heat += int((deposit - kept).sum())
        return kept

    def _kill(self, mask):
        """Remove the loops in `mask` at once. Stores go to heat; a body goes to heat or, with `recycle`, to the flow at its cell,
        exactly as at a death by upkeep; the links of the dead dissolve."""
        n = int(mask.sum())
        if not n:
            return 0
        self.heat += int(self.s[mask].sum())
        self.s[mask] = 0
        if self.p.body_q:
            if self.p.recycle:
                self.f += mask.astype(np.int64) * self.p.body_q
            else:
                self.heat += n * self.p.body_q
        self.occ &= ~mask
        self._prune_links()
        return n

    def _clone(self):
        w = object.__new__(World)
        w.__dict__.update(self.__dict__)                   # the substrate, parameters and arm are shared: they are read-only
        w.f, w.occ, w.s = self.f.copy(), self.occ.copy(), self.s.copy()
        w.lnk = [a.copy() for a in self.lnk]
        w.lb = [a.copy() for a in self.lb]
        w.link_lifetimes = list(self.link_lifetimes)
        w.series = {k: v.copy() for k, v in self.series.items()}
        w.rng = copy.deepcopy(self.rng)
        if self.traits:
            w.tr, w.tr_log, w.co_hist = self.tr.copy(), self.tr_log.copy(), self.co_hist.copy()
            w.inh_rng = copy.deepcopy(self.inh_rng)
        if self.mobile:
            w.mv_rng, w.moves = copy.deepcopy(self.mv_rng), self.moves.copy()
        if self.online:
            w.k, w.prev = self.k.copy(), self.prev.copy()
            w.on_overflow, w.on_bound, w.on_mean, w.on_ptr, w.on_loops = (
                a.copy() for a in (self.on_overflow, self.on_bound, self.on_mean, self.on_ptr, self.on_loops))
            w.on_cells = list(self.on_cells)
        return w

    def fork(self, kind="none", replicate=None, dose=None):
        """A copy of this world at this tick, perturbed as `kind` says at strength `dose` (see the module docstring; None is the
        default strength of the kind). `replicate` None keeps the loop stream where it is, so fork("none") continues exactly as this
        world would; a number gives the copy a stream of its own (the same seed, tick, kind and replicate always give the same
        stream, whatever the dose). This world is not changed."""
        if kind not in PERTURBATIONS:
            raise ValueError("kind must be one of " + repr(PERTURBATIONS))
        if kind == "none":
            if dose is not None:
                raise ValueError("the undisturbed fork has no dose")
        else:
            dose = DEFAULT_DOSE[kind] if dose is None else float(dose)
            if not 0.0 < dose <= 1.0:
                raise ValueError("a dose must lie in (0, 1], not %r" % (dose,))
        w = self._clone()
        if replicate is not None:
            w.rng = _rng(self.sub.seed, _S_FORK, self.t, PERTURBATIONS.index(kind), replicate)
            if w.traits:
                w.inh_rng = _rng(self.sub.seed, _S_FORK_INHERIT, self.t, PERTURBATIONS.index(kind), replicate)
            if w.mobile:
                w.mv_rng = _rng(self.sub.seed, _S_FORK_MOVE, self.t, PERTURBATIONS.index(kind), replicate)
        if kind == "cull":
            w._kill(w.occ & (w.rng.random(w.occ.shape) < dose))
        elif kind == "starve":
            kept = w.s * (100 - int(np.floor(dose * 100 + 0.5))) // 100            # whole percents, in integers: 50 gives w.s // 2
            w.heat += int((w.s - kept).sum())
            w.s = kept
        elif kind == "thin":
            w.thin = 1.0 - dose
        elif kind == "shift":
            rows = int(np.floor(dose * (self.p.L // 2) + 0.5))
            if rows < 1:
                raise ValueError("a shift dose of %r moves no row" % (dose,))
            w.shift = rows * self.p.L
        if w._dirty:
            w._relabel()
        return w

    # ---- mechanisms -------------------------------------------------------------------------------------------------
    def _uptake(self):
        p, L = self.p, self.p.L
        occ = self.occ
        slots = np.stack([np.roll(occ, shift=(-dx, -dy), axis=(0, 1)) for dx, dy in FIELD], axis=-1)   # slots[x,y,j] = occ at (x,y)+FIELD[j]
        claimants = slots.sum(axis=-1)
        p_cap = 1.0 - (1.0 - p.kappa) ** claimants
        cap = self.rng.binomial(self.f, p_cap)
        pv = slots / np.maximum(claimants, 1)[..., None]
        pv[claimants == 0, 0] = 1.0
        alloc = self.rng.multinomial(cap, pv)                      # alloc[x,y,j]: quanta of pool (x,y) given to the loop at (x,y)+FIELD[j]
        got = np.zeros((L, L), np.int64)
        for j, (dx, dy) in enumerate(FIELD):
            got += np.roll(alloc[..., j], shift=(dx, dy), axis=(0, 1))
        self.s += got
        self.f -= cap
        return int(cap.sum())

    def _cap(self):
        over = np.maximum(self.s - self.p.s_max, 0)
        n = int(over.sum())
        if n:
            self.s -= over
            self.heat += n

    def _equalise(self):
        if self._dirty:
            self._relabel()
        if self._eq is None:
            return
        cells, cid, size = self._eq
        sv = self.s.reshape(-1)
        tot = np.rint(np.bincount(cid, weights=sv[cells], minlength=len(size))).astype(np.int64)
        base, rem = tot // size, tot % size
        key = self.rng.random(len(cells))
        order = np.lexsort((key, cid))
        sorted_cid = cid[order]
        starts = np.searchsorted(sorted_cid, np.arange(len(size)))
        pos = np.arange(len(order)) - starts[sorted_cid]
        give = np.zeros(len(cells), np.int64)
        give[order] = (pos < rem[sorted_cid]).astype(np.int64)
        sv[cells] = base[cid] + give

    def _upkeep(self):
        p = self.p
        occ, s = self.occ, self.s
        short = occ & (s < p.m)
        pay = np.where(occ, np.minimum(s, p.m), 0)
        self.heat += int(pay.sum())
        s -= pay
        n_dead = int(short.sum())
        if n_dead:
            if p.body_q:
                if p.recycle:
                    self.f += short.astype(np.int64) * p.body_q
                else:
                    self.heat += n_dead * p.body_q
            occ &= ~short
            self._prune_links()
        return n_dead

    def _prune_links(self):
        occ = self.occ
        ends = (occ & np.roll(occ, -1, axis=1), occ & np.roll(occ, -1, axis=0))
        for i in (0, 1):
            gone = self.lnk[i] & ~ends[i]
            if gone.any():
                self.link_lifetimes.extend((self.t - self.lb[i][gone]).tolist())
                self.lnk[i] &= ends[i]
                self.lb[i][gone] = -1
        self._dirty = True

    def _moves(self):
        """Step 8b (revision R5). Every loop whose store is at least move_cost and below move_below moves, with probability move_p times its
        moving, to an empty neighbouring cell chosen uniformly. The loops that move are taken one at a time in random order and each looks
        at the lattice as the ones before it left it, so no two take one cell. A loop takes its store and its traits, pays move_cost to
        heat, and its links dissolve before the next loop moves (a cell just left can be taken at once without taking its links). The
        draws come from the world's own move stream, one number per cell every tick whatever the state. Returns the number of moves."""
        p, L, K = self.p, self.p.L, self.K
        u = self.mv_rng.random((L, L))
        want = self.occ & (self.s >= p.move_cost) & (self.s < p.move_below) & (u < p.move_p * self.tr[K - 1])
        ids = np.flatnonzero(want)
        if not len(ids):
            return 0
        self.mv_rng.shuffle(ids)
        occf, sf, tr = self.occ.reshape(-1), self.s.reshape(-1), self.tr.reshape(K, -1)
        moved = 0
        for c in ids:
            x, y = divmod(int(c), L)
            empties = [q for q in (((x + dx) % L) * L + (y + dy) % L for dx, dy in NEIGHBOURS) if not occf[q]]
            if not empties:
                continue
            dest = empties[int(self.mv_rng.integers(len(empties)))]
            occf[dest], occf[c] = True, False
            sf[dest], sf[c] = sf[c] - p.move_cost, 0
            tr[:, dest] = tr[:, c]
            self.heat += p.move_cost
            self._prune_links()
            moved += 1
        return moved

    def _link_formation(self):
        p = self.p
        occ, s = self.occ, self.s
        formed = 0
        for i, ax in ((0, 1), (1, 0)):
            occ2, s2 = np.roll(occ, -1, axis=ax), np.roll(s, -1, axis=ax)
            cand = occ & occ2 & ~self.lnk[i] & (np.maximum(s, s2) >= p.s_link)
            if not cand.any():
                continue
            q = p.q_link
            if self.traits:                                            # a pair links at a rate that rises with both loops' linking
                x = self.tr[1]
                q = p.q_link * (1.0 + p.link_span * 0.5 * (x + np.roll(x, -1, axis=ax)))
            take = cand & (self.rng.random(cand.shape) < q)
            if not take.any():
                continue
            first_pays = s >= s2
            s -= (take & first_pays).astype(np.int64) * p.link_cost
            s -= np.roll((take & ~first_pays).astype(np.int64) * p.link_cost, 1, axis=ax)
            n = int(take.sum())
            self.heat += n * p.link_cost
            self.lnk[i] |= take
            self.lb[i][take] = self.t
            formed += n
        if formed:
            self._dirty = True
        return formed

    def _births(self):
        p, L = self.p, self.p.L
        thr = p.s_div
        if self.traits:                                                # a loop with early x divides at s_div - round(early_span * x)
            thr = p.s_div - np.floor(p.early_span * self.tr[0] + 0.5).astype(np.int64)
        elig = self.occ & (self.s >= thr) & (self.rng.random((L, L)) < p.q_birth)
        ids = np.flatnonzero(elig)
        if not len(ids):
            return 0
        self.rng.shuffle(ids)
        occf, sf = self.occ.reshape(-1), self.s.reshape(-1)
        alive0 = occf.copy() if self.traits else None                  # who was alive when this tick's children were placed
        born = 0
        for c in ids:
            x, y = divmod(int(c), L)
            empties = [q for q in (((x + dx) % L) * L + (y + dy) % L for dx, dy in NEIGHBOURS) if not occf[q]]
            if not empties:
                continue
            child = empties[int(self.rng.integers(len(empties)))]
            occf[child] = True
            sf[child] = p.s_child
            if self.traits:
                self._inherit(child, int(c), alive0)
            sf[c] -= p.birth_cost + p.s_child + p.body_q
            self.heat += p.birth_cost
            born += 1
        if born:
            self._dirty = True
        return born

    def _inherit(self, child, parent, alive0):
        """Set the traits of the loop just placed at flat cell `child`, born to the loop at flat cell `parent`, as birth_kind says.
        `alive0` marks the cells that held a loop before this tick's children were placed: a child is never a parent of a child of
        the same tick. The same numbers are drawn from the inheritance stream whatever the kind, so the stream does not depend on it."""
        p, L, K = self.p, self.p.L, self.K
        pick = self.inh_rng.random(K)                                  # which parent each trait comes from (kind several)
        change = self.inh_rng.random(K)                                # whether it is changed (kinds one and several)
        sign = self.inh_rng.integers(0, 2, K) * 2 - 1                  # and in which direction
        if p.birth_kind == "several":
            x, y = divmod(child, L)
            around = [q for q in (((x + dx) % L) * L + (y + dy) % L for dx, dy in NEIGHBOURS) if alive0[q]]
        else:
            around = [parent]
        tr = self.tr.reshape(K, -1)
        vals = np.empty(K)
        for k in range(K):
            v = tr[k, around[int(pick[k] * len(around))]]
            if p.birth_kind != "copy" and change[k] < p.mu:
                v = min(1.0, max(0.0, v + sign[k] * p.mut_step))
            vals[k] = v
        tr[:, child] = vals
        self.co_hist[len(around)] += 1

    def _relabel(self):
        """Assemblages are the connected components of the link graph over the living loops."""
        L = self.p.L
        cells = np.flatnonzero(self.occ.reshape(-1))
        par = {int(c): int(c) for c in cells}

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for arr, dx, dy in ((self.lnk[0], 0, 1), (self.lnk[1], 1, 0)):
            for x, y in zip(*np.nonzero(arr)):
                ra = find(int(x) * L + int(y))
                rb = find(((int(x) + dx) % L) * L + (int(y) + dy) % L)
                if ra != rb:
                    par[ra] = rb
        self._dirty = False
        if not len(cells):
            self.n_assem, self.largest, self._eq = 0, 0, None
            return
        roots = np.array([find(int(c)) for c in cells])
        uniq, cid = np.unique(roots, return_inverse=True)
        size = np.bincount(cid)
        self.n_assem, self.largest = len(uniq), int(size.max())
        multi = size[cid] > 1
        if not multi.any():
            self._eq = None
            return
        u, cid2 = np.unique(cid[multi], return_inverse=True)
        self._eq = (cells[multi], cid2, size[u])


@dataclass
class Run:
    arm: str
    seed: int
    params: Params
    series: dict
    link_lifetimes: np.ndarray        # links that dissolved: ticks they stood
    link_open_ages: np.ndarray        # links still standing at the horizon: their age
    final: dict
    digest: str
    forks: dict | None = None         # {kind: [did a loop survive to the horizon, one entry per replicate]} when forked (not hashed)
    fork_at: int | None = None
    substrate: Substrate | None = None   # the substrate this run had: the shared one, or, with lam > 0, the one its loops made (not hashed)
    traits: dict | None = None        # a world with traits: {"log": (T, traits, 2) mean and variance among the loops alive, "co_hist": births by the
                                      # number of loops the child could take its traits from (index 1 to 4), "final": traits of the loops alive,
                                      # "moves": moves per tick (a mobile world only)}


def _persists(fork: World) -> bool:
    """Run a fork to the horizon; True if a loop is alive at the end."""
    while fork.t < fork.p.T:
        fork.step()
    return bool(fork.occ.any())


def run_forks(world: World, kinds=PERTURBATIONS, m: int = 4, check: bool = False, doses=None):
    """From the present state of `world` (which is not changed), run m forks of each kind to the horizon, at the strengths in `doses`
    ({kind: dose}; a kind that is missing, or doses None, has its default strength). Returns {kind: [True if a loop is alive at the
    horizon, per replicate]}. With check, the accounts are tested every tick of every fork."""
    doses = doses or {}
    out = {}
    for kind in kinds:
        res = []
        for j in range(m):
            f = world.fork(kind, j, doses.get(kind))
            if check:
                f.check_ledger()
            while f.t < f.p.T:
                f.step()
                if check:
                    f.check_ledger()
            res.append(bool(f.occ.any()))
        out[kind] = res
    return out


def run_dose_response(world: World, kind: str, grid, m: int = 4):
    """From the present state of `world` (which is not changed), run m forks of `kind` at each dose of `grid` to the horizon.
    Returns {dose: [True if a loop is alive at the horizon, per replicate]}. Replicate j has the same stream at every dose."""
    return {d: [_persists(world.fork(kind, j, d)) for j in range(m)] for d in grid}


def run_arm(sub: Substrate, arm: str, check: bool = False, fork_at: int | None = None, kinds=PERTURBATIONS, m: int = 4,
            doses=None, online: bool | None = None, founders=None) -> Run:
    """Run one arm to the horizon. With fork_at = t0, the state after t0 ticks is forked (m replicates of each kind) and the forks are
    run to the horizon before the run goes on; the forks use streams of their own, so the run itself, and its digest, are the same
    with or without them. No forks are made if no loop is alive at t0. `doses` sets the strengths of the forks (see run_forks).
    `online` is World's: None recomputes the substrate exactly when lam > 0; True makes a lam = 0 run record where its loops stood.
    `founders` is World's: the traits of the first loops, for a world that carries traits."""
    w = World(sub, arm, online, founders)
    forks = None
    if check:
        w.check_ledger()
    for _ in range(sub.params.T):
        if fork_at is not None and w.t == fork_at and w.occ.any():
            forks = run_forks(w, kinds, m, check, doses)
        w.step()
        if check:
            w.check_ledger()
    ages = np.concatenate([(w.t - w.lb[i][w.lnk[i]]) for i in (0, 1)]) if w.t else np.empty(0, np.int64)
    life = np.array(w.link_lifetimes, dtype=np.int64)
    h = hashlib.sha256()
    for name in SERIES:
        h.update(w.series[name].tobytes())
    h.update(life.tobytes())
    h.update(np.sort(ages).tobytes())
    traits = None
    if w.traits:                                   # the digest of a run without traits is the one it always had
        h.update(w.tr_log.tobytes())
        h.update(w.co_hist.tobytes())
        traits = {"log": w.tr_log, "co_hist": w.co_hist, "final": w.tr.reshape(w.K, -1)[:, w.occ.reshape(-1)].copy()}
        if w.mobile:                               # the digest of a world that cannot move is the one it always had
            h.update(w.moves.tobytes())
            traits["moves"] = w.moves
    final = dict(w.accounts(), n_alive=int(w.occ.sum()), n_assem=w.n_assem, largest=w.largest)
    return Run(arm, sub.seed, sub.params, w.series, life, ages, final, h.hexdigest(), forks, fork_at, w.realised(), traits)


def run_arms(p: Params, seed: int, arms=ARMS, check: bool = False):
    sub = make_substrate(p, seed)
    return sub, {a: run_arm(sub, a, check=check) for a in arms}

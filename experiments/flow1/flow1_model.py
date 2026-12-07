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
_S_SUBSTRATE, _S_DISPLACE, _S_PLACE, _S_LOOPS, _S_UNIFORM, _S_FORK = 0, 1, 2, 3, 4, 5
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
        for name in ("b", "cascade", "flow_decay", "kappa", "q_link", "q_birth"):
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
        return self


# --------------------------------------------------------------------------------------------------------------------------
# the substrate: the part of a seed that no arm can change
# --------------------------------------------------------------------------------------------------------------------------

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


def influx_weights(p: Params):
    """Probability that one raise of the influx lands on each cell: uniform when geo = 0, otherwise proportional to
    1 + geo*cos(2*pi*row/L) with row = cell // L (the hot rows are those near row 0, the cold rows those near row L/2)."""
    if p.geo == 0.0:
        return np.full(p.N, 1.0 / p.N)
    w = 1.0 + p.geo * np.cos(2.0 * np.pi * (np.arange(p.N) // p.L) / p.L)
    return w / w.sum()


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


def make_substrate(p: Params, seed: int) -> Substrate:
    p.validate()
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
            cnt = np.bincount(hit, minlength=N)
            add = np.minimum(cnt, p.max_level - k)
            k += add
            overflow[t] = int((cnt - add).sum()) * p.e
        if p.ambient:
            amb_chunks.append(rng.integers(0, N, size=p.ambient))
        prob = p.b * (k / p.max_level) ** p.gamma
        if p.cascade:
            prob = prob + p.cascade * prev[nbr].sum(axis=1)
        ev = (rng.random(N) < np.minimum(prob, 1.0)) & (k > 0)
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
    return Substrate(seed, p, ev_ptr, ev_cell, perm_cell, unif_cell, amb_ptr, amb_cell, overflow, bound, mean_level, start,
                     p.e * p.init_level * N, h.hexdigest(), int((perm_cell == ev_cell).sum()))


# --------------------------------------------------------------------------------------------------------------------------
# one arm of one seed
# --------------------------------------------------------------------------------------------------------------------------

class World:
    def __init__(self, sub: Substrate, arm: str):
        if arm not in ALL_ARMS:
            raise ValueError("arm must be one of " + repr(ALL_ARMS))
        p = sub.params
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
        self._relabel()

    # ---- ledger -----------------------------------------------------------------------------------------------------
    def accounts(self):
        p = self.p
        bound = int(self.sub.bound0 if self.t == 0 else self.sub.bound_cells[self.t - 1])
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
    def reset_loops(self, stores):
        """Replace the loops by {flat cell index: store}. Declares a new starting state: the starting total is recomputed."""
        p = self.p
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
        # 1-3: the substrate's tick (the arm reads it, never writes it)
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
            sites = self.sites[a:b]
            if self.shift:
                sites = (sites + self.shift) % N
            fv += self._thinned(np.bincount(sites, minlength=N) * rel)
        self.heat += n_ev * p.e - released
        # 5: uptake
        uptake = self._uptake() if (p.kappa > 0 and self.occ.any() and self.f.any()) else 0
        # 6, 7: cap, share
        self._cap()
        self._equalise()
        # 8: upkeep and death
        deaths = self._upkeep()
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
        self.t = t + 1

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

    def _link_formation(self):
        p = self.p
        occ, s = self.occ, self.s
        formed = 0
        for i, ax in ((0, 1), (1, 0)):
            occ2, s2 = np.roll(occ, -1, axis=ax), np.roll(s, -1, axis=ax)
            cand = occ & occ2 & ~self.lnk[i] & (np.maximum(s, s2) >= p.s_link)
            if not cand.any():
                continue
            take = cand & (self.rng.random(cand.shape) < p.q_link)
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
        elig = self.occ & (self.s >= p.s_div) & (self.rng.random((L, L)) < p.q_birth)
        ids = np.flatnonzero(elig)
        if not len(ids):
            return 0
        self.rng.shuffle(ids)
        occf, sf = self.occ.reshape(-1), self.s.reshape(-1)
        born = 0
        for c in ids:
            x, y = divmod(int(c), L)
            empties = [q for q in (((x + dx) % L) * L + (y + dy) % L for dx, dy in NEIGHBOURS) if not occf[q]]
            if not empties:
                continue
            child = empties[int(self.rng.integers(len(empties)))]
            occf[child] = True
            sf[child] = p.s_child
            sf[c] -= p.birth_cost + p.s_child + p.body_q
            self.heat += p.birth_cost
            born += 1
        if born:
            self._dirty = True
        return born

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
            doses=None) -> Run:
    """Run one arm to the horizon. With fork_at = t0, the state after t0 ticks is forked (m replicates of each kind) and the forks are
    run to the horizon before the run goes on; the forks use streams of their own, so the run itself, and its digest, are the same
    with or without them. No forks are made if no loop is alive at t0. `doses` sets the strengths of the forks (see run_forks)."""
    w = World(sub, arm)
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
    final = dict(w.accounts(), n_alive=int(w.occ.sum()), n_assem=w.n_assem, largest=w.largest)
    return Run(arm, sub.seed, sub.params, w.series, life, ages, final, h.hexdigest(), forks, fork_at)


def run_arms(p: Params, seed: int, arms=ARMS, check: bool = False):
    sub = make_substrate(p, seed)
    return sub, {a: run_arm(sub, a, check=check) for a in arms}

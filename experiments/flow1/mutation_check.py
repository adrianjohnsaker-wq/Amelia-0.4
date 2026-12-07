"""FLOW-1 stage 0: does the test suite notice deliberate bugs?   DEVELOPMENT ONLY.

Each mutant is a small change to flow1_model.py, flow1_measures.py or flow1_probe.py made in a scratch copy in a temporary directory
(the modules themselves are never touched); the tests are then run on the copy. A mutant is "caught" when the suite fails and "survived" when it
passes. A mutant marked equivalent changes the code without changing any property the suite can state (see its note); it is expected
to survive.

    python3 mutation_check.py            # about fourteen minutes on four cores
    python3 mutation_check.py "stream" "tick late"     # only the mutants whose names contain one of these

Model mutants are run against test_flow1.py and test_flow1_measures.py (the viability controls exercise the forks); measures mutants
against test_flow1_measures.py; probe mutants against test_flow1_probe.py. The script first runs the suite on an unchanged copy and stops if that fails, and it stops if any
`old` text does not occur exactly once in its file (so a refactor cannot silently turn a mutant into a no-op). Exit status 0 means
every mutant that should be caught was caught.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
COPY = ("flow1_model.py", "flow1_measures.py", "flow1_probe.py", "test_flow1.py", "test_flow1_measures.py", "test_flow1_probe.py")
MODEL, MEASURES, PROBE = "flow1_model.py", "flow1_measures.py", "flow1_probe.py"
TESTS = {MODEL: ("test_flow1.py", "test_flow1_measures.py"), MEASURES: ("test_flow1_measures.py",), PROBE: ("test_flow1_probe.py",)}
LABEL = {MODEL: "model", MEASURES: "measures", PROBE: "probe"}

# (file, name, old text, new text, note). The note is empty for a mutant that must be caught; "equivalent: ..." marks one that may survive.
M = MODEL
MUTANTS = [
    # ---- the ledger and the first version's mechanisms
    (M, "ceiling loss not booked", "        self.heat += int(sub.overflow_q[t])\n", "        self.heat += 0\n", ""),
    (M, "release counted twice", "        self.heat += n_ev * p.e - released\n", "        self.heat += n_ev * p.e\n", ""),
    (M, "heat arm releases", '        rel = 0 if self.arm == "N" else p.rel_q\n', "        rel = p.rel_q\n", ""),
    (M, "receptive field has a diagonal cell", "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))",
     "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (1, 1))", ""),
    (M, "receptive field lacks a neighbour", "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))",
     "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1))", ""),
    (M, "capture ignores the number of claimants", "        p_cap = 1.0 - (1.0 - p.kappa) ** claimants\n",
     "        p_cap = p.kappa * (claimants > 0)\n", ""),
    (M, "uptake counted twice", "        self.s += got\n", "        self.s += 2 * got\n", ""),
    (M, "store-cap loss not booked", "            self.s -= over\n            self.heat += n\n", "            self.s -= over\n", ""),
    (M, "sharing drops the remainder", "        give[order] = (pos < rem[sorted_cid]).astype(np.int64)\n", "        give[order] = 0\n", ""),
    (M, "loops never die", "        short = occ & (s < p.m)\n", "        short = occ & (s < 0)\n", ""),
    (M, "loops die a tick early", "        short = occ & (s < p.m)\n", "        short = occ & (s <= p.m)\n", ""),
    (M, "dead bodies not booked", "                    self.heat += n_dead * p.body_q\n", "                    pass\n", ""),
    (M, "recycle always on", "                if p.recycle:\n", "                if True:\n", ""),
    (M, "dead loops keep their links", "            occ &= ~short\n            self._prune_links()\n", "            occ &= ~short\n            pass\n", ""),
    (M, "link cost not booked", "            self.heat += n * p.link_cost\n", "            pass\n", ""),
    (M, "poorer end pays for a link", "            first_pays = s >= s2\n", "            first_pays = s < s2\n", ""),
    (M, "a link needs both ends rich", "(np.maximum(s, s2) >= p.s_link)", "(np.minimum(s, s2) >= p.s_link)", ""),
    (M, "birth cost not booked", "            self.heat += p.birth_cost\n", "            pass\n", ""),
    (M, "child body not paid for", "            sf[c] -= p.birth_cost + p.s_child + p.body_q\n", "            sf[c] -= p.birth_cost + p.s_child\n", ""),
    (M, "births onto occupied cells", "if not occf[q]]", "if True]", ""),
    (M, "flow decay not booked", "            self.heat += int(dec.sum())\n", "            pass\n", ""),
    (M, "ledger forgets the ambient flow", "        expected = self.initial_total + self.t * (p.n_in * p.e + p.ambient)\n",
     "        expected = self.initial_total + self.t * (p.n_in * p.e)\n", ""),
    (M, "substrate arrays writable", "a.setflags(write=False)", "pass", ""),
    (M, "shuffle starts from the identity", "    disp = cells[rng.permutation(n)]\n", "    disp = cells.copy()\n",
     "equivalent in law (the repair loop then makes n random swaps, which mix nearly as well as a fresh permutation); caught only by the bit-for-bit regression"),
    # ---- the arms: S releases at uniform sites, P at the permuted event sites
    (M, "S releases at the event sites", '"S": sub.unif_cell, "P": sub.perm_cell}', '"S": sub.ev_cell, "P": sub.perm_cell}', ""),
    (M, "S releases at the permuted sites", '"S": sub.unif_cell, "P": sub.perm_cell}', '"S": sub.perm_cell, "P": sub.perm_cell}', ""),
    (M, "P releases at the uniform sites", '"S": sub.unif_cell, "P": sub.perm_cell}', '"S": sub.unif_cell, "P": sub.unif_cell}', ""),
    (M, "R releases at the uniform sites", '{"R": sub.ev_cell, "S"', '{"R": sub.unif_cell, "S"', ""),
    (M, "uniform sites drawn over too few cells", "_rng(seed, _S_UNIFORM).integers(0, N, size=len(ev_cell))",
     "_rng(seed, _S_UNIFORM).integers(0, N // 2, size=len(ev_cell))", ""),
    (M, "uniform sites copy the events' rows", "_rng(seed, _S_UNIFORM).integers(0, N, size=len(ev_cell)).astype(np.int64)",
     "(ev_cell + _rng(seed, _S_UNIFORM).integers(0, p.L, size=len(ev_cell))).astype(np.int64) % N", ""),
    # ---- geography
    (M, "geography ignored", "            if p.geo:\n                hit = np.minimum(", "            if False:\n                hit = np.minimum(", ""),
    (M, "influx weights not normalised", "    return w / w.sum()\n", "    return w / w.max()\n", ""),
    (M, "geography peaks a quarter of the way round", "1.0 + p.geo * np.cos(2.0 * np.pi * (np.arange(p.N) // p.L) / p.L)",
     "1.0 + p.geo * np.sin(2.0 * np.pi * (np.arange(p.N) // p.L) / p.L)", ""),
    (M, "geography runs along the columns", "(np.arange(p.N) // p.L) / p.L)", "(np.arange(p.N) % p.L) / p.L)", ""),
    # ---- forks and perturbations
    (M, "cull spares everyone", "w._kill(w.occ & (w.rng.random(w.occ.shape) < dose))", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.0))", ""),
    (M, "cull takes three loops in four", "w._kill(w.occ & (w.rng.random(w.occ.shape) < dose))", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.75))", ""),
    (M, "cull ignores its dose", "w._kill(w.occ & (w.rng.random(w.occ.shape) < dose))", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.5))", ""),
    (M, "cull leaves the loops standing", "        self.occ &= ~mask\n        self._prune_links()\n        return n\n",
     "        self._prune_links()\n        return n\n", ""),
    (M, "cull does not book the stores", "        self.heat += int(self.s[mask].sum())\n        self.s[mask] = 0\n", "        self.s[mask] = 0\n", ""),
    (M, "cull leaves the stores in the dead", "        self.s[mask] = 0\n", "        pass\n", ""),
    (M, "starve does not book what it removes", "            w.heat += int((w.s - kept).sum())\n", "            pass\n", ""),
    (M, "starve rounds the kept stores up", "w.s * (100 - int(np.floor(dose * 100 + 0.5))) // 100", "(w.s * (100 - int(np.floor(dose * 100 + 0.5))) + 99) // 100", ""),
    (M, "starve takes a quarter", "w.s * (100 - int(np.floor(dose * 100 + 0.5))) // 100", "(3 * w.s) // 4", ""),
    (M, "starve ignores its dose", "w.s * (100 - int(np.floor(dose * 100 + 0.5))) // 100", "w.s * 50 // 100", ""),
    (M, "starve truncates the percent", "int(np.floor(dose * 100 + 0.5))", "int(dose * 100)", ""),
    (M, "thin does not book what it drops", "        self.heat += int((deposit - kept).sum())\n", "        pass\n", ""),
    (M, "thin keeps everything", "            w.thin = 1.0 - dose\n", "            w.thin = 1.0\n", ""),
    (M, "thin keeps a quarter", "            w.thin = 1.0 - dose\n", "            w.thin = 0.25\n", ""),
    (M, "thin keeps the dose, not its complement", "            w.thin = 1.0 - dose\n", "            w.thin = dose\n", ""),
    (M, "shift moves one row", "            w.shift = rows * self.p.L\n", "            w.shift = self.p.L\n", ""),
    (M, "shift ignores its dose", "            rows = int(np.floor(dose * (self.p.L // 2) + 0.5))\n", "            rows = self.p.L // 2\n", ""),
    (M, "shift rounds its rows down", "            rows = int(np.floor(dose * (self.p.L // 2) + 0.5))\n", "            rows = int(dose * (self.p.L // 2))\n", ""),
    (M, "shift not applied", "                sites = (sites + self.shift) % N\n", "                sites = sites\n", ""),
    (M, "shift moves along the columns", "            w.shift = rows * self.p.L\n", "            w.shift = rows\n", ""),
    # ---- doses: the checks on them, the default, the stream, and the runners that carry them
    (M, "a dose above one is accepted", "            if not 0.0 < dose <= 1.0:\n", "            if not 0.0 < dose:\n", ""),
    (M, "a dose of zero is accepted", "            if not 0.0 < dose <= 1.0:\n", "            if not 0.0 <= dose <= 1.0:\n", ""),
    (M, "the undisturbed fork takes a dose", '            if dose is not None:\n                raise ValueError("the undisturbed fork has no dose")\n',
     "            pass\n", ""),
    (M, "the default dose is the largest", "dose = DEFAULT_DOSE[kind] if dose is None else float(dose)", "dose = 1.0 if dose is None else float(dose)", ""),
    (M, "the dose is part of the replicate's stream", "PERTURBATIONS.index(kind), replicate)", "PERTURBATIONS.index(kind), replicate, int(1000 * (dose or 0)))", ""),
    (M, "run_forks drops the doses", "            f = world.fork(kind, j, doses.get(kind))\n", "            f = world.fork(kind, j)\n", ""),
    (M, "run_arm drops the doses", "            forks = run_forks(w, kinds, m, check, doses)\n", "            forks = run_forks(w, kinds, m, check)\n", ""),
    (M, "dose response runs the default dose", "{d: [_persists(world.fork(kind, j, d)) for j in range(m)] for d in grid}",
     "{d: [_persists(world.fork(kind, j)) for j in range(m)] for d in grid}", ""),
    (M, "dose response replicates share a stream", "{d: [_persists(world.fork(kind, j, d)) for j in range(m)] for d in grid}",
     "{d: [_persists(world.fork(kind, 0, d)) for j in range(m)] for d in grid}", ""),
    (M, "fork shares the stores with the original", "w.f, w.occ, w.s = self.f.copy(), self.occ.copy(), self.s.copy()",
     "w.f, w.occ, w.s = self.f.copy(), self.occ.copy(), self.s", ""),
    (M, "fork shares the pools with the original", "w.f, w.occ, w.s = self.f.copy(), self.occ.copy(), self.s.copy()",
     "w.f, w.occ, w.s = self.f, self.occ.copy(), self.s.copy()", ""),
    (M, "fork shares the links with the original", "        w.lnk = [a.copy() for a in self.lnk]\n", "        w.lnk = self.lnk\n", ""),
    (M, "fork shares the series with the original", "        w.series = {k: v.copy() for k, v in self.series.items()}\n",
     "        w.series = self.series\n", ""),
    (M, "fork shares the random stream", "        w.rng = copy.deepcopy(self.rng)\n", "        w.rng = self.rng\n", ""),
    (M, "replicates share a stream", "PERTURBATIONS.index(kind), replicate)", "PERTURBATIONS.index(kind), 0)", ""),
    (M, "kinds share a stream", "PERTURBATIONS.index(kind), replicate)", "0, replicate)", ""),
    (M, "forks made a tick late", "if fork_at is not None and w.t == fork_at and w.occ.any():", "if fork_at is not None and w.t == fork_at + 1 and w.occ.any():", ""),
    (M, "persistence read from the wrong place", "            res.append(bool(f.occ.any()))\n", "            res.append(bool(world.occ.any()))\n", ""),
    # ---- the measures
    (MEASURES, "lifetime off by one", "    return int(dead[0]) if len(dead) else int(len(n))\n", "    return int(dead[0]) + 1 if len(dead) else int(len(n))\n", ""),
    (MEASURES, "lifetime not censored", "    return int(dead[0]) if len(dead) else int(len(n))\n", "    return int(dead[0]) if len(dead) else int(len(n)) + 1\n", ""),
    (MEASURES, "sign-flip p counts the strict tail", "        hits = int((sums >= obs - tol).sum())\n", "        hits = int((sums > obs + tol).sum())\n", ""),
    (MEASURES, "sign-flip two-sided is one-sided", "        hits = int((np.abs(sums) >= abs(obs) - tol).sum())\n", "        hits = int((sums >= abs(obs) - tol).sum())\n", ""),
    (MEASURES, "sign-flip flips the zeros too", "    nz = d[d != 0]\n", "    nz = d\n", ""),
    (MEASURES, "sign-flip Monte Carlo without the +1", "p=(hits / len(sums)) if exact else (hits + 1) / (len(sums) + 1)", "p=(hits / len(sums)) if exact else hits / len(sums)", ""),
    (MEASURES, "sign-flip never exact", "    if k <= exact_max:\n", "    if k <= 0:\n", ""),
    (MEASURES, "Holm without the running maximum", "        running = max(running, min(1.0, (m - rank) * p[idx]))\n", "        running = min(1.0, (m - rank) * p[idx])\n", ""),
    (MEASURES, "Holm without the cap at one", "        running = max(running, min(1.0, (m - rank) * p[idx]))\n", "        running = max(running, (m - rank) * p[idx])\n", ""),
    (MEASURES, "Holm is Bonferroni", "        running = max(running, min(1.0, (m - rank) * p[idx]))\n", "        running = max(running, min(1.0, m * p[idx]))\n", ""),
    (MEASURES, "Holm multiplies by the rank", "        running = max(running, min(1.0, (m - rank) * p[idx]))\n", "        running = max(running, min(1.0, (rank + 1) * p[idx]))\n", ""),
    (MEASURES, "Holm hands back the sorted order", "        adjusted[idx] = running\n", "        adjusted[rank] = running\n", ""),
    (MEASURES, "Holm steps from the largest p-value", 'enumerate(np.argsort(p, kind="stable"))', 'enumerate(np.argsort(-p, kind="stable"))', ""),
    (MEASURES, "Holm accepts a p-value above one", "not np.all((p >= 0.0) & (p <= 1.0))", "not np.all(p >= 0.0)", ""),
    (MEASURES, "viability index includes the baseline", "    kinds = [k for k in fm.BATTERY if k in profile]\n", "    kinds = list(profile)\n", ""),
    (MEASURES, "breadth needs more than half", "breadth\": int(sum(profile[k] >= 0.5 for k in kinds))", "breadth\": int(sum(profile[k] > 0.5 for k in kinds))", ""),
    (MEASURES, "creative needs more than the threshold", '    return "creative" if vi >= tau_v else "captured"\n', '    return "creative" if vi > tau_v else "captured"\n', ""),
    (MEASURES, "threshold proposed from the minimum", "    return float(np.quantile(null_vi, q)), int(len(null_vi))\n", "    return float(np.min(null_vi)), int(len(null_vi))\n", ""),
    (MEASURES, "follow counts the same tick", "    follow = float((ev[1:] & near[:-1]).sum() / n_ev)\n", "    follow = float((ev[1:] & near[1:]).sum() / n_ev)\n", ""),
    (MEASURES, "follow counts the cell itself", "    near = ev[:, nbr].any(axis=2)", "    near = ev[:, nbr].any(axis=2) | ev", ""),
    (MEASURES, "hot rows are the cold ones", "    hot, cold = cosr > 0.01, cosr < -0.01\n", "    cold, hot = cosr > 0.01, cosr < -0.01\n", ""),
    (MEASURES, "G5 passes on either condition", "passed=bool(flags[\"planted\"] >= x and flags[\"noise\"] <= y)", "passed=bool(flags[\"planted\"] >= x or flags[\"noise\"] <= y)", ""),
    (MEASURES, "G5 evaluated on too few series", "    if len(usable) < n:\n", "    if len(usable) < n - 2:\n", ""),
    (MEASURES, "G5 plants nothing", '    for label, strength in (("noise", 0.0), ("planted", q)):\n', '    for label, strength in (("noise", 0.0), ("planted", 0.0)):\n', ""),
    (MEASURES, "differences taken on levels", "    y = np.diff(total_store[-window - 1:])\n", "    y = total_store[-window:]\n", ""),
    # ---- the entropy account (the amendments of 7 December 2026)
    (MEASURES, "circulation reads the stock from the first tick", "    stock = float(sub.bound_cells[burn_in:].mean())\n", "    stock = float(sub.bound_cells.mean())\n", ""),
    (MEASURES, "circulation counts the burn-in as freed", "    freed = float((np.diff(sub.ev_ptr)[burn_in:] * p.e).mean())\n", "    freed = float((np.diff(sub.ev_ptr) * p.e).mean())\n", ""),
    (MEASURES, "circulation forgets e", "    freed = float((np.diff(sub.ev_ptr)[burn_in:] * p.e).mean())\n", "    freed = float((np.diff(sub.ev_ptr)[burn_in:]).mean())\n", ""),
    (MEASURES, "circulation speed is the residence time", '            "omega_bound": freed / stock if stock > 0 else float("nan"),\n', '            "omega_bound": stock / freed if stock > 0 else float("nan"),\n', ""),
    (MEASURES, "circulation residence time of nothing is zero", '            "tau_bound": stock / freed if freed > 0 else float("inf"),\n', '            "tau_bound": stock / freed if freed > 0 else 0.0,\n', ""),
    (MEASURES, "circulation speed of an empty stock is zero", '            "omega_bound": freed / stock if stock > 0 else float("nan"),\n', '            "omega_bound": freed / stock if stock > 0 else 0.0,\n', ""),
    (MEASURES, "circulation overflow share over one tick of influx", "    influx = p.n_in * p.e * T\n", "    influx = p.n_in * p.e\n", ""),
    (MEASURES, "circulation accepts a burn-in at the horizon", '    if not 0 <= burn_in < T:\n        raise ValueError("burn_in must lie in 0..T-1")\n    freed =',
     '    if not 0 <= burn_in <= T:\n        raise ValueError("burn_in must lie in 0..T-1")\n    freed =', ""),
    (MEASURES, "account accepts a burn-in at the horizon", '    if not 0 <= burn_in < T:\n        raise ValueError("burn_in must lie in 0..T-1")\n    after =',
     '    if not 0 <= burn_in <= T:\n        raise ValueError("burn_in must lie in 0..T-1")\n    after =', ""),
    (MEASURES, "account reads the stock at the end of the tick", "    before = np.concatenate(([initial_total], after[:-1])).astype(np.int64)\n", "    before = after\n", ""),
    (MEASURES, "account forgets the ambient in the stock", "* (p.n_in * p.e + p.ambient) - heat     # undissipated", "* (p.n_in * p.e) - heat     # undissipated", ""),
    (MEASURES, "account takes the heat itself for the production", "    sigma = np.diff(heat, prepend=0)\n", "    sigma = heat\n", ""),
    (MEASURES, "account drops the first tick's production", "    sigma = np.diff(heat, prepend=0)\n", "    sigma = np.diff(heat, prepend=heat[0])\n", ""),
    (MEASURES, "account ignores the uptake in through", "    through = uptake - np.diff(held, prepend=initial_held)\n", "    through = -np.diff(held, prepend=initial_held)\n", ""),
    (MEASURES, "account ignores the change of holdings", "    through = uptake - np.diff(held, prepend=initial_held)\n", "    through = uptake\n", ""),
    (MEASURES, "account starts the holdings at zero", "    through = uptake - np.diff(held, prepend=initial_held)\n", "    through = uptake - np.diff(held, prepend=0)\n", ""),
    (MEASURES, "account window starts a tick late", "    w = slice(burn_in, T)\n    supply", "    w = slice(burn_in + 1, T)\n    supply", ""),
    (MEASURES, "account leaves the ambient out of the supply", "    supply = int(released[w].sum()) + p.ambient * (T - burn_in)\n", "    supply = int(released[w].sum())\n", ""),
    (MEASURES, "account counts the burn-in's ambient in the supply", "    supply = int(released[w].sum()) + p.ambient * (T - burn_in)\n", "    supply = int(released[w].sum()) + p.ambient * T\n", ""),
    (MEASURES, "account takes the stock over every tick", "    sig, stk = float(sigma[w].mean()), float(before[w].mean())\n", "    sig, stk = float(sigma[w].mean()), float(before.mean())\n", ""),
    (MEASURES, "account takes the loop share over every tick", '"loop_share": float(through[w].sum() / sigma[w].sum()) if', '"loop_share": float(through.sum() / sigma[w].sum()) if', ""),
    (MEASURES, "account turns the residence time into the speed", '            "tau": stk / sig if sig > 0 else float("inf"),\n', '            "tau": sig / stk if sig > 0 else float("inf"),\n', ""),
    (MEASURES, "account speed of an empty stock is zero", '            "omega": sig / stk if stk > 0 else float("nan"),\n', '            "omega": sig / stk if stk > 0 else 0.0,\n', ""),
    (MEASURES, "account loop share of nothing is zero", 'if sigma[w].sum() > 0 else float("nan"),\n', 'if sigma[w].sum() > 0 else 0.0,\n', ""),
    (MEASURES, "account capture of no supply is zero", 'if supply > 0 else float("nan")}', 'if supply > 0 else 0.0}', ""),
    (MEASURES, "account reads recycling runs too", "    if p.recycle:\n        raise ValueError(\"`through` is", "    if False:\n        raise ValueError(\"`through` is", ""),
    (MEASURES, "run account forgets the bodies in the starting holdings", "    held0 = p.n0 * (p.s0 + p.body_q)\n    return entropy_account", "    held0 = p.n0 * p.s0\n    return entropy_account", ""),
    # ---- the probe's decisions (the selection rule SR-1, the frozen setting, the seeds, the files)
    (PROBE, "supply tie goes to the higher ambient", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), -amb, n_in)\n', ""),
    (PROBE, "supply tie goes to the higher n_in", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), amb, -n_in)\n', ""),
    (PROBE, "supply distance not rounded", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (abs(share - rule["alive_target"]), amb, n_in)\n', ""),
    (PROBE, "supply takes the farthest", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n            if best is None or key < best:\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n            if best is None or key > best:\n', ""),
    (PROBE, "supply range ignored", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '        if True:\n            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n', ""),
    (PROBE, "supply range excludes its ends", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '        if rule["alive_range"][0] < share < rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n', ""),
    (PROBE, "geo takes the largest",
     '    ok = [g for g in rule["geo_grid"] if str(g) in medians and medians[str(g)] >= rule["hot_cold_min"]]\n    return min(ok) if ok else None\n',
     '    ok = [g for g in rule["geo_grid"] if str(g) in medians and medians[str(g)] >= rule["hot_cold_min"]]\n    return max(ok) if ok else None\n', ""),
    (PROBE, "geo minimum excluded", 'medians[str(g)] >= rule["hot_cold_min"]', 'medians[str(g)] > rule["hot_cold_min"]', ""),
    (PROBE, "cascade takes the largest",
     '4 * c <= rule["branching_max"] + 1e-12]\n    return min(ok) if ok else None\n', '4 * c <= rule["branching_max"] + 1e-12]\n    return max(ok) if ok else None\n', ""),
    (PROBE, "cascade ignores the branching limit", ' and 4 * c <= rule["branching_max"] + 1e-12]\n    return', ']\n    return', ""),
    (PROBE, "cascade minimum excluded", 'medians[str(c)] >= rule["follow_excess_min"]', 'medians[str(c)] > rule["follow_excess_min"]', ""),
    (PROBE, "frozen setting not checked against its evidence",
     '    if again != rec["chosen"] or any(rec["params"][k] != rec["chosen"][k] for k in again):\n', "    if False:\n", ""),
    (PROBE, "frozen parameters not checked against the setting",
     ' or any(rec["params"][k] != rec["chosen"][k] for k in again):\n', ":\n", ""),
    (PROBE, "check seeds may overlap the selection seeds", "    if selection_seeds() & set(chosen):\n", "    if False:\n", ""),
    (PROBE, "permutation arm forked", '(fork and arm != "P")', "(fork)", ""),
    (PROBE, "old files not relabelled", '                r["arm"] = "P"\n', "                pass\n", ""),
    (PROBE, "lifetime of a run that never ended", "(T if row[\"extinct_at\"] is None else row[\"extinct_at\"])", "(0 if row[\"extinct_at\"] is None else row[\"extinct_at\"])", ""),
    (PROBE, "g5 series taken from an empty lattice", "if alive_throughout else None", "if True else None", ""),
    # ---- SR-2 (the ambient for P1)
    (PROBE, "ambient tie goes to the higher ambient", '            key = (round(abs(share - rule["alive_target"]), 9), amb)\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), -amb)\n', ""),
    (PROBE, "ambient distance not rounded", '            key = (round(abs(share - rule["alive_target"]), 9), amb)\n',
     '            key = (abs(share - rule["alive_target"]), amb)\n', ""),
    (PROBE, "ambient takes the farthest", '            key = (round(abs(share - rule["alive_target"]), 9), amb)\n            if best is None or key < best:\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), amb)\n            if best is None or key > best:\n', ""),
    (PROBE, "ambient range ignored", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb)\n',
     '        if True:\n            key = (round(abs(share - rule["alive_target"]), 9), amb)\n', ""),
    (PROBE, "ambient range excludes its ends", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb)\n',
     '        if rule["alive_range"][0] < share < rule["alive_range"][1]:\n            key = (round(abs(share - rule["alive_target"]), 9), amb)\n', ""),
    (PROBE, "ambient taken from outside the grid", '    for amb in rule["ambient_grid"]:\n        if str(amb) not in shares:\n',
     '    for amb in sorted(int(a) for a in shares):\n        if str(amb) not in shares:\n', ""),
    (PROBE, "SR-2 reads arm R", '[(dict(base["params"], ambient=amb), s, rule["arm"]) for s in seeds]', '[(dict(base["params"], ambient=amb), s, "R") for s in seeds]', ""),
    (PROBE, "SR-2 does not stop when nothing is in range", '    if ambient is None:\n        raise SystemExit("SR-2: no ambient', '    if False:\n        raise SystemExit("SR-2: no ambient', ""),
    (PROBE, "second setting not checked against its evidence",
     '        if again["ambient"] is None or again != rec["chosen"] or rec["params"] != dict(rec["sr1_params"], ambient=again["ambient"]):\n', "        if False:\n", ""),
    (PROBE, "second setting's other parameters not checked", ' or rec["params"] != dict(rec["sr1_params"], ambient=again["ambient"]):\n', ":\n", ""),
    (PROBE, "second setting's chosen ambient not checked", ' or again != rec["chosen"] or rec["params"] != dict(', " or rec[\"params\"] != dict(", ""),
    # ---- SR-3 (the doses)
    (PROBE, "dose tie goes to the higher dose", '            key = (round(abs(share - rule["target"]), 9), d)\n', '            key = (round(abs(share - rule["target"]), 9), -d)\n', ""),
    (PROBE, "dose distance not rounded", '            key = (round(abs(share - rule["target"]), 9), d)\n', '            key = (abs(share - rule["target"]), d)\n', ""),
    (PROBE, "dose takes the farthest", '            key = (round(abs(share - rule["target"]), 9), d)\n            if best is None or key < best:\n',
     '            key = (round(abs(share - rule["target"]), 9), d)\n            if best is None or key > best:\n', ""),
    (PROBE, "dose range ignored", '        if rule["range"][0] <= share <= rule["range"][1]:\n', "        if True:\n", ""),
    (PROBE, "dose range excludes its ends", '        if rule["range"][0] <= share <= rule["range"][1]:\n', '        if rule["range"][0] < share < rule["range"][1]:\n', ""),
    (PROBE, "dose taken from outside the grid", '    for d in rule["grid"]:\n        if repr(d) not in shares:\n', '    for d in sorted(float(k) for k in shares):\n        if repr(d) not in shares:\n', ""),
    (PROBE, "pooling includes runs with no loop at the fork tick", '    use = [r for r in runs if r["alive_t0"] and (arms is None or r["arm"] in arms)]\n',
     '    use = [r for r in runs if (arms is None or r["arm"] in arms)]\n', ""),
    (PROBE, "pooling ignores the arms", '(arms is None or r["arm"] in arms)]\n', "True]\n", ""),
    (PROBE, "calibration does not stop when nothing was pooled", '    if empty:\n        raise SystemExit("SR-3: no replicate', '    if False:\n        raise SystemExit("SR-3: no replicate', ""),
    # ---- SR-3, amendment A1 (the nearest dose and the flag), and the reuse of the evidence of a file that stopped
    (PROBE, "nearest dose tie goes to the higher dose",
     '        key = (round(abs(share - rule["target"]), 9), d)\n        if best is None or key < best[0]:\n            best = (key, share)\n    if best is None:\n        return None, False\n    return best[0][1], ',
     '        key = (round(abs(share - rule["target"]), 9), -d)\n        if best is None or key < best[0]:\n            best = (key, share)\n    if best is None:\n        return None, False\n    return -best[0][1], ', ""),
    (PROBE, "nearest dose distance not rounded", '        key = (round(abs(share - rule["target"]), 9), d)\n        if best is None or key < best[0]:\n',
     '        key = (abs(share - rule["target"]), d)\n        if best is None or key < best[0]:\n', ""),
    (PROBE, "nearest dose takes the farthest", '        if best is None or key < best[0]:\n', '        if best is None or key > best[0]:\n', ""),
    (PROBE, "nearest dose counts a share that is not a number", ' or not np.isfinite(float(shares[repr(d)])):\n', ":\n", ""),
    (PROBE, "nearest dose taken from outside the grid", '    for d in rule["grid"]:\n        if repr(d) not in shares or not np.isfinite',
     '    for d in sorted(float(k) for k in shares):\n        if repr(d) not in shares or not np.isfinite', ""),
    (PROBE, "nearest dose flag ignores the range", 'return best[0][1], bool(rule["range"][0] <= best[1] <= rule["range"][1])', "return best[0][1], True", ""),
    (PROBE, "nearest dose flag excludes the ends of the range", 'bool(rule["range"][0] <= best[1] <= rule["range"][1])', 'bool(rule["range"][0] < best[1] < rule["range"][1])', ""),
    (PROBE, "off-target kinds ignore the range",
     '    return [k for k in rule["kinds"] if not rule["range"][0] <= round(float(shares[k][repr(chosen[k])]), 9) <= rule["range"][1]]\n', "    return []\n", ""),
    (PROBE, "off-target kinds exclude the ends of the range", 'if not rule["range"][0] <= round(float(shares[k][repr(chosen[k])]), 9) <= rule["range"][1]]',
     'if not rule["range"][0] < round(float(shares[k][repr(chosen[k])]), 9) < rule["range"][1]]', ""),
    (PROBE, "calibration takes the strict rule's doses", 'doses = {kind: choose_dose_nearest(pooled["shares"][kind], rule)[0] for kind in rule["kinds"]}',
     'doses = {kind: choose_dose(pooled["shares"][kind], rule) for kind in rule["kinds"]}', ""),
    (PROBE, "calibration check takes the strict rule's doses", 'again = {kind: choose_dose_nearest(shares[kind], rule)[0] for kind in rule["kinds"]}',
     'again = {kind: choose_dose(shares[kind], rule) for kind in rule["kinds"]}', ""),
    (PROBE, "calibration records no off-target kinds", '"off_target": [] if empty else off_target_kinds(runs, ref["arms"], chosen, rule),', '"off_target": [],', ""),
    (PROBE, "primary does not record the off-target kinds",
     '        "off_target": off_target_kinds(cal["runs"], SR3["reference"][cal["setting_rule"]]["arms"], cal["chosen"])}}', '        "off_target": []}}', ""),
    (PROBE, "primary report does not name the off-target kinds", '    if off:\n        print("  off target (the pooled share', '    if False:\n        print("  off target (the pooled share', ""),
    (PROBE, "calibration report does not name the off-target kinds", '    if off:\n        print("OFF TARGET (the share', '    if False:\n        print("OFF TARGET (the share', ""),
    (PROBE, "calibrate from takes a calibration by another rule", 'old.get("rule") != rule["version"] or ', "", ""),
    (PROBE, "calibrate from takes a calibration of the other setting", ' or old.get("setting_rule") != base["rule"]', "", ""),
    (PROBE, "calibrate from takes a calibration at another setting", ' or old.get("params") != base["params"]\n', "\n", ""),
    (PROBE, "calibrate from takes a calibration at another horizon", ' or old.get("h") != h or old.get("reps") != m):', ' or old.get("reps") != m):', ""),
    (PROBE, "calibrate from takes another number of replicates", ' or old.get("h") != h or old.get("reps") != m):', ' or old.get("h") != h):', ""),
    (PROBE, "calibrate from does not check the runs are the declared reference's", "    if from_path:\n        check_calibration(record, base", "    if False:\n        check_calibration(record, base", ""),
    (PROBE, "calibrate from reports the time of this call", '"seconds": spent if from_path else round(time.time() - t0, 1)', '"seconds": round(time.time() - t0, 1)', ""),
    (PROBE, "calibrate from does not say where the runs came from", '"runs_from": os.path.basename(from_path) if from_path else None', '"runs_from": None', ""),
    (PROBE, "calibration not checked against its evidence",
     '    if any(d is None for d in again.values()) or cal["chosen"] != dict(again, shift=fm.DEFAULT_DOSE["shift"]):\n', "    if False:\n", ""),
    (PROBE, "calibrated shift not checked", ' or cal["chosen"] != dict(again, shift=fm.DEFAULT_DOSE["shift"]):\n', ":\n", ""),
    (PROBE, "calibration setting not checked", '    if cal["params"] != params or cal["h"] != h or cal["reps"] != reps:\n', "    if False:\n", ""),
    (PROBE, "calibration horizon not checked", ' or cal["h"] != h or cal["reps"] != reps:\n', ' or cal["reps"] != reps:\n', ""),
    (PROBE, "calibration replicates not checked", ' or cal["h"] != h or cal["reps"] != reps:\n', ' or cal["h"] != h:\n', ""),
    (PROBE, "calibration reference runs not checked",
     '    if sorted({r["seed"] for r in cal["runs"]}) != list(range(first, first + n)) or {r["arm"] for r in cal["runs"]} != set(ref["arms"]):\n', "    if False:\n", ""),
    (PROBE, "calibration seeds not checked", 'sorted({r["seed"] for r in cal["runs"]}) != list(range(first, first + n)) or ', "", ""),
    (PROBE, "calibration arms not checked", ' or {r["arm"] for r in cal["runs"]} != set(ref["arms"]):\n', ":\n", ""),
    (PROBE, "calibration's rule not checked", '    if cal.get("rule") != rule["version"]:\n', "    if False:\n", ""),
    (PROBE, "calibration forks a tick late", "    while w.t < p.T - h:\n", "    while w.t < p.T - h + 1:\n", ""),
    (PROBE, "primary ignores the calibration", '        doses = check_calibration(cal, rec["params"], rec["fork_h"], rec["fork_reps"])\n', "        doses = None\n", ""),
    (PROBE, "primary takes the doses of a calibration unchecked", '        doses = check_calibration(cal, rec["params"], rec["fork_h"], rec["fork_reps"])\n', '        doses = cal["chosen"]\n', ""),
    (PROBE, "primary runs every arm whatever the file says", '    which = tuple(arms or rec.get("arms") or fm.ALL_ARMS)\n', "    which = fm.ALL_ARMS\n", ""),
    (PROBE, "doses not passed to the forks of a run", "m=(fork[1] if fork else 4), doses=doses)", "m=(fork[1] if fork else 4))", ""),
    (PROBE, "selection seeds of SR-2 and SR-3 left out of the overlap check",
     '    ranges = [SR1["substrate_seeds"], SR1["supply_seeds"], SR2["seeds"]] + [v["seeds"] for v in SR3["reference"].values()]\n',
     '    ranges = [SR1["substrate_seeds"], SR1["supply_seeds"]]\n',
     "equivalent today: every selection seed of SR-2 and SR-3 lies inside SR-1's substrate seeds (700001 to 700100); the union is there for a rule that uses others"),
    # ---- the report and the family
    (PROBE, "report assumes a permutation arm", '    p3 = fx.signflip_test(life["R"] - life["P"], "two-sided") if "P" in life else None\n',
     '    p3 = fx.signflip_test(life["R"] - life["P"], "two-sided")\n', ""),
    (PROBE, "family not adjusted", '    adjusted = fx.holm_adjust([t["p"] for *_, t in out])\n', '    adjusted = [t["p"] for *_, t in out]\n', ""),
    (PROBE, "family takes P1 two-sided", '("P1", "R minus N, one-sided", d1, "N", "greater")', '("P1", "R minus N, one-sided", d1, "N", "two-sided")', ""),
    (PROBE, "family takes P2 one-sided", '("P2", "R minus S, two-sided", d2, "S", "two-sided")', '("P2", "R minus S, two-sided", d2, "S", "greater")', ""),
    (PROBE, "family takes P1 from the other setting's file", '("P1", "R minus N, one-sided", d1, "N", "greater")', '("P1", "R minus N, one-sided", d2, "N", "greater")', ""),
    (PROBE, "evidence files are overwritten without asking", "    if path and os.path.exists(path) and not overwrite:\n", "    if False:\n", ""),
    (PROBE, "family takes the files in either order", '    if d1["meta"].get("setting_rule") != "SR-2" or d2["meta"].get("setting_rule") != "SR-1":\n', "    if False:\n", ""),
    (PROBE, "report swaps R's and S's loop counts", '% (n_loops["R"], n_loops["S"]))', '% (n_loops["S"], n_loops["R"]))', ""),
    (PROBE, "report gives mean loop counts", 'n_loops = {a: float(np.median([by[a][s]["n_alive_t0"] for s in both]))', 'n_loops = {a: float(np.mean([by[a][s]["n_alive_t0"] for s in both]))', ""),
    (PROBE, "report counts loops over every run with a loop at the fork tick", '[by[a][s]["n_alive_t0"] for s in both]', '[by[a][s]["n_alive_t0"] for s in seeds if "vi" in by[a][s]]', ""),
    (PROBE, "report calls the viability contrasts size-matched", '"these contrasts are not size-matched; ', '"these contrasts are size-matched; ', ""),
]


def run_suite(args):
    directory, tests = args
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests],
                       cwd=directory, env=env, capture_output=True, text=True, timeout=1800)
    first = next((ln[7:].split(" - ")[0] for ln in p.stdout.splitlines() if ln.startswith("FAILED ")), "")
    return p.returncode, first


def make_copy(root, name, target=None, old=None, new=None):
    d = os.path.join(root, name)
    os.makedirs(d)
    for f in COPY:
        shutil.copy(os.path.join(HERE, f), d)
    if old is not None:
        path = os.path.join(d, target)
        text = open(path).read()
        if text.count(old) != 1:
            raise SystemExit("mutant %r: the text to change occurs %d times in %s (it must occur exactly once)" % (name, text.count(old), target))
        open(path, "w").write(text.replace(old, new))
    return d


def main(names=()):
    mutants = [m for m in MUTANTS if not names or any(n in m[1] for n in names)]
    if not mutants:
        raise SystemExit("no mutant name contains any of %r" % (names,))
    with tempfile.TemporaryDirectory() as root:
        rc, first = run_suite((make_copy(root, "baseline"), TESTS[MODEL] + TESTS[PROBE]))
        if rc != 0:
            raise SystemExit("the unchanged suite does not pass (%s); nothing to check" % (first or "return code %d" % rc))
        jobs = [(make_copy(root, "m%03d" % i, target, old, new), TESTS[target]) for i, (target, _, old, new, _) in enumerate(mutants)]
        with ThreadPoolExecutor(max_workers=4) as ex:
            results = list(ex.map(run_suite, jobs))
    caught = survived = crashed = bad = 0
    print("DEVELOPMENT ONLY. %d planted bugs, one at a time, against the suite" % len(mutants))
    for (target, name, _, _, note), (rc, first) in zip(mutants, results):
        if rc == 1:
            status, caught = "caught", caught + 1
        elif rc == 0:
            status, survived = "SURVIVED", survived + 1
        else:
            status, crashed = "crashed (not a real detection)", crashed + 1
        if (rc != 1 and not note) or rc not in (0, 1):
            bad += 1
        print("  %-8s %-46s %-8s %s%s" % (LABEL[target], name, status, first.split("::")[-1] if first else "",
                                         "   [" + note + "]" if note else ""))
    print("%d caught, %d survived (%d marked equivalent), %d crashed" % (caught, survived, sum(1 for m in mutants if m[4]), crashed))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

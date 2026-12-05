"""FLOW-1 stage 0: does the test suite notice deliberate bugs?   DEVELOPMENT ONLY.

Each mutant is a small change to flow1_model.py, flow1_measures.py or flow1_probe.py made in a scratch copy in a temporary directory
(the modules themselves are never touched); the tests are then run on the copy. A mutant is "caught" when the suite fails and "survived" when it
passes. A mutant marked equivalent changes the code without changing any property the suite can state (see its note); it is expected
to survive.

    python3 mutation_check.py            # about ten minutes on four cores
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
    (M, "cull spares everyone", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.5))", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.0))", ""),
    (M, "cull takes three loops in four", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.5))", "w._kill(w.occ & (w.rng.random(w.occ.shape) < 0.75))", ""),
    (M, "cull leaves the loops standing", "        self.occ &= ~mask\n        self._prune_links()\n        return n\n",
     "        self._prune_links()\n        return n\n", ""),
    (M, "cull does not book the stores", "        self.heat += int(self.s[mask].sum())\n        self.s[mask] = 0\n", "        self.s[mask] = 0\n", ""),
    (M, "cull leaves the stores in the dead", "        self.s[mask] = 0\n", "        pass\n", ""),
    (M, "starve does not book what it removes", "            w.heat += int((w.s - half).sum())\n", "            pass\n", ""),
    (M, "starve rounds up", "            half = w.s // 2\n", "            half = (w.s + 1) // 2\n", ""),
    (M, "starve takes a quarter", "            half = w.s // 2\n", "            half = (3 * w.s) // 4\n", ""),
    (M, "thin does not book what it drops", "        self.heat += int((deposit - kept).sum())\n", "        pass\n", ""),
    (M, "thin keeps everything", "            w.thin = 0.5\n", "            w.thin = 1.0\n", ""),
    (M, "thin keeps a quarter", "            w.thin = 0.5\n", "            w.thin = 0.25\n", ""),
    (M, "shift moves one row", "            w.shift = (self.p.L // 2) * self.p.L\n", "            w.shift = self.p.L\n", ""),
    (M, "shift not applied", "                sites = (sites + self.shift) % N\n", "                sites = sites\n", ""),
    (M, "shift moves along the columns", "            w.shift = (self.p.L // 2) * self.p.L\n", "            w.shift = self.p.L // 2\n", ""),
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
    # ---- the probe's decisions (the selection rule SR-1, the frozen setting, the seeds, the files)
    (PROBE, "supply tie goes to the higher ambient", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), -amb, n_in)\n', ""),
    (PROBE, "supply tie goes to the higher n_in", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (round(abs(share - rule["alive_target"]), 9), amb, -n_in)\n', ""),
    (PROBE, "supply distance not rounded", '            key = (round(abs(share - rule["alive_target"]), 9), amb, n_in)\n',
     '            key = (abs(share - rule["alive_target"]), amb, n_in)\n', ""),
    (PROBE, "supply takes the farthest", "            if best is None or key < best:\n", "            if best is None or key > best:\n", ""),
    (PROBE, "supply range ignored", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n', "        if True:\n", ""),
    (PROBE, "supply range excludes its ends", '        if rule["alive_range"][0] <= share <= rule["alive_range"][1]:\n',
     '        if rule["alive_range"][0] < share < rule["alive_range"][1]:\n', ""),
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
    (PROBE, "check seeds may overlap the selection seeds", "    if sel & set(chosen):\n", "    if False:\n", ""),
    (PROBE, "permutation arm forked", '(fork and arm != "P")', "(fork)", ""),
    (PROBE, "old files not relabelled", '                r["arm"] = "P"\n', "                pass\n", ""),
    (PROBE, "lifetime of a run that never ended", "(T if row[\"extinct_at\"] is None else row[\"extinct_at\"])", "(0 if row[\"extinct_at\"] is None else row[\"extinct_at\"])", ""),
    (PROBE, "g5 series taken from an empty lattice", "if alive_throughout else None", "if True else None", ""),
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

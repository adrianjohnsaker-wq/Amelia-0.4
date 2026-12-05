"""FLOW-1 stage 0: does the test suite notice deliberate bugs?   DEVELOPMENT ONLY.

Each mutant is a small change to flow1_model.py made in a scratch copy in a temporary directory (the module itself is never
touched); test_flow1.py is then run on the copy. A mutant is "caught" when the suite fails and "survived" when it passes. A mutant
marked equivalent changes the code without changing any property the suite can state (see its note); it is expected to survive.

    python3 mutation_check.py            # about a minute on four cores

The script first runs the suite on an unchanged copy and stops if that fails, and it stops if any `old` text does not occur
exactly once in the model (so a refactor cannot silently turn a mutant into a no-op). Exit status 0 means every mutant that should
be caught was caught.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
COPY = ("flow1_model.py", "flow1_measures.py", "test_flow1.py")
MODEL = "flow1_model.py"

# (name, old text, new text, note). The note is empty for a mutant that must be caught; "equivalent: ..." marks one that may survive.
MUTANTS = [
    ("ceiling loss not booked", "        self.heat += int(sub.overflow_q[t])\n", "        self.heat += 0\n", ""),
    ("release counted twice", "        self.heat += n_ev * p.e - released\n", "        self.heat += n_ev * p.e\n", ""),
    ("heat arm releases", '        rel = 0 if self.arm == "N" else p.rel_q\n', "        rel = p.rel_q\n", ""),
    ("shuffled arm uses the event sites", '            sites = (sub.ev_cell if self.arm == "R" else sub.disp_cell)[a:b]\n',
     "            sites = sub.ev_cell[a:b]\n", ""),
    ("receptive field has a diagonal cell", "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))",
     "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (1, 1))", ""),
    ("receptive field lacks a neighbour", "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))",
     "FIELD = ((0, 0), (-1, 0), (1, 0), (0, -1))", ""),
    ("capture ignores the number of claimants", "        p_cap = 1.0 - (1.0 - p.kappa) ** claimants\n",
     "        p_cap = p.kappa * (claimants > 0)\n", ""),
    ("uptake counted twice", "        self.s += got\n", "        self.s += 2 * got\n", ""),
    ("store-cap loss not booked", "            self.s -= over\n            self.heat += n\n", "            self.s -= over\n", ""),
    ("sharing drops the remainder", "        give[order] = (pos < rem[sorted_cid]).astype(np.int64)\n", "        give[order] = 0\n", ""),
    ("loops never die", "        short = occ & (s < p.m)\n", "        short = occ & (s < 0)\n", ""),
    ("loops die a tick early", "        short = occ & (s < p.m)\n", "        short = occ & (s <= p.m)\n", ""),
    ("dead bodies not booked", "                    self.heat += n_dead * p.body_q\n", "                    pass\n", ""),
    ("recycle always on", "                if p.recycle:\n", "                if True:\n", ""),
    ("dead loops keep their links", "            self._prune_links()\n", "            pass\n", ""),
    ("link cost not booked", "            self.heat += n * p.link_cost\n", "            pass\n", ""),
    ("poorer end pays for a link", "            first_pays = s >= s2\n", "            first_pays = s < s2\n", ""),
    ("a link needs both ends rich", "(np.maximum(s, s2) >= p.s_link)", "(np.minimum(s, s2) >= p.s_link)", ""),
    ("birth cost not booked", "            self.heat += p.birth_cost\n", "            pass\n", ""),
    ("child body not paid for", "            sf[c] -= p.birth_cost + p.s_child + p.body_q\n", "            sf[c] -= p.birth_cost + p.s_child\n", ""),
    ("births onto occupied cells", "if not occf[q]]", "if True]", ""),
    ("flow decay not booked", "            self.heat += int(dec.sum())\n", "            pass\n", ""),
    ("ledger forgets the ambient flow", "        expected = self.initial_total + self.t * (p.n_in * p.e + p.ambient)\n",
     "        expected = self.initial_total + self.t * (p.n_in * p.e)\n", ""),
    ("substrate arrays writable", "a.setflags(write=False)", "pass", ""),
    ("shuffle starts from the identity", "    disp = cells[rng.permutation(n)]\n", "    disp = cells.copy()\n",
     "equivalent for every property the suite states: the repair loop then makes n random swaps, which mix nearly as well as a fresh permutation"),
]


def run_suite(directory):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "test_flow1.py"],
                       cwd=directory, env=env, capture_output=True, text=True, timeout=900)
    first = next((ln[7:].split(" - ")[0] for ln in p.stdout.splitlines() if ln.startswith("FAILED ")), "")
    return p.returncode, first


def make_copy(root, name, old=None, new=None):
    d = os.path.join(root, name)
    os.makedirs(d)
    for f in COPY:
        shutil.copy(os.path.join(HERE, f), d)
    if old is not None:
        path = os.path.join(d, MODEL)
        text = open(path).read()
        if text.count(old) != 1:
            raise SystemExit("mutant %r: the text to change occurs %d times in %s (it must occur exactly once)" % (name, text.count(old), MODEL))
        open(path, "w").write(text.replace(old, new))
    return d


def main():
    with tempfile.TemporaryDirectory() as root:
        rc, first = run_suite(make_copy(root, "baseline"))
        if rc != 0:
            raise SystemExit("the unchanged suite does not pass (%s); nothing to check" % (first or "return code %d" % rc))
        dirs = [make_copy(root, "m%02d" % i, old, new) for i, (_, old, new, _) in enumerate(MUTANTS)]
        with ThreadPoolExecutor(max_workers=4) as ex:
            results = list(ex.map(run_suite, dirs))
    caught = survived = crashed = bad = 0
    print("DEVELOPMENT ONLY. %d planted bugs, one at a time, against test_flow1.py" % len(MUTANTS))
    for (name, _, _, note), (rc, first) in zip(MUTANTS, results):
        if rc == 1:
            status, caught = "caught", caught + 1
        elif rc == 0:
            status, survived = "SURVIVED", survived + 1
        else:
            status, crashed = "crashed (not a real detection)", crashed + 1
        if (rc != 1 and not note) or rc not in (0, 1):
            bad += 1
        print("  %-42s %-8s %s%s" % (name, status, first.split("::")[-1] if first else "", "   [" + note + "]" if note else ""))
    print("%d caught, %d survived (%d marked equivalent), %d crashed" % (caught, survived, sum(1 for m in MUTANTS if m[3]), crashed))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
